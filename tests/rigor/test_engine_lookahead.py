import numpy as np

from backtesting.engine import BacktestEngine
from data.synthetic import close_panel, generate_panel
from execution.cost_model import RealisticCostModel
from strategies.benchmarks import EqualWeight


def _closes():
    specs = {"A": "equity", "B": "equity", "C": "index"}
    return close_panel(generate_panel(specs, days=250, seed=3))


def test_future_perturbation_does_not_change_past_decisions():
    closes = _closes()
    engine = BacktestEngine(RealisticCostModel(), lookback=20, rebalance_every=1)
    base = engine.run(EqualWeight(), closes)["net_returns"]

    perturbed = closes.copy()
    perturbed.iloc[180:] *= 1.5
    after = engine.run(EqualWeight(), perturbed)["net_returns"]

    cutoff = 180 - 20 - 2
    assert np.allclose(base[:cutoff], after[:cutoff])


def test_engine_rejects_short_history():
    closes = _closes().iloc[:10]
    engine = BacktestEngine(RealisticCostModel(), lookback=20)
    try:
        engine.run(EqualWeight(), closes)
        assert False
    except ValueError:
        assert True
