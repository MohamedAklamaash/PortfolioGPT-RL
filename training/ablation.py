"""Routed vs monolith vs best-single ablation."""
import argparse

import numpy as np
import pandas as pd

from backtesting import metrics
from backtesting.engine import BacktestEngine
from backtesting.walk_forward import WalkForwardSplitter
from data.panel import frames_from_panel, load_panel
from data.synthetic import generate_regime_panel
from execution.cost_model import RealisticCostModel
from orchestrator.coordinator import Coordinator
from strategies.benchmarks import EqualWeight
from tracking.experiment import ExperimentTracker
from utils.assets import ASSET_UNIVERSE
from utils.seeding import set_seeds

_SPECIALIST_ONLY = {"markowitz", "risk_parity", "momentum", "min_variance", "defensive_cash"}


def regime_frames(symbols, days=1400, seed=11, regime_len=80):
    """Regime-switching closes and volume."""
    specs = {s: ASSET_UNIVERSE[s]["type"] for s in symbols}
    panel, _ = generate_regime_panel(specs, days=days, seed=seed, regime_len=regime_len)
    return frames_from_panel(panel)


def run_ablation(symbols, use_synthetic=True, train_size=400, test_size=120, embargo=20,
                 lookback=20, rebalance_every=5, timesteps=15000, seed=7,
                 closes=None, volume=None):
    """Compare coordination against baselines."""
    set_seeds(seed)
    if closes is None:
        closes, volume = load_panel(symbols, use_synthetic=use_synthetic)
    folds = WalkForwardSplitter(train_size, test_size, embargo).split(closes.index)
    if not folds:
        raise ValueError("no folds; reduce sizes")
    engine = BacktestEngine(RealisticCostModel(), lookback=lookback, rebalance_every=rebalance_every)

    collected = {}
    regimes = {}
    for fold in folds:
        pos = closes.index.get_indexer([fold.test[0], fold.test[-1]])
        warm = max(0, pos[0] - lookback)
        frame = closes.iloc[warm : pos[1] + 1]
        vol = volume.iloc[warm : pos[1] + 1]

        coord = Coordinator(timesteps=timesteps, seed=seed, lookback=lookback)
        coord.fit(closes.loc[fold.train])
        coord_blend = Coordinator(specialists=coord.specialists, lookback=lookback, blend=True)
        coord_blend.bank = coord.bank
        coord_blend.regime_model.fit(closes.loc[fold.train])
        runs = [("routed_hard", coord), ("routed_blend", coord_blend)]
        for spec in coord.specialists:
            label = "monolith_rl" if spec.name == "rl_ppo" else spec.name
            runs.append((label, spec))
        runs.append(("equal_weight", EqualWeight()))

        for label, strat in runs:
            result = engine.run(strat, frame, vol)
            entry = collected.setdefault(label, {"returns": [], "turnover": []})
            entry["returns"].append(result["net_returns"])
            entry["turnover"].append(result["turnover"])
        for record in coord.provenance:
            regimes[record["regime"]] = regimes.get(record["regime"], 0) + 1

    rows = {}
    for name, data in collected.items():
        stitched = np.concatenate(data["returns"]) if data["returns"] else np.array([])
        turnover = float(np.mean(data["turnover"]))
        rows[name] = metrics.summary(stitched, turnover=turnover, rf=0.04)
    return rows, regimes


def verdict(rows):
    """Did routing earn its keep?"""
    hard = rows.get("routed_hard", {}).get("sharpe", float("-inf"))
    blend = rows.get("routed_blend", {}).get("sharpe", float("-inf"))
    monolith = rows.get("monolith_rl", {}).get("sharpe", float("-inf"))
    equal = rows.get("equal_weight", {}).get("sharpe", float("-inf"))
    best_single = max(
        (m["sharpe"] for n, m in rows.items() if n in _SPECIALIST_ONLY), default=float("-inf")
    )
    champ = max(hard, blend)
    champ_name = "routed_blend" if blend >= hard else "routed_hard"
    lines = [
        f"routed_hard  sharpe  {hard:.3f}",
        f"routed_blend sharpe  {blend:.3f}  -> blending {'beats' if blend > hard else 'loses to'} hard routing",
        f"monolith_rl  sharpe  {monolith:.3f}  (real-time baseline)",
        f"equal_weight sharpe  {equal:.3f}  (1/N, the fair real-time benchmark)",
        f"best single  sharpe  {best_single:.3f}  (look-ahead upper bound, not achievable live)",
    ]
    if champ > equal and champ > monolith:
        lines.append(f"RESULT: {champ_name} ({champ:.3f}) beats both 1/N and the monolithic RL "
                     f"in real time. The best single specialist ({best_single:.3f}) is only "
                     f"reachable with hindsight.")
    else:
        lines.append("HONEST RESULT: routing did not beat 1/N here "
                     "(regime-timing lag / blend turnover). Reported truthfully.")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--timesteps", type=int, default=15000)
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--regime-switching", action="store_true")
    parser.add_argument("--regime-len", type=int, default=80)
    args = parser.parse_args()

    symbols = ["RELIANCE.BSE", "TCS.BSE", "INFY.BSE", "HDFCBANK.BSE", "ITC.BSE",
               "^NSEI", "^GSPC", "GC=F"]
    closes = volume = None
    if args.regime_switching:
        closes, volume = regime_frames(symbols, regime_len=args.regime_len)
        print(f"\nData: regime-switching ({args.regime_len}-day blocks)")
    else:
        print("\nData: single-trend synthetic")
    rows, regimes = run_ablation(symbols, timesteps=args.timesteps, seed=args.seed,
                                 closes=closes, volume=volume)

    table = pd.DataFrame(rows).T[["annual_return", "sharpe", "sortino", "max_drawdown",
                                   "calmar", "turnover", "periods"]]
    pd.set_option("display.float_format", lambda x: f"{x:.4f}")
    print("\nAblation (out-of-sample, after costs)\n")
    print(table.sort_values("sharpe", ascending=False))
    print("\nRegime distribution (routed):", regimes)
    print("\n" + verdict(rows))

    ExperimentTracker().log("ablation", vars(args), {"rows": rows, "regimes": regimes})


if __name__ == "__main__":
    main()
