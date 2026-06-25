import numpy as np
import pytest

from data.synthetic import close_panel, generate_panel
from strategies.defensive import DefensiveCash, MinVariance
from strategies.momentum import Momentum
from strategies.risk_parity import RiskParity


def _closes(cash=False):
    specs = {"A": "equity", "B": "equity", "C": "index", "D": "commodity"}
    closes = close_panel(generate_panel(specs, days=300, seed=4))
    if cash:
        closes["CASH"] = np.power(1.0 + 0.04 / 252, np.arange(len(closes)))
    return closes


@pytest.mark.parametrize("cls", [RiskParity, Momentum, MinVariance, DefensiveCash])
def test_specialist_returns_valid_simplex(cls):
    w = cls().weights(_closes(cash=True))
    assert np.isclose(w.sum(), 1.0)
    assert (w >= -1e-9).all()
    assert len(w) == 5


def test_risk_parity_underweights_volatile_asset():
    closes = _closes(cash=True)
    w = RiskParity().weights(closes)
    vol = closes.pct_change().tail(60).std().to_numpy()
    assert w[int(np.argmax(vol))] < w[int(np.argmin(vol))]


def test_defensive_cash_parks_in_cash():
    w = DefensiveCash().weights(_closes(cash=True))
    assert np.isclose(w[-1], 1.0)


def test_momentum_concentrates_in_winner():
    closes = _closes()
    closes.iloc[:, 0] *= np.linspace(1.0, 2.0, len(closes))
    w = Momentum(lookback=60).weights(closes)
    assert w[0] == w.max()
