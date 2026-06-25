import pandas as pd
import pytest

from backtesting.walk_forward import WalkForwardSplitter


def _index(n):
    return pd.date_range("2015-01-01", periods=n, freq="B")


def test_folds_have_no_overlap_and_embargo():
    idx = _index(900)
    splitter = WalkForwardSplitter(train_size=300, test_size=100, embargo=20)
    folds = splitter.split(idx)
    assert folds
    for fold in folds:
        assert fold.train.intersection(fold.test).size == 0
        assert fold.test[0] > fold.train[-1]
        gap = idx.get_loc(fold.test[0]) - idx.get_loc(fold.train[-1])
        assert gap >= 20


def test_test_windows_are_ordered_and_advance():
    idx = _index(900)
    folds = WalkForwardSplitter(300, 100, 10).split(idx)
    starts = [idx.get_loc(f.test[0]) for f in folds]
    assert starts == sorted(starts)
    assert len(set(starts)) == len(starts)


def test_invalid_sizes_rejected():
    with pytest.raises(ValueError):
        WalkForwardSplitter(0, 100, 10)
    with pytest.raises(ValueError):
        WalkForwardSplitter(100, 100, -1)
