"""Out-of-sample walk-forward evaluation."""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from backtesting import metrics
from backtesting.engine import BacktestEngine
from backtesting.walk_forward import WalkForwardSplitter
from data.panel import load_panel
from execution.cost_model import RealisticCostModel
from strategies.bank import build_baselines, build_specialists
from tracking.experiment import ExperimentTracker
from utils.seeding import set_seeds


def evaluate(symbols, use_synthetic=True, train_size=400, test_size=120, embargo=20,
             lookback=20, rebalance_every=5, timesteps=15000, seed=7):
    """Run folds, aggregate per strategy."""
    set_seeds(seed)
    closes, volume = load_panel(symbols, use_synthetic=use_synthetic)
    splitter = WalkForwardSplitter(train_size, test_size, embargo)
    folds = splitter.split(closes.index)
    if not folds:
        raise ValueError("no folds; reduce sizes")

    cost_model = RealisticCostModel()
    engine = BacktestEngine(cost_model, lookback=lookback, rebalance_every=rebalance_every)
    collected = {}

    for fold in folds:
        pos = closes.index.get_indexer([fold.test[0], fold.test[-1]])
        warm = max(0, pos[0] - lookback)
        frame = closes.iloc[warm : pos[1] + 1]
        vol = volume.iloc[warm : pos[1] + 1]
        bank = build_specialists(timesteps, seed, lookback) + build_baselines()
        for strat in bank:
            strat.fit(closes.loc[fold.train])
            result = engine.run(strat, frame, vol)
            entry = collected.setdefault(strat.name, {"returns": [], "turnover": []})
            entry["returns"].append(result["net_returns"])
            entry["turnover"].append(result["turnover"])

    rows = {}
    for name, data in collected.items():
        stitched = np.concatenate(data["returns"]) if data["returns"] else np.array([])
        turnover = float(np.mean(data["turnover"])) if data["turnover"] else 0.0
        rows[name] = metrics.summary(stitched, turnover=turnover, rf=0.04)
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--timesteps", type=int, default=15000)
    parser.add_argument("--synthetic", action="store_true", default=True)
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()

    symbols = ["RELIANCE.BSE", "TCS.BSE", "INFY.BSE", "HDFCBANK.BSE", "ITC.BSE",
               "^NSEI", "^GSPC", "GC=F"]
    rows = evaluate(symbols, use_synthetic=args.synthetic, timesteps=args.timesteps, seed=args.seed)

    table = pd.DataFrame(rows).T[["annual_return", "sharpe", "sortino", "max_drawdown",
                                   "calmar", "turnover", "periods"]]
    pd.set_option("display.float_format", lambda x: f"{x:.4f}")
    print("\nOut-of-sample walk-forward (after costs)\n")
    print(table.sort_values("sharpe", ascending=False))

    ExperimentTracker().log("walk_forward", vars(args), rows)
    Path("runs").mkdir(exist_ok=True)
    Path("runs/latest_leaderboard.json").write_text(json.dumps(rows, indent=2))


if __name__ == "__main__":
    main()
