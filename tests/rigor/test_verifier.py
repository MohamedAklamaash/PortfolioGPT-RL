import numpy as np
import pandas as pd

from guardrails.verifier import Verifier


def _hist(cols=("A", "B", "CASH")):
    idx = pd.date_range("2020-01-01", periods=5, freq="B")
    return pd.DataFrame(np.ones((5, len(cols))), index=idx, columns=list(cols))


def test_accepts_valid_weights():
    v = Verifier()
    assert v.check([0.5, 0.3, 0.2], [0.4, 0.4, 0.2], _hist()).accepted


def test_rejects_unnormalized():
    assert not Verifier().check([0, 0, 0], [0.4, 0.4, 0.4], _hist()).accepted


def test_rejects_negative():
    assert not Verifier().check([0, 0, 0], [-0.1, 0.6, 0.5], _hist()).accepted


def test_rejects_non_finite():
    assert not Verifier().check([0, 0, 0], [np.nan, 0.5, 0.5], _hist()).accepted


def test_rejects_concentration_on_risky():
    v = Verifier(max_weight=0.5)
    res = v.check([0, 0, 0], [0.9, 0.05, 0.05], _hist())
    assert not res.accepted
    assert res.reason == "concentration_breach"


def test_cash_concentration_allowed():
    v = Verifier(max_weight=0.5)
    assert v.check([0, 0, 0], [0.0, 0.0, 1.0], _hist()).accepted


def test_rejects_excess_turnover():
    v = Verifier(max_turnover=0.3)
    assert not v.check([1.0, 0.0, 0.0], [0.0, 0.0, 1.0], _hist()).accepted


def test_repair_caps_concentration():
    v = Verifier(max_weight=0.5)
    repaired = v.repair([0.9, 0.05, 0.05], _hist())
    assert np.isclose(repaired.sum(), 1.0)
    assert repaired[0] <= 0.5 + 1e-9
    assert v.check([0, 0, 0], repaired, _hist()).accepted
