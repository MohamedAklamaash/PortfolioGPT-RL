"""Purged walk-forward splitting."""
from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class Fold:
    """One train/test window."""

    train: pd.DatetimeIndex
    test: pd.DatetimeIndex


class WalkForwardSplitter:
    """Embargoed rolling folds."""

    def __init__(self, train_size, test_size, embargo, mode="rolling"):
        if embargo < 0 or train_size <= 0 or test_size <= 0:
            raise ValueError("invalid split sizes")
        if mode not in ("rolling", "expanding"):
            raise ValueError("mode must be rolling or expanding")
        self.train_size = train_size
        self.test_size = test_size
        self.embargo = embargo
        self.mode = mode

    def split(self, index):
        """Yield ordered folds."""
        index = pd.DatetimeIndex(index)
        n = len(index)
        folds = []
        start = 0
        train_end = self.train_size
        while True:
            test_start = train_end + self.embargo
            test_end = test_start + self.test_size
            if test_end > n:
                break
            train_start = 0 if self.mode == "expanding" else start
            train_idx = index[train_start:train_end]
            test_idx = index[test_start:test_end]
            fold = Fold(train_idx, test_idx)
            self._check(fold)
            folds.append(fold)
            start += self.test_size
            train_end += self.test_size
        return folds

    def _check(self, fold):
        if fold.train.intersection(fold.test).size:
            raise AssertionError("train/test overlap")
        gap = (fold.test[0] - fold.train[-1])
        if fold.test[0] <= fold.train[-1]:
            raise AssertionError("test precedes train")
