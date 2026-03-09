#!/usr/bin/env python3
"""Test decision orchestration."""

from data.data_store import DataStore
from features.feature_builder import FeatureBuilder
from environment.portfolio_env import PortfolioEnv
from training.train_rl import RLTrainer
from orchestrator.decision_engine import DecisionEngine

def main():
    symbol = "RELIANCE.BSE"
    
    print("Loading data and features...")
    store = DataStore()
    df = store.load(symbol)
    builder = FeatureBuilder()
    features = builder.build(df)
    prices = df.loc[features.index]
    
    print("Loading trained model...")
    env = PortfolioEnv(features, prices)
    trainer = RLTrainer(env)
    model = trainer.load()
    
    print("\nInitializing Decision Engine...")
    engine = DecisionEngine(model)
    
    # Test with a few observations
    obs, _ = env.reset()
    
    for i in range(3):
        volatility = features.iloc[i]['volatility_20']
        
        decision = engine.decide(
            observation=obs,
            volatility=volatility,
            portfolio_value=100000
        )
        
        print(f"\nDecision {i+1}:")
        print(f"  RL weight: {decision['rl_weight']:.3f}")
        print(f"  Risk approved: {decision['risk_approved']}")
        print(f"  Final weight: {decision['final_weight']:.3f}")
        print(f"  Adjustment: {decision['adjustment']:.3f}")
        print(f"  Reason: {decision['risk_reason'][:80]}...")
        
        # Step environment
        obs, _, terminated, _, _ = env.step([decision['final_weight']])
        if terminated:
            break
    
    print("\n✓ Milestone 6 complete: Decision orchestration working")

if __name__ == "__main__":
    main()
