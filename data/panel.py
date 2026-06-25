"""Validated price panel loading."""
import numpy as np
import pandas as pd

from data.data_store import DataStore
from data.quality import validate_panel

RISK_FREE_DAILY = 0.04 / 252


def attach_cash(closes, volume, cash="CASH"):
    """Append risk-free cash leg."""
    closes = closes.copy()
    volume = volume.copy()
    closes[cash] = np.power(1.0 + RISK_FREE_DAILY, np.arange(len(closes)))
    volume[cash] = volume.to_numpy().max() if volume.size else 1e9
    return closes, volume


def frames_from_panel(panel, include_cash=True, cash="CASH"):
    """Closes and dollar volume."""
    closes = pd.DataFrame({s: df["close"] for s, df in panel.items()}).dropna()
    volume = pd.DataFrame(
        {s: df["close"] * df.get("volume", 0) for s, df in panel.items()}
    ).reindex(closes.index)
    if include_cash:
        return attach_cash(closes, volume, cash)
    return closes, volume


def load_panel(symbols, use_synthetic=True, min_rows=100, include_cash=True, cash="CASH"):
    """Load aligned closes and volume."""
    store = DataStore(use_synthetic=use_synthetic)
    available = [s for s in symbols if store.exists(s)]
    panel = {}
    for symbol in available:
        df = store.load(symbol)
        if len(df) >= min_rows:
            panel[symbol] = df
    if len(panel) < 2:
        raise ValueError("need at least two assets")
    validate_panel(panel)
    return frames_from_panel(panel, include_cash=include_cash, cash=cash)
