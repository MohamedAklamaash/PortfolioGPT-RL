#!/usr/bin/env python3
"""Generate synthetic market data for testing."""
import sys
import numpy as np
import pandas as pd
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.assets import ASSET_UNIVERSE

def generate_synthetic_prices(days=1000, start_price=100, volatility=0.02, drift=0.0005):
    """Generate synthetic OHLCV data using geometric Brownian motion."""
    dates = pd.date_range(end=pd.Timestamp.now(), periods=days, freq='D')
    
    returns = np.random.normal(drift, volatility, days)
    prices = start_price * np.exp(np.cumsum(returns))
    
    df = pd.DataFrame(index=dates)
    df['close'] = prices
    df['open'] = df['close'].shift(1).fillna(start_price)
    df['high'] = df[['open', 'close']].max(axis=1) * (1 + np.abs(np.random.normal(0, 0.01, days)))
    df['low'] = df[['open', 'close']].min(axis=1) * (1 - np.abs(np.random.normal(0, 0.01, days)))
    df['volume'] = np.random.randint(1000000, 10000000, days)
    
    return df[['open', 'high', 'low', 'close', 'volume']]

def main():
    output_dir = Path("data/synthetic")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    params = {
        "equity": {"volatility": 0.025, "drift": 0.0008, "start": 1000},
        "index": {"volatility": 0.018, "drift": 0.0006, "start": 15000},
        "commodity": {"volatility": 0.030, "drift": 0.0003, "start": 50},
        "cash": {"volatility": 0.0, "drift": 0.0, "start": 1}
    }
    
    assets = [k for k in ASSET_UNIVERSE.keys() if k != "CASH"]
    
    print(f"Generating synthetic data for {len(assets)} assets...")
    
    for symbol in assets:
        asset_type = ASSET_UNIVERSE[symbol]["type"]
        p = params[asset_type]
        
        df = generate_synthetic_prices(
            days=1000,
            start_price=p["start"],
            volatility=p["volatility"],
            drift=p["drift"]
        )
        
        filepath = output_dir / f"{symbol}.parquet"
        df.to_parquet(filepath)
        print(f"  {symbol}: {len(df)} rows")
    
    print(f"\nGenerated {len(assets)} synthetic datasets in {output_dir}")

if __name__ == "__main__":
    main()
