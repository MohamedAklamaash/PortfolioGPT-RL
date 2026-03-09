#!/usr/bin/env python3
"""Test feature engineering pipeline."""

from data.data_store import DataStore
from features.feature_builder import FeatureBuilder

def main():
    symbol = "RELIANCE.BSE"
    
    print(f"Loading data for {symbol}...")
    store = DataStore()
    df = store.load(symbol)
    print(f"Loaded {len(df)} rows")
    
    print("\nBuilding features...")
    builder = FeatureBuilder()
    features = builder.build(df)
    
    print(f"Generated {len(features)} feature rows with {len(features.columns)} features")
    print(f"\nFeatures: {builder.feature_names}")
    print("\nSample features:")
    print(features.tail())
    
    print("\n✓ Milestone 2 complete: Feature engineering working")

if __name__ == "__main__":
    main()
