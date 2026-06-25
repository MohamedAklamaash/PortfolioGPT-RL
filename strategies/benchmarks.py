"""Baseline allocation strategies."""
import numpy as np
import pandas as pd
from scipy.optimize import minimize

from strategies.base import Strategy


class EqualWeight(Strategy):
    """Uniform rebalanced weights."""

    name = "equal_weight"

    def weights(self, history):
        k = history.shape[1]
        return np.full(k, 1.0 / k)


class BuyAndHold(Strategy):
    """Equal weights, no rebalance."""

    name = "buy_and_hold"

    def reset(self):
        self._base = None

    def weights(self, history):
        k = history.shape[1]
        if getattr(self, "_base", None) is None:
            self._base = history.iloc[-1].to_numpy(dtype=float)
        ratio = history.iloc[-1].to_numpy(dtype=float) / self._base
        w = ratio / ratio.sum()
        return w


class Markowitz(Strategy):
    """Long-only max-Sharpe optimizer."""

    name = "markowitz"

    def __init__(self, lookback=60, ridge=1e-4):
        self.lookback = lookback
        self.ridge = ridge

    def weights(self, history):
        window = history.tail(self.lookback)
        rets = window.pct_change().dropna()
        k = history.shape[1]
        if len(rets) < k + 1:
            return np.full(k, 1.0 / k)
        mu = rets.mean().to_numpy(dtype=float)
        cov = rets.cov().to_numpy(dtype=float) + self.ridge * np.eye(k)

        def neg_sharpe(w):
            ret = float(w @ mu)
            vol = float(np.sqrt(w @ cov @ w))
            return -ret / vol if vol > 0 else 0.0

        bounds = [(0.0, 1.0)] * k
        constraints = {"type": "eq", "fun": lambda w: w.sum() - 1.0}
        start = np.full(k, 1.0 / k)
        res = minimize(neg_sharpe, start, method="SLSQP", bounds=bounds,
                       constraints=constraints, options={"maxiter": 200})
        if not res.success:
            return start
        w = np.clip(res.x, 0.0, None)
        return w / w.sum() if w.sum() > 0 else start
