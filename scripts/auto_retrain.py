#!/usr/bin/env python3
"""Automated data refresh and model retraining pipeline."""
import sys
import time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from data.alphavantage_client import AlphaVantageClient
from data.data_store import DataStore
from utils.assets import ASSET_UNIVERSE
from stable_baselines3 import PPO
from stable_baselines3.common.vec_env import DummyVecEnv
from environment.multi_asset_env import MultiAssetPortfolioEnv

def refresh_data():
    """Download latest data for all assets."""
    client = AlphaVantageClient()
    store = DataStore()
    
    assets_to_update = [k for k in ASSET_UNIVERSE.keys() if k != "CASH"]
    
    print(f"[{datetime.now()}] Refreshing {len(assets_to_update)} assets...")
    
    success_count = 0
    for symbol in assets_to_update:
        try:
            df = client.fetch_daily(symbol, outputsize="compact")  # Last 100 days
            store.save(symbol, df)
            success_count += 1
            time.sleep(12)  # Rate limiting
        except Exception as e:
            print(f"  {symbol}: {e}")
    
    print(f"  Updated {success_count}/{len(assets_to_update)} assets")
    return success_count

def load_available_assets():
    """Load all available asset data."""
    store = DataStore()
    available = store.list_available()
    
    asset_data = {}
    for symbol in available:
        if symbol in ASSET_UNIVERSE:
            try:
                df = store.load(symbol)
                if len(df) > 100:
                    asset_data[symbol] = df
            except Exception as e:
                pass
    
    return asset_data

def retrain_model():
    """Retrain RL model with latest data."""
    print(f"[{datetime.now()}] Retraining model...")
    
    asset_data = load_available_assets()
    
    if len(asset_data) < 2:
        print(f"  Insufficient data: {len(asset_data)} assets")
        return False
    
    print(f"  Training on {len(asset_data)} assets")
    
    env = DummyVecEnv([lambda: MultiAssetPortfolioEnv(asset_data)])
    
    model = PPO(
        "MlpPolicy",
        env,
        learning_rate=0.0003,
        n_steps=2048,
        batch_size=64,
        n_epochs=10,
        gamma=0.99,
        verbose=0
    )
    
    model.learn(total_timesteps=50000)
    model.save("models/ppo_portfolio")
    
    print(f"  Model saved")
    return True

if __name__ == "__main__":
    print(f"Starting automated pipeline at {datetime.now()}")
    
    # Refresh data
    updated = refresh_data()
    
    if updated > 0:
        # Retrain model
        success = retrain_model()
        sys.exit(0 if success else 1)
    else:
        print("No data updated, skipping retraining")
        sys.exit(1)
