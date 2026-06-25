import numpy as np

from data.synthetic import close_panel, generate_panel
from guardrails.verifier import Verifier
from orchestrator.coordinator import Coordinator
from routing.regime import RegimeState
from routing.router import RouteDecision
from strategies.base import Strategy
from strategies.defensive import DefensiveCash
from strategies.momentum import Momentum
from strategies.risk_parity import RiskParity


class _Failing(Strategy):
    name = "failing"

    def weights(self, history):
        raise RuntimeError("boom")


class _Nan(Strategy):
    name = "failing"

    def weights(self, history):
        return np.full(history.shape[1], np.nan)


class _Concentrated(Strategy):
    name = "failing"

    def weights(self, history):
        w = np.zeros(history.shape[1])
        w[0] = 1.0
        return w


class _FixedRouter:
    def __init__(self, target):
        self.target = target

    def route(self, history):
        return RouteDecision(self.target, RegimeState("bull", 0.9, 0.01, 0.01), False)


def _closes():
    specs = {"A": "equity", "B": "index", "C": "commodity"}
    closes = close_panel(generate_panel(specs, days=200, seed=6))
    closes["CASH"] = np.power(1.0 + 0.04 / 252, np.arange(len(closes)))
    return closes


def _coordinator(failing):
    bank = [failing, DefensiveCash(), Momentum(), RiskParity()]
    return Coordinator(specialists=bank, router=_FixedRouter("failing")).fit(_closes())


def test_specialist_exception_falls_back():
    coord = _coordinator(_Failing())
    coord.reset()
    w = coord.weights(_closes())
    assert np.isclose(w.sum(), 1.0)
    assert coord.provenance[-1]["status"] == "specialist_fail"


def test_nan_weights_fall_back():
    coord = _coordinator(_Nan())
    coord.reset()
    w = coord.weights(_closes())
    assert np.isfinite(w).all()
    assert coord.provenance[-1]["used"] == "defensive_cash"


def test_concentration_breach_is_repaired():
    bank = [_Concentrated(), DefensiveCash(), Momentum()]
    coord = Coordinator(specialists=bank, router=_FixedRouter("failing"),
                        verifier=Verifier(max_weight=0.5)).fit(_closes())
    coord.reset()
    closes = _closes()
    w = coord.weights(closes)
    assert np.isclose(w.sum(), 1.0)
    risky = np.array([c != "CASH" for c in closes.columns])
    assert w[risky].max() <= 0.5 + 1e-6
    assert coord.provenance[-1]["status"].startswith("repaired:")


def test_provenance_tracks_every_step():
    coord = _coordinator(_Failing())
    coord.reset()
    closes = _closes()
    for t in range(60, 70):
        coord.weights(closes.iloc[: t + 1])
    assert len(coord.provenance) == 10
