import numpy as np

from data.synthetic import generate_regime_panel, regime_path


def test_regime_path_blocks():
    labels = regime_path(200, 80)
    assert len(labels) == 200
    assert labels[0] == "bull"
    assert set(labels) <= {"bull", "bear", "high_vol"}


def test_generator_is_deterministic():
    specs = {"A": "equity", "B": "index"}
    a, _ = generate_regime_panel(specs, days=300, seed=3, regime_len=60)
    b, _ = generate_regime_panel(specs, days=300, seed=3, regime_len=60)
    assert np.allclose(a["A"]["close"].to_numpy(), b["A"]["close"].to_numpy())


def test_bull_beats_bear_returns():
    specs = {"A": "equity", "B": "equity", "C": "index"}
    panel, labels = generate_regime_panel(specs, days=480, seed=5, regime_len=80)
    closes = panel["A"]["close"].pct_change().to_numpy()
    labels = np.array(labels)
    bull = closes[labels == "bull"]
    bear = closes[labels == "bear"]
    assert np.nanmean(bull) > np.nanmean(bear)
