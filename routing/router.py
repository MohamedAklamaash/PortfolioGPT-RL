"""Regime-to-specialist routing."""
from dataclasses import dataclass

from routing.regime import RegimeDetector, RegimeState

REGIME_MAP = {
    "bull": "momentum",
    "bear": "defensive_cash",
    "high_vol": "risk_parity",
    "neutral": "markowitz",
}


@dataclass(frozen=True)
class RouteDecision:
    """Chosen specialist and reason."""

    specialist: str
    regime: RegimeState
    low_confidence: bool


class Router:
    """Supervisor over the bank."""

    def __init__(self, detector=None, min_confidence=0.35, fallback="risk_parity", confirm=2):
        self.detector = detector or RegimeDetector()
        self.min_confidence = min_confidence
        self.fallback = fallback
        self.confirm = confirm
        self.reset()

    def reset(self):
        """Clear hysteresis state."""
        self._regime = None
        self._pending = None
        self._count = 0

    def route(self, history):
        """Pick specialist for regime."""
        state = self.detector.detect(history)
        stable = self._stabilize(state.label)
        specialist = REGIME_MAP.get(stable, self.fallback)
        low = state.confidence < self.min_confidence
        if low:
            specialist = self.fallback
        return RouteDecision(specialist, state, low)

    def _stabilize(self, label):
        if self._regime is None or label == self._regime:
            self._pending, self._count = None, 0
            self._regime = label
            return self._regime
        if label == self._pending:
            self._count += 1
        else:
            self._pending, self._count = label, 1
        if self._count >= self.confirm:
            self._regime, self._pending, self._count = label, None, 0
        return self._regime
