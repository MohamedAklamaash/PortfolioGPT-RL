import numpy as np

from data.synthetic import close_panel, generate_panel, generate_regime_panel
from orchestrator.coordinator import Coordinator
from routing.soft_regime import REGIMES, SoftRegimeDetector
from strategies.benchmarks import Markowitz
from strategies.defensive import DefensiveCash
from strategies.momentum import Momentum
from strategies.risk_parity import RiskParity


def _closes(seed=4, days=400):
    specs = {"A": "equity", "B": "equity", "C": "index", "D": "commodity"}
    closes = close_panel(generate_panel(specs, days=days, seed=seed))
    closes["CASH"] = np.power(1.0 + 0.04 / 252, np.arange(len(closes)))
    return closes


def test_posterior_is_a_distribution():
    closes = _closes()
    det = SoftRegimeDetector().fit(closes)
    det.reset()
    post = det.posterior(closes)
    assert set(post.keys()) == set(REGIMES)
    assert abs(sum(post.values()) - 1.0) < 1e-6
    assert all(p >= 0 for p in post.values())


def test_fit_is_robust_without_crashing():
    det = SoftRegimeDetector().fit(_closes(days=120))
    det.reset()
    post = det.posterior(_closes(days=120))
    assert abs(sum(post.values()) - 1.0) < 1e-6


def test_bull_probability_tracks_bull_regime():
    specs = {"A": "equity", "B": "equity", "C": "index"}
    panel, labels = generate_regime_panel(specs, days=720, seed=5, regime_len=80)
    closes = close_panel(panel)
    closes["CASH"] = np.power(1.0 + 0.04 / 252, np.arange(len(closes)))
    det = SoftRegimeDetector().fit(closes)
    det.reset()
    labels = np.array(labels)
    bull_p, bear_p = [], []
    for t in range(60, len(closes), 5):
        p = det.posterior(closes.iloc[: t + 1])["bull"]
        if labels[t] == "bull":
            bull_p.append(p)
        elif labels[t] == "bear":
            bear_p.append(p)
    assert np.mean(bull_p) > np.mean(bear_p)


def test_blend_coordinator_valid_simplex():
    closes = _closes()
    bank = [Momentum(), DefensiveCash(), RiskParity(), Markowitz()]
    coord = Coordinator(specialists=bank, blend=True).fit(closes)
    coord.reset()
    w = coord.weights(closes)
    assert np.isclose(w.sum(), 1.0)
    assert (w >= -1e-9).all()
    record = coord.provenance[-1]
    assert record["routed"] == "blend"
    assert abs(sum(record["posterior"].values()) - 1.0) < 1e-6
