"""Volatility-trend regime detection."""
from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class RegimeState:
    """Detected market regime."""

    label: str
    confidence: float
    vol: float
    trend: float


class RegimeDetector:
    """Classify trend and volatility."""

    def __init__(self, lookback=60, vol_hi=0.015, trend_eps=0.0006, cash="CASH"):
        self.lookback = lookback
        self.vol_hi = vol_hi
        self.trend_eps = trend_eps
        self.cash = cash

    def detect(self, history):
        """Return regime with confidence."""
        cols = [c for c in history.columns if c != self.cash]
        market = history[cols].pct_change().tail(self.lookback).mean(axis=1).dropna()
        if len(market) < 2:
            return RegimeState("neutral", 0.2, 0.0, 0.0)
        vol = float(market.std())
        trend = float(market.mean())
        if trend < -self.trend_eps:
            conf = min(1.0, abs(trend) / (2 * self.trend_eps))
            return RegimeState("bear", max(0.3, conf), vol, trend)
        if vol > self.vol_hi:
            conf = min(1.0, vol / self.vol_hi - 1.0)
            return RegimeState("high_vol", max(0.3, conf), vol, trend)
        if trend > self.trend_eps:
            conf = min(1.0, trend / (2 * self.trend_eps))
            return RegimeState("bull", max(0.3, conf), vol, trend)
        return RegimeState("neutral", 0.3, vol, trend)
