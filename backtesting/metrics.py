"""Frequency-aware performance metrics."""
import numpy as np


def _clean(returns):
    r = np.asarray(returns, dtype=float)
    return r[np.isfinite(r)]


def annualized_return(returns, periods_per_year=252):
    """Geometric annual return."""
    r = _clean(returns)
    if r.size == 0:
        return 0.0
    growth = np.prod(1.0 + r)
    if growth <= 0:
        return -1.0
    return float(growth ** (periods_per_year / r.size) - 1.0)


def sharpe(returns, periods_per_year=252, rf=0.0):
    """Annualized Sharpe."""
    r = _clean(returns) - rf / periods_per_year
    if r.size < 2 or r.std(ddof=1) == 0:
        return 0.0
    return float(r.mean() / r.std(ddof=1) * np.sqrt(periods_per_year))


def sortino(returns, periods_per_year=252, rf=0.0):
    """Downside-risk ratio."""
    r = _clean(returns) - rf / periods_per_year
    downside = r[r < 0]
    if downside.size < 2 or downside.std(ddof=1) == 0:
        return 0.0
    return float(r.mean() / downside.std(ddof=1) * np.sqrt(periods_per_year))


def max_drawdown(returns):
    """Worst peak-to-trough."""
    r = _clean(returns)
    if r.size == 0:
        return 0.0
    equity = np.cumprod(1.0 + r)
    peak = np.maximum.accumulate(equity)
    return float((equity / peak - 1.0).min())


def calmar(returns, periods_per_year=252):
    """Return over drawdown."""
    mdd = max_drawdown(returns)
    if mdd == 0:
        return 0.0
    return float(annualized_return(returns, periods_per_year) / abs(mdd))


def summary(returns, turnover=0.0, periods_per_year=252, rf=0.0):
    """All metrics bundled."""
    return {
        "annual_return": annualized_return(returns, periods_per_year),
        "sharpe": sharpe(returns, periods_per_year, rf),
        "sortino": sortino(returns, periods_per_year, rf),
        "max_drawdown": max_drawdown(returns),
        "calmar": calmar(returns, periods_per_year),
        "turnover": float(turnover),
        "periods": int(_clean(returns).size),
    }
