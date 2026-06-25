import numpy as np
import pandas as pd
import pytest

from data.quality import DataQualityError, validate_prices


def _frame(values):
    idx = pd.date_range("2020-01-01", periods=len(values), freq="B")
    return pd.DataFrame({"close": values}, index=idx)


def test_clean_prices_pass():
    df = _frame([100.0, 101.0, 102.0])
    assert validate_prices(df) is df


def test_nan_fails_loud():
    with pytest.raises(DataQualityError):
        validate_prices(_frame([100.0, np.nan, 102.0]))


def test_inf_fails_loud():
    with pytest.raises(DataQualityError):
        validate_prices(_frame([100.0, np.inf, 102.0]))


def test_non_positive_fails_loud():
    with pytest.raises(DataQualityError):
        validate_prices(_frame([100.0, 0.0, 102.0]))


def test_missing_close_fails():
    df = pd.DataFrame({"open": [1.0, 2.0]})
    with pytest.raises(DataQualityError):
        validate_prices(df)
