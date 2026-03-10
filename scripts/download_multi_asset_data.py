#!/usr/bin/env python3
"""Download data for multiple assets."""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from data.alphavantage_client import AlphaVantageClient
from data.data_store import DataStore
from utils.assets import ASSET_UNIVERSE

def download_multi_asset_data():
    """Download data for all assets in universe."""
    client = AlphaVantageClient()
    store = DataStore()
    
    assets_to_download = [k for k in ASSET_UNIVERSE.keys() if k != "CASH"]
    
    print(f"Downloading data for {len(assets_to_download)} assets...")
    print()
    
    success_count = 0
    for i, symbol in enumerate(assets_to_download, 1):
        try:
            print(f"[{i}/{len(assets_to_download)}] {symbol}...", end=" ", flush=True)
            df = client.fetch_daily(symbol)
            store.save(symbol, df)
            print(f"✓ {len(df)} rows")
            success_count += 1
            
            # Rate limiting: 5 calls/min for free tier, 25 calls/day for free
            if i < len(assets_to_download):
                time.sleep(15)
        except Exception as e:
            error_msg = str(e)
            if "Rate limit" in error_msg:
                print(f"✗ Rate limited - wait 60s")
                time.sleep(60)
            else:
                print(f"✗ {e}")
    
    print()
    print(f"Downloaded {success_count}/{len(assets_to_download)} assets")
    return success_count > 0

if __name__ == "__main__":
    success = download_multi_asset_data()
    sys.exit(0 if success else 1)
