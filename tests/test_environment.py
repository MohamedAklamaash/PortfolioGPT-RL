#!/usr/bin/env python3
"""Test RL portfolio environment."""

from data.data_store import DataStore
from features.feature_builder import FeatureBuilder
from environment.portfolio_env import PortfolioEnv
import numpy as np

def main():
    symbol = "RELIANCE.BSE"
    
    print(f"Loading data for {symbol}...")
    store = DataStore()
    df = store.load(symbol)
    
    print("Building features...")
    builder = FeatureBuilder()
    features = builder.build(df)
    
    # Align prices with features
    prices = df.loc[features.index]
    
    print(f"\nCreating environment with {len(features)} steps...")
    env = PortfolioEnv(features, prices)
    
    print(f"Observation space: {env.observation_space.shape}")
    print(f"Action space: {env.action_space.shape}")
    
    # Test episode
    print("\nRunning test episode...")
    obs, info = env.reset()
    total_reward = 0
    
    for i in range(min(10, len(features))):
        action = env.action_space.sample()  # Random action
        obs, reward, terminated, truncated, info = env.step(action)
        total_reward += reward
        
        if i < 3:
            print(f"Step {i}: action={action[0]:.3f}, reward={reward:.6f}, portfolio_value={info['portfolio_value']:.2f}")
        
        if terminated:
            break
    
    print(f"\nTotal reward: {total_reward:.6f}")
    print(f"Final portfolio value: {info['portfolio_value']:.2f}")
    print("\n✓ Milestone 3 complete: RL environment working")

if __name__ == "__main__":
    main()
