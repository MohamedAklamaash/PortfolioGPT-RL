"""Inverse-volatility allocation."""
import numpy as np

from strategies.base import Strategy


class RiskParity(Strategy):
    """Inverse-vol risk balancing."""

    name = "risk_parity"

    def __init__(self, lookback=60, vol_floor=1e-3):
        self.lookback = lookback
        self.vol_floor = vol_floor

    def weights(self, history):
        k = history.shape[1]
        rets = history.pct_change().tail(self.lookback).dropna()
        if len(rets) < 2:
            return np.full(k, 1.0 / k)
        vol = np.maximum(rets.std().to_numpy(dtype=float), self.vol_floor)
        inv = 1.0 / vol
        return inv / inv.sum()
