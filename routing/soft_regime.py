"""Probabilistic regime posterior."""
import numpy as np

REGIMES = ("bull", "bear", "high_vol", "neutral")


class SoftRegimeDetector:
    """Adaptive smoothed regime posterior."""

    def __init__(self, window=20, smoothing=0.3, vol_hi=0.015, trend_scale=0.0006, cash="CASH"):
        self.window = window
        self.smoothing = smoothing
        self.vol_hi = vol_hi
        self.trend_scale = trend_scale
        self.cash = cash
        self.reset()

    def reset(self):
        """Clear smoothing state."""
        self._ema = None

    def _market(self, closes):
        cols = [c for c in closes.columns if c != self.cash]
        return closes[cols].pct_change().mean(axis=1).dropna()

    def fit(self, closes):
        """Calibrate thresholds to data."""
        market = self._market(closes)
        mean = market.rolling(self.window).mean().dropna().to_numpy()
        vol = market.rolling(self.window).std().dropna().to_numpy()
        if vol.size:
            self.vol_hi = max(1e-6, float(np.nanpercentile(vol, 70)))
        if mean.size:
            self.trend_scale = max(1e-6, float(np.nanpercentile(np.abs(mean), 60)))
        return self

    def posterior(self, history):
        """Smoothed regime probabilities."""
        raw = self._raw(history)
        if self._ema is None:
            self._ema = raw
        else:
            self._ema = {r: self.smoothing * raw[r] + (1 - self.smoothing) * self._ema[r]
                         for r in REGIMES}
        total = sum(self._ema.values()) or 1.0
        return {r: self._ema[r] / total for r in REGIMES}

    def _raw(self, history):
        market = self._market(history).tail(self.window)
        if len(market) < 2:
            return {"bull": 0.0, "bear": 0.0, "high_vol": 0.0, "neutral": 1.0}
        trend, vol = float(market.mean()), float(market.std())
        scores = np.array([
            max(0.0, trend) / self.trend_scale,
            max(0.0, -trend) / self.trend_scale,
            max(0.0, vol - self.vol_hi) / self.vol_hi,
            1.0,
        ])
        scores = np.clip(scores, 0.0, 8.0)
        weights = np.exp(scores - scores.max())
        probs = weights / weights.sum()
        return dict(zip(REGIMES, probs))
