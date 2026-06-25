"""Cross-sectional momentum."""
import numpy as np

from strategies.base import Strategy


class Momentum(Strategy):
    """Allocate to recent winners."""

    name = "momentum"

    def __init__(self, lookback=60):
        self.lookback = lookback

    def weights(self, history):
        k = history.shape[1]
        window = history.tail(self.lookback + 1)
        if len(window) < 2:
            return np.full(k, 1.0 / k)
        mom = window.iloc[-1].to_numpy(dtype=float) / window.iloc[0].to_numpy(dtype=float) - 1.0
        score = np.clip(mom, 0.0, None)
        if score.sum() <= 0:
            return np.full(k, 1.0 / k)
        return score / score.sum()
