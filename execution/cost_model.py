"""Microstructure-aware trading costs."""
import numpy as np
import pandas as pd


class RealisticCostModel:
    """Spread, commission, square-root impact."""

    def __init__(self, spread_bps=5.0, commission_bps=1.0, impact_coeff=0.1, adv_window=20):
        self.spread_bps = spread_bps
        self.commission_bps = commission_bps
        self.impact_coeff = impact_coeff
        self.adv_window = adv_window

    def _adv(self, history, dollar_volume):
        if dollar_volume is None:
            return None
        window = dollar_volume.loc[: history.index[-1]].tail(self.adv_window)
        adv = np.array(window.mean().to_numpy(dtype=float))
        adv[~np.isfinite(adv)] = np.inf
        adv[adv <= 0] = np.inf
        return adv

    def cost(self, prev_w, target_w, value, history, dollar_volume=None):
        """Dollar cost of rebalance."""
        prev_w = np.asarray(prev_w, dtype=float)
        target_w = np.asarray(target_w, dtype=float)
        traded = np.abs(target_w - prev_w) * value
        spread = traded * (self.spread_bps / 2.0) / 1e4
        commission = traded * self.commission_bps / 1e4
        impact = np.zeros_like(traded)
        adv = self._adv(history, dollar_volume)
        if adv is not None:
            ratio = np.divide(traded, adv, out=np.zeros_like(traded), where=adv > 0)
            impact = traded * self.impact_coeff * np.sqrt(ratio)
        total = spread + commission + impact
        return float(np.nansum(total))
