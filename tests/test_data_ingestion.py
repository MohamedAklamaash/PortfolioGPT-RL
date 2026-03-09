#!/usr/bin/env python3
"""Test Alpha Vantage data ingestion."""

from data.alphavantage_client import AlphaVantageClient
from data.data_store import DataStore

def main():
    # Test with a NIFTY stock (Reliance Industries on NSE)
    symbol = "RELIANCE.BSE"
    
    print(f"Fetching data for {symbol}...")
    client = AlphaVantageClient()
    df = client.fetch_daily(symbol, outputsize="compact")
    
    print(f"Fetched {len(df)} rows")
    print(f"Date range: {df.index.min()} to {df.index.max()}")
    print("\nSample data:")
    print(df.tail())
    
    print(f"\nSaving to storage...")
    store = DataStore()
    store.save(symbol, df)
    
    print(f"Verifying load...")
    loaded = store.load(symbol)
    assert len(loaded) == len(df), "Data mismatch"
    
    print("✓ Milestone 1 complete: Data ingestion working")

if __name__ == "__main__":
    main()
