import os
import pandas as pd
from pathlib import Path

class DataStore:
    def __init__(self, base_path: str = "data/storage"):
        self.base_path = Path(base_path)
        self.base_path.mkdir(parents=True, exist_ok=True)
    
    def save(self, symbol: str, df: pd.DataFrame):
        """Save dataframe as parquet."""
        filepath = self.base_path / f"{symbol}.parquet"
        df.to_parquet(filepath)
    
    def load(self, symbol: str) -> pd.DataFrame:
        """Load dataframe from parquet."""
        filepath = self.base_path / f"{symbol}.parquet"
        if not filepath.exists():
            raise FileNotFoundError(f"No data for {symbol}")
        return pd.read_parquet(filepath)
    
    def exists(self, symbol: str) -> bool:
        """Check if symbol data exists."""
        return (self.base_path / f"{symbol}.parquet").exists()
