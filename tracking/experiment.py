"""Lightweight JSON run logger."""
import hashlib
import json
import time
from pathlib import Path

import numpy as np


def _encode(obj):
    if isinstance(obj, (np.floating, np.integer)):
        return obj.item()
    if isinstance(obj, np.ndarray):
        return obj.tolist()
    raise TypeError(f"unserializable {type(obj)}")


class ExperimentTracker:
    """Persist params and metrics."""

    def __init__(self, root="runs"):
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)

    def log(self, name, params, metrics):
        """Write one run record."""
        stamp = time.strftime("%Y%m%d-%H%M%S")
        digest = hashlib.sha1(json.dumps(params, sort_keys=True, default=str).encode()).hexdigest()[:8]
        run_dir = self.root / f"{stamp}-{name}-{digest}"
        run_dir.mkdir(parents=True, exist_ok=True)
        record = {"name": name, "params": params, "metrics": metrics}
        path = run_dir / "run.json"
        path.write_text(json.dumps(record, indent=2, default=_encode))
        return path
