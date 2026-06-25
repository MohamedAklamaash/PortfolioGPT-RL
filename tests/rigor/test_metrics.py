import numpy as np

from backtesting import metrics


def test_max_drawdown_known_case():
    rets = np.array([0.1, -0.5, 0.0])
    assert metrics.max_drawdown(rets) < -0.49


def test_sharpe_positive_for_steady_gains():
    rets = np.full(252, 0.001)
    assert metrics.sharpe(rets) > 0


def test_sharpe_frequency_scaling():
    rets = np.random.default_rng(0).normal(0.0005, 0.01, 252)
    daily = metrics.sharpe(rets, periods_per_year=252)
    minute = metrics.sharpe(rets, periods_per_year=98280)
    assert minute > daily > 0


def test_empty_returns_safe():
    assert metrics.sharpe(np.array([])) == 0.0
    assert metrics.max_drawdown(np.array([])) == 0.0
