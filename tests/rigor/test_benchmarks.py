import numpy as np

from data.synthetic import close_panel, generate_panel
from strategies.benchmarks import BuyAndHold, EqualWeight, Markowitz


def _closes():
    specs = {"A": "equity", "B": "equity", "C": "index", "D": "commodity"}
    return close_panel(generate_panel(specs, days=300, seed=1))


def test_equal_weight_sums_to_one():
    w = EqualWeight().weights(_closes())
    assert np.isclose(w.sum(), 1.0)
    assert np.allclose(w, w[0])


def test_markowitz_long_only_simplex():
    w = Markowitz(lookback=60).weights(_closes())
    assert np.isclose(w.sum(), 1.0)
    assert (w >= -1e-9).all()


def test_buy_and_hold_tracks_price_ratio():
    closes = _closes()
    strat = BuyAndHold()
    strat.reset()
    first = strat.weights(closes.iloc[:50])
    later = strat.weights(closes.iloc[:200])
    assert np.isclose(first.sum(), 1.0)
    assert np.isclose(later.sum(), 1.0)
    assert not np.allclose(first, later)
