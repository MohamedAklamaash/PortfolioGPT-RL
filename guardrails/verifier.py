"""Deterministic allocation guardrails."""
from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class VerifierResult:
    """Accept or reject a rebalance."""

    accepted: bool
    reason: str


class Verifier:
    """Feasibility and risk limits."""

    def __init__(self, max_weight=0.8, max_turnover=1.2, sum_tol=1e-3, cash="CASH"):
        self.max_weight = max_weight
        self.max_turnover = max_turnover
        self.sum_tol = sum_tol
        self.cash = cash

    def check(self, prev_w, target_w, history=None):
        """Validate proposed weights."""
        w = np.asarray(target_w, dtype=float)
        prev = np.asarray(prev_w, dtype=float)
        if not np.isfinite(w).all():
            return VerifierResult(False, "non_finite_weights")
        if (w < -1e-9).any():
            return VerifierResult(False, "negative_weight")
        if abs(w.sum() - 1.0) > self.sum_tol:
            return VerifierResult(False, "weights_not_normalized")
        risky = self._risky_mask(history, w.shape[0])
        if risky.any() and w[risky].max() > self.max_weight + 1e-9:
            return VerifierResult(False, "concentration_breach")
        if np.abs(w - prev).sum() > self.max_turnover + 1e-9:
            return VerifierResult(False, "turnover_breach")
        return VerifierResult(True, "ok")

    def repair(self, target_w, history=None):
        """Project onto concentration cap."""
        w = np.clip(np.asarray(target_w, dtype=float), 0.0, None)
        risky = self._risky_mask(history, w.shape[0])
        for _ in range(10):
            over = risky & (w > self.max_weight)
            if not over.any():
                break
            excess = float((w[over] - self.max_weight).sum())
            w[over] = self.max_weight
            free = ~over
            if not free.any():
                break
            if w[free].sum() > 0:
                w[free] = w[free] + excess * w[free] / w[free].sum()
            else:
                w[free] = w[free] + excess / int(free.sum())
        total = w.sum()
        return w / total if total > 0 else w

    def _risky_mask(self, history, k):
        if history is None or not isinstance(history, pd.DataFrame):
            return np.ones(k, dtype=bool)
        return np.array([c != self.cash for c in history.columns])
