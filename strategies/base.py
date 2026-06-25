"""Strategy interface."""
import numpy as np
import pandas as pd


class Strategy:
    """Maps history to weights."""

    name = "base"

    def fit(self, prices: pd.DataFrame) -> "Strategy":
        """Optional training hook."""
        return self

    def reset(self) -> None:
        """Clear episode state."""

    def weights(self, history: pd.DataFrame) -> np.ndarray:
        """Target weights for next period."""
        raise NotImplementedError
