"""Capital-preservation strategies."""
import numpy as np
from scipy.optimize import minimize

from strategies.base import Strategy


class DefensiveCash(Strategy):
    """Park in cash or low-vol."""

    name = "defensive_cash"

    def __init__(self, cash="CASH", lookback=60):
        self.cash = cash
        self.lookback = lookback

    def weights(self, history):
        cols = list(history.columns)
        k = len(cols)
        w = np.zeros(k)
        if self.cash in cols:
            w[cols.index(self.cash)] = 1.0
            return w
        vol = history.pct_change().tail(self.lookback).std().to_numpy(dtype=float)
        w[int(np.nanargmin(vol))] = 1.0
        return w


class MinVariance(Strategy):
    """Global minimum-variance portfolio."""

    name = "min_variance"

    def __init__(self, lookback=90, ridge=1e-4):
        self.lookback = lookback
        self.ridge = ridge

    def weights(self, history):
        k = history.shape[1]
        rets = history.pct_change().tail(self.lookback).dropna()
        if len(rets) < k + 1:
            return np.full(k, 1.0 / k)
        cov = rets.cov().to_numpy(dtype=float) + self.ridge * np.eye(k)
        start = np.full(k, 1.0 / k)
        bounds = [(0.0, 1.0)] * k
        constraints = {"type": "eq", "fun": lambda w: w.sum() - 1.0}
        res = minimize(lambda w: float(w @ cov @ w), start, method="SLSQP",
                       bounds=bounds, constraints=constraints, options={"maxiter": 200})
        if not res.success:
            return start
        w = np.clip(res.x, 0.0, None)
        return w / w.sum() if w.sum() > 0 else start
