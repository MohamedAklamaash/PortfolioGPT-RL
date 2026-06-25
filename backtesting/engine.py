"""Causal backtest loop."""
import numpy as np
import pandas as pd

from backtesting import metrics


def _sanitize(weights, n):
    w = np.asarray(weights, dtype=float).reshape(-1)
    if w.shape[0] != n:
        raise ValueError("weight length mismatch")
    w = np.clip(np.nan_to_num(w, nan=0.0), 0.0, None)
    total = w.sum()
    if total <= 0:
        return np.full(n, 1.0 / n)
    return w / total


class BacktestEngine:
    """Runs a strategy out-of-sample."""

    def __init__(self, cost_model, lookback=20, rebalance_every=5, initial_cash=100000.0,
                 periods_per_year=252):
        self.cost_model = cost_model
        self.lookback = lookback
        self.rebalance_every = rebalance_every
        self.initial_cash = initial_cash
        self.periods_per_year = periods_per_year

    def run(self, strategy, prices, dollar_volume=None):
        """Backtest one strategy."""
        prices = prices.dropna()
        n = len(prices)
        symbols = list(prices.columns)
        k = len(symbols)
        if n <= self.lookback + 1:
            raise ValueError("insufficient price history")
        rets = prices.pct_change()
        strategy.reset()

        cur_w = np.zeros(k)
        value = self.initial_cash
        net_returns = []
        turnovers = []
        weight_log = []

        for t in range(self.lookback, n - 1):
            rebalance = (t - self.lookback) % self.rebalance_every == 0
            if rebalance:
                target = _sanitize(strategy.weights(prices.iloc[: t + 1]), k)
            else:
                target = cur_w
            traded = float(np.abs(target - cur_w).sum())
            cost = self.cost_model.cost(cur_w, target, value, prices.iloc[: t + 1], dollar_volume)
            asset_ret = rets.iloc[t + 1].to_numpy(dtype=float)
            asset_ret = np.nan_to_num(asset_ret, nan=0.0)
            gross = float((target * asset_ret).sum())
            prev_value = value
            value = max(0.0, value * (1.0 + gross) - cost)
            net_returns.append(value / prev_value - 1.0 if prev_value > 0 else 0.0)
            turnovers.append(traded)
            grown = target * (1.0 + asset_ret)
            cur_w = grown / grown.sum() if grown.sum() > 0 else target
            weight_log.append(cur_w)

        net_returns = np.array(net_returns)
        result = metrics.summary(net_returns, float(np.mean(turnovers)), self.periods_per_year)
        result.update(
            strategy=strategy.name,
            final_value=value,
            total_return=value / self.initial_cash - 1.0,
            net_returns=net_returns,
            dates=prices.index[self.lookback + 1 : n],
            weights=np.array(weight_log),
        )
        return result
