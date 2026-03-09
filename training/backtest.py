import numpy as np
import pandas as pd

class Backtester:
    def __init__(self, env, model):
        self.env = env
        self.model = model
    
    def run(self):
        """Run backtest and collect metrics."""
        obs, _ = self.env.reset()
        done = False
        
        portfolio_values = [self.env.initial_cash]
        actions_taken = []
        rewards = []
        
        while not done:
            action, _ = self.model.predict(obs, deterministic=True)
            obs, reward, terminated, truncated, info = self.env.step(action)
            
            portfolio_values.append(info['portfolio_value'])
            actions_taken.append(action[0])
            rewards.append(reward)
            
            done = terminated or truncated
        
        return {
            'portfolio_values': portfolio_values,
            'actions': actions_taken,
            'rewards': rewards,
            'final_value': portfolio_values[-1],
            'total_return': (portfolio_values[-1] / portfolio_values[0]) - 1,
            'sharpe_ratio': self._sharpe_ratio(rewards)
        }
    
    def _sharpe_ratio(self, rewards, risk_free_rate=0.0):
        """Calculate Sharpe ratio."""
        if len(rewards) == 0:
            return 0.0
        returns = np.array(rewards)
        excess_returns = returns - risk_free_rate
        if np.std(excess_returns) == 0:
            return 0.0
        return np.mean(excess_returns) / np.std(excess_returns) * np.sqrt(252)
