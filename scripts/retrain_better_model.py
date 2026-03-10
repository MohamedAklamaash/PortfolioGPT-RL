#!/usr/bin/env python3
"""Retrain RL model with all available assets."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from stable_baselines3 import PPO
from stable_baselines3.common.vec_env import DummyVecEnv
from data.data_store import DataStore
from environment.multi_asset_env import MultiAssetPortfolioEnv
from utils.assets import ASSET_UNIVERSE
import numpy as np

def load_available_assets():
    """Load all available asset data."""
    store = DataStore(base_path="data/synthetic")
    available = store.list_available()
    
    asset_data = {}
    for symbol in available:
        if symbol in ASSET_UNIVERSE:
            try:
                df = store.load(symbol)
                if len(df) > 100:
                    asset_data[symbol] = df
            except Exception as e:
                print(f"Skipping {symbol}: {e}")
    
    return asset_data

def make_env():
    """Create multi-asset environment."""
    asset_data = load_available_assets()
    
    if len(asset_data) < 2:
        raise ValueError(f"Need at least 2 assets, found {len(asset_data)}")
    
    print(f"Training on {len(asset_data)} assets: {list(asset_data.keys())}")
    return MultiAssetPortfolioEnv(asset_data)

print("Creating environment...")
env = DummyVecEnv([make_env])

print("Training PPO model...")
model = PPO(
    "MlpPolicy",
    env,
    learning_rate=0.0003,
    n_steps=2048,
    batch_size=64,
    n_epochs=10,
    gamma=0.99,
    gae_lambda=0.95,
    clip_range=0.2,
    ent_coef=0.01,
    verbose=1
)

model.learn(total_timesteps=100000)

print("\nSaving model...")
model.save("models/ppo_portfolio")

print("\nTesting model predictions...")
test_env = make_env()
obs, _ = test_env.reset()

portfolio_values = []
for i in range(20):
    action, _ = model.predict(obs, deterministic=True)
    obs, reward, done, truncated, info = test_env.step(action)
    portfolio_values.append(info['portfolio_value'])
    if done or truncated:
        obs, _ = test_env.reset()

print(f"\nModel predictions (20 steps):")
print(f"  Final value: ₹{portfolio_values[-1]:,.0f}")
print(f"  Return: {(portfolio_values[-1]/100000 - 1)*100:.2f}%")

if len(portfolio_values) > 1:
    print("\nModel trained successfully!")
else:
    print("\nModel may need more training")
