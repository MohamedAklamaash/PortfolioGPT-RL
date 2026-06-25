import numpy as np
import pandas as pd

from execution.cost_model import RealisticCostModel


def _history(k=3, n=40):
    idx = pd.date_range("2020-01-01", periods=n, freq="B")
    return pd.DataFrame(np.full((n, k), 100.0), index=idx, columns=list("ABC")[:k])


def test_zero_turnover_zero_cost():
    model = RealisticCostModel()
    w = np.array([0.3, 0.3, 0.4])
    assert model.cost(w, w, 100000.0, _history()) == 0.0


def test_cost_monotonic_in_size():
    model = RealisticCostModel()
    prev = np.array([0.5, 0.3, 0.2])
    small = np.array([0.55, 0.27, 0.18])
    big = prev + 2 * (small - prev)
    c_small = model.cost(prev, small, 100000.0, _history())
    c_big = model.cost(prev, big, 100000.0, _history())
    assert c_big > c_small > 0


def test_impact_superlinear_with_adv():
    model = RealisticCostModel(spread_bps=0.0, commission_bps=0.0, impact_coeff=0.2)
    hist = _history()
    vol = pd.DataFrame(np.full((40, 3), 1e6), index=hist.index, columns=hist.columns)
    prev = np.zeros(3)
    one = np.array([0.1, 0.0, 0.0])
    two = np.array([0.2, 0.0, 0.0])
    c1 = model.cost(prev, one, 100000.0, hist, vol)
    c2 = model.cost(prev, two, 100000.0, hist, vol)
    assert c2 > 2 * c1 > 0
