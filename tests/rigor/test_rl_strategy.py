import numpy as np
import pytest

from data.synthetic import close_panel, generate_panel
from strategies.rl_strategy import RLStrategy

pytest.importorskip("stable_baselines3")


def _closes():
    specs = {"A": "equity", "B": "index", "C": "commodity"}
    return close_panel(generate_panel(specs, days=200, seed=2))


def test_rl_weights_valid_simplex():
    closes = _closes()
    strat = RLStrategy(timesteps=256, seed=11).fit(closes.iloc[:150])
    strat.reset()
    w = strat.weights(closes)
    assert np.isclose(w.sum(), 1.0)
    assert (w >= -1e-9).all()


def test_rl_reproducible_same_seed():
    closes = _closes()
    a = RLStrategy(timesteps=256, seed=5).fit(closes.iloc[:150])
    b = RLStrategy(timesteps=256, seed=5).fit(closes.iloc[:150])
    a.reset()
    b.reset()
    wa = a.weights(closes)
    wb = b.weights(closes)
    assert np.allclose(wa, wb)
