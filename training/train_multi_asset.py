#!/usr/bin/env python3
"""Train RL model on all available assets."""
from stable_baselines3 import PPO
from stable_baselines3.common.vec_env import DummyVecEnv
from data.data_store import DataStore
from environment.multi_asset_env import MultiAssetPortfolioEnv
from utils.assets import ASSET_UNIVERSE

def load_available_assets():
    """Load all available asset data."""
    store = DataStore()
    available = store.list_available()
    
    asset_data = {}
    for symbol in available:
        if symbol in ASSET_UNIVERSE:
            try:
                df = store.load(symbol)
                if len(df) > 100:  # Minimum data requirement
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

print("Loading asset data...")
env = DummyVecEnv([make_env])

print("\nTraining PPO model...")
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

print("\nTesting model...")
test_env = make_env()
obs, _ = test_env.reset()

portfolio_values = []
for i in range(50):
    action, _ = model.predict(obs, deterministic=True)
    obs, reward, done, truncated, info = test_env.step(action)
    portfolio_values.append(info['portfolio_value'])
    if done or truncated:
        obs, _ = test_env.reset()

print(f"\nPortfolio performance (50 steps):")
print(f"  Final value: ₹{portfolio_values[-1]:,.0f}")
print(f"  Return: {(portfolio_values[-1]/100000 - 1)*100:.2f}%")
print(f"  Max value: ₹{max(portfolio_values):,.0f}")
print(f"  Min value: ₹{min(portfolio_values):,.0f}")
print("\nModel trained successfully!")
