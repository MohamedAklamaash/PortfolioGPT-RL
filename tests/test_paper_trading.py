#!/usr/bin/env python3
"""Test paper trading engine."""

from data.data_store import DataStore
from features.feature_builder import FeatureBuilder
from training.train_rl import RLTrainer
from environment.portfolio_env import PortfolioEnv
from orchestrator.decision_engine import DecisionEngine
from trading.paper_trader import PaperTrader

def main():
    symbol = "RELIANCE.BSE"
    
    print("Loading data and features...")
    store = DataStore()
    df = store.load(symbol)
    builder = FeatureBuilder()
    features = builder.build(df)
    prices = df.loc[features.index]
    
    print("Loading model and initializing systems...")
    env = PortfolioEnv(features, prices)
    trainer = RLTrainer(env)
    model = trainer.load()
    engine = DecisionEngine(model)
    
    print("\nStarting paper trading simulation...")
    trader = PaperTrader(initial_cash=100000)
    
    obs, _ = env.reset()
    
    for i in range(min(10, len(features))):
        current_price = prices.iloc[i]['close']
        volatility = features.iloc[i]['volatility_20']
        
        # Get decision
        decision = engine.decide(obs, volatility, trader.portfolio_value)
        
        # Execute trade
        trader.execute_trade(symbol, decision['final_weight'], current_price)
        
        # Update portfolio value
        trader.update_portfolio_value({symbol: current_price})
        
        if i < 3:
            print(f"\nStep {i+1}:")
            print(f"  Price: ${current_price:.2f}")
            print(f"  Target weight: {decision['final_weight']:.3f}")
            print(f"  Portfolio value: ${trader.portfolio_value:,.2f}")
        
        # Step environment
        obs, _, terminated, _, _ = env.step([decision['final_weight']])
        if terminated:
            break
    
    print("\n" + "="*50)
    print("Paper Trading Results:")
    print("="*50)
    
    metrics = trader.get_metrics()
    print(f"Initial value: ${trader.initial_cash:,.2f}")
    print(f"Final value: ${metrics['portfolio_value']:,.2f}")
    print(f"Cash remaining: ${metrics['cash']:,.2f}")
    print(f"Total return: {metrics['total_return']*100:.2f}%")
    print(f"Total trades: {metrics['total_trades']}")
    print(f"Max drawdown: {metrics['max_drawdown']*100:.2f}%")
    
    print("\nTrade History:")
    trades = trader.get_trade_history()
    if not trades.empty:
        print(trades[['action', 'shares', 'price', 'value', 'cost']].head())
    
    print("\n✓ Milestone 7 complete: Paper trading working")

if __name__ == "__main__":
    main()
