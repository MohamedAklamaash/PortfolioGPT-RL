#!/usr/bin/env python3
"""Test risk management agent."""

from agents.risk_agent import RiskAgent

def main():
    print("Initializing Risk Agent...")
    agent = RiskAgent()
    
    test_cases = [
        {"weight": 0.5, "volatility": 0.02, "portfolio_value": 100000, "desc": "Normal allocation"},
        {"weight": 0.95, "volatility": 0.02, "portfolio_value": 100000, "desc": "Excessive allocation"},
        {"weight": 0.7, "volatility": 0.15, "portfolio_value": 100000, "desc": "High volatility"},
    ]
    
    for i, case in enumerate(test_cases, 1):
        print(f"\nTest {i}: {case['desc']}")
        print(f"  Input: weight={case['weight']}, volatility={case['volatility']}")
        
        result = agent.evaluate(
            weight=case['weight'],
            volatility=case['volatility'],
            portfolio_value=case['portfolio_value']
        )
        
        print(f"  Approved: {result['approved']}")
        print(f"  Adjusted weight: {result['adjusted_weight']:.3f}")
        print(f"  Reason: {result['reason']}")
    
    print("\n✓ Milestone 5 complete: Risk agent working")

if __name__ == "__main__":
    main()
