#!/usr/bin/env python3
"""Test RL training and backtesting."""

from data.data_store import DataStore
from features.feature_builder import FeatureBuilder
from environment.portfolio_env import PortfolioEnv
from training.train_rl import RLTrainer
from training.backtest import Backtester

def main():
    symbol = "RELIANCE.BSE"
    
    print(f"Loading data for {symbol}...")
    store = DataStore()
    df = store.load(symbol)
    
    print("Building features...")
    builder = FeatureBuilder()
    features = builder.build(df)
    prices = df.loc[features.index]
    
    print(f"\nCreating environment...")
    env = PortfolioEnv(features, prices)
    
    print(f"Training PPO policy (5000 steps)...")
    trainer = RLTrainer(env)
    model = trainer.train(total_timesteps=5000, verbose=0)
    
    print("Saving model...")
    trainer.save()
    
    print("\nRunning backtest...")
    backtester = Backtester(env, model)
    results = backtester.run()
    
    print(f"\nBacktest Results:")
    print(f"  Initial value: ${env.initial_cash:,.2f}")
    print(f"  Final value: ${results['final_value']:,.2f}")
    print(f"  Total return: {results['total_return']*100:.2f}%")
    print(f"  Sharpe ratio: {results['sharpe_ratio']:.3f}")
    print(f"  Avg action: {sum(results['actions'])/len(results['actions']):.3f}")
    
    print("\n✓ Milestone 4 complete: RL training working")

if __name__ == "__main__":
    main()
