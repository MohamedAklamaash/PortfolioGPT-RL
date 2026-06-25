"""Loud price validation."""
import numpy as np
import pandas as pd


class DataQualityError(ValueError):
    """Raised on bad price data."""


def validate_prices(df: pd.DataFrame, symbol: str = "?") -> pd.DataFrame:
    """Reject NaN, inf, non-positive."""
    if "close" not in df.columns:
        raise DataQualityError(f"{symbol}: missing close column")
    close = df["close"].to_numpy(dtype=float)
    if len(close) == 0:
        raise DataQualityError(f"{symbol}: empty series")
    if np.isnan(close).any():
        raise DataQualityError(f"{symbol}: NaN in close")
    if np.isinf(close).any():
        raise DataQualityError(f"{symbol}: inf in close")
    if (close <= 0).any():
        raise DataQualityError(f"{symbol}: non-positive close")
    if not df.index.is_monotonic_increasing:
        raise DataQualityError(f"{symbol}: non-monotonic index")
    return df


def validate_panel(panel: dict, symbols=None) -> dict:
    """Validate every symbol."""
    for symbol, df in panel.items():
        validate_prices(df, symbol)
    return panel
