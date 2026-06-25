"""Deterministic seeding."""
import os
import random

import numpy as np


def set_seeds(seed: int) -> None:
    """Seed all rng sources."""
    os.environ["PYTHONHASHSEED"] = str(seed)
    random.seed(seed)
    np.random.seed(seed)
    try:
        import torch

        torch.manual_seed(seed)
        torch.use_deterministic_algorithms(True, warn_only=True)
    except ImportError:
        pass
