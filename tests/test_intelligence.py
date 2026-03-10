#!/usr/bin/env python3
"""Test Portfolio-GPT-RL endpoints."""
import requests
import json
import sys

BASE_URL = "http://localhost:8000"

def test_market_signals():
    """Test market signals endpoint."""
    print("Testing /intelligence/market-signals...")
    try:
        response = requests.get(f"{BASE_URL}/intelligence/market-signals", timeout=5)
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Market Regime: {data.get('market_regime')}")
            print(f"Volatility: {data.get('volatility')}")
            print(f"Momentum: {data.get('momentum'):.4f}")
        else:
            print(f"Error: {response.text}")
            return False
    except Exception as e:
        print(f"Error: {e}")
        return False
    print()
    return True

def test_portfolio_idea():
    """Test portfolio idea endpoint."""
    print("Testing /intelligence/portfolio-idea...")
    
    test_amounts = [100, 1000, 10000]
    
    for amount in test_amounts:
        print(f"\n  Testing with ₹{amount}...")
        try:
            payload = {"investment_amount": amount}
            response = requests.post(
                f"{BASE_URL}/intelligence/portfolio-idea",
                json=payload,
                timeout=10
            )
            print(f"  Status: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                print(f"  Investment: ₹{data['investment_amount']}")
                print(f"  Portfolio:")
                for asset, pct in data['portfolio']['percentage'].items():
                    rupees = data['portfolio']['rupees'][asset]
                    print(f"     - {asset}: {pct:.1f}% (₹{rupees:.2f})")
                print(f"  Explanation: {data['explanation'][:100]}...")
            else:
                print(f"  Error: {response.text}")
                return False
        except Exception as e:
            print(f"  Error: {e}")
            return False
    
    print()
    return True

if __name__ == "__main__":
    print("=" * 60)
    print("Portfolio-GPT-RL - API Test")
    print("=" * 60)
    print()
    
    try:
        success = True
        success = test_market_signals() and success
        success = test_portfolio_idea() and success
        
        if success:
            print("All tests completed successfully!")
            sys.exit(0)
        else:
            print("Some tests failed")
            sys.exit(1)
    except Exception as e:
        print(f"Fatal error: {e}")
        sys.exit(1)
