import numpy as np
import pandas as pd

from routing.regime import RegimeDetector
from routing.router import Router


def _trend_panel(slope, n=120, vol=0.0):
    idx = pd.date_range("2020-01-01", periods=n, freq="B")
    base = np.cumprod(1.0 + slope + np.zeros(n))
    cols = {c: base * (1 + 0.0) for c in ["A", "B", "C"]}
    df = pd.DataFrame(cols, index=idx)
    df["CASH"] = np.power(1.0 + 0.04 / 252, np.arange(n))
    return df


def test_detector_confidence_bounded():
    state = RegimeDetector().detect(_trend_panel(0.002))
    assert 0.0 <= state.confidence <= 1.0
    assert state.label in {"bull", "bear", "high_vol", "neutral"}


def test_uptrend_routes_to_momentum():
    decision = Router().route(_trend_panel(0.003))
    assert decision.regime.label == "bull"
    assert decision.specialist == "momentum"


def test_downtrend_routes_to_defensive():
    decision = Router().route(_trend_panel(-0.003))
    assert decision.regime.label == "bear"
    assert decision.specialist == "defensive_cash"


def test_low_confidence_uses_diversified_fallback():
    decision = Router(min_confidence=0.99).route(_trend_panel(0.0007))
    assert decision.low_confidence
    assert decision.specialist == "risk_parity"


class _ScriptDetector:
    def __init__(self, labels):
        self.labels = labels
        self.i = 0

    def detect(self, history):
        from routing.regime import RegimeState
        label = self.labels[self.i]
        self.i += 1
        return RegimeState(label, 0.9, 0.01, 0.01)


def test_hysteresis_blocks_single_flip():
    router = Router(detector=_ScriptDetector(["bull", "bull", "bear", "bull", "bear", "bear"]),
                    confirm=2)
    router.reset()
    picks = [router.route(None).specialist for _ in range(6)]
    assert picks[2] == "momentum"
    assert picks[5] == "defensive_cash"
