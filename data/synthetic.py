"""Deterministic synthetic prices."""
import numpy as np
import pandas as pd

_TYPE_PARAMS = {
    "equity": {"vol": 0.025, "drift": 0.0008, "start": 1000.0},
    "index": {"vol": 0.018, "drift": 0.0006, "start": 15000.0},
    "commodity": {"vol": 0.030, "drift": 0.0003, "start": 50.0},
    "cash": {"vol": 0.0, "drift": 0.00005, "start": 1.0},
}


def generate_asset(rng, days, start, vol, drift):
    """One GBM OHLCV frame."""
    dates = pd.date_range(end=pd.Timestamp("2024-01-01"), periods=days, freq="B")
    returns = rng.normal(drift, vol, days)
    close = start * np.exp(np.cumsum(returns))
    df = pd.DataFrame(index=dates)
    df["close"] = close
    df["open"] = df["close"].shift(1).bfill()
    noise_hi = np.abs(rng.normal(0, 0.01, days))
    noise_lo = np.abs(rng.normal(0, 0.01, days))
    df["high"] = df[["open", "close"]].max(axis=1) * (1 + noise_hi)
    df["low"] = df[["open", "close"]].min(axis=1) * (1 - noise_lo)
    df["volume"] = rng.integers(1_000_000, 10_000_000, days).astype(float)
    return df[["open", "high", "low", "close", "volume"]]


def generate_panel(specs, days=1000, seed=7):
    """Deterministic multi-asset panel."""
    rng = np.random.default_rng(seed)
    panel = {}
    for symbol, asset_type in specs.items():
        p = _TYPE_PARAMS[asset_type]
        panel[symbol] = generate_asset(rng, days, p["start"], p["vol"], p["drift"])
    return panel


def close_panel(panel):
    """Aligned close-price frame."""
    frame = pd.DataFrame({s: df["close"] for s, df in panel.items()})
    return frame.dropna()


_REGIME_DYNAMICS = {
    "bull": {"drift": 0.0014, "vol": 0.010},
    "bear": {"drift": -0.0013, "vol": 0.016},
    "high_vol": {"drift": 0.0001, "vol": 0.032},
}

_REGIME_CYCLE = ["bull", "high_vol", "bear", "bull", "bear", "high_vol"]

_TYPE_BETA = {"equity": 1.15, "index": 1.0, "commodity": 0.45, "cash": 0.0}
_TYPE_IDIO = {"equity": 0.010, "index": 0.006, "commodity": 0.014, "cash": 0.0}


def regime_path(days, regime_len):
    """Block sequence of regimes."""
    labels = []
    i = 0
    while len(labels) < days:
        labels.extend([_REGIME_CYCLE[i % len(_REGIME_CYCLE)]] * regime_len)
        i += 1
    return labels[:days]


def _ohlcv_from_returns(rng, days, start, returns):
    dates = pd.date_range(end=pd.Timestamp("2024-01-01"), periods=days, freq="B")
    close = start * np.exp(np.cumsum(returns))
    df = pd.DataFrame(index=dates)
    df["close"] = close
    df["open"] = df["close"].shift(1).bfill()
    df["high"] = df[["open", "close"]].max(axis=1) * (1 + np.abs(rng.normal(0, 0.01, days)))
    df["low"] = df[["open", "close"]].min(axis=1) * (1 - np.abs(rng.normal(0, 0.01, days)))
    df["volume"] = rng.integers(1_000_000, 10_000_000, days).astype(float)
    return df[["open", "high", "low", "close", "volume"]]


def generate_regime_panel(specs, days=1000, seed=11, regime_len=80):
    """Regime-switching multi-asset panel."""
    rng = np.random.default_rng(seed)
    labels = regime_path(days, regime_len)
    market = np.array([rng.normal(_REGIME_DYNAMICS[l]["drift"], _REGIME_DYNAMICS[l]["vol"])
                       for l in labels])
    panel = {}
    for symbol, asset_type in specs.items():
        p = _TYPE_PARAMS[asset_type]
        beta = _TYPE_BETA[asset_type]
        idio = _TYPE_IDIO[asset_type]
        returns = beta * market + rng.normal(0, idio, days)
        panel[symbol] = _ohlcv_from_returns(rng, days, p["start"], returns)
    return panel, labels
