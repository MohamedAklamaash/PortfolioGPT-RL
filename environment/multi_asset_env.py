import gymnasium as gym
import numpy as np
import pandas as pd
from gymnasium import spaces
from typing import List, Dict

class MultiAssetPortfolioEnv(gym.Env):
    """Multi-asset portfolio environment for RL training."""
    
    def __init__(self, asset_data: Dict[str, pd.DataFrame], initial_cash=100000, transaction_cost=0.001):
        super().__init__()
        
        self.asset_symbols = list(asset_data.keys())
        self.n_assets = len(self.asset_symbols)
        
        # Align all dataframes to common date range
        common_index = asset_data[self.asset_symbols[0]].index
        for symbol in self.asset_symbols[1:]:
            common_index = common_index.intersection(asset_data[symbol].index)
        
        # Store aligned prices and returns
        self.prices = pd.DataFrame({
            symbol: asset_data[symbol].loc[common_index, 'close']
            for symbol in self.asset_symbols
        })
        
        self.returns = self.prices.pct_change().fillna(0)
        self.n_steps = len(self.prices)
        
        self.initial_cash = initial_cash
        self.transaction_cost = transaction_cost
        
        # Action: allocation weights for each asset (sum to 1)
        self.action_space = spaces.Box(low=0, high=1, shape=(self.n_assets,), dtype=np.float32)
        
        # State: mean returns, volatility, current weights (3 * n_assets)
        lookback = 20
        self.observation_space = spaces.Box(
            low=-np.inf, high=np.inf,
            shape=(self.n_assets * 3,),
            dtype=np.float32
        )
        
        self.lookback = lookback
        self.reset()
    
    def reset(self, seed=None, options=None):
        super().reset(seed=seed)
        self.current_step = self.lookback
        self.portfolio_value = self.initial_cash
        self.weights = np.zeros(self.n_assets)
        
        return self._get_observation(), {}
    
    def _get_observation(self):
        """Return current state: recent returns + volatility + current weights."""
        step = min(self.current_step, self.n_steps - 1)
        
        # Recent returns (lookback window) - shape: (n_assets,)
        returns_window = self.returns.iloc[max(0, step-self.lookback):step].mean().values
        
        # Rolling volatility
        volatility = self.returns.iloc[max(0, step-self.lookback):step].std().values
        
        # Current weights
        obs = np.concatenate([returns_window, volatility, self.weights])
        
        # Replace NaN/inf with 0
        obs = np.nan_to_num(obs, nan=0.0, posinf=0.0, neginf=0.0)
        return obs.astype(np.float32)
    
    def step(self, action):
        # Normalize action to sum to 1
        weights = np.array(action)
        weights = np.clip(weights, 0, 1)
        weights = weights / (weights.sum() + 1e-8)
        
        # Calculate transaction costs
        weight_change = np.abs(weights - self.weights).sum()
        cost = weight_change * self.transaction_cost * self.portfolio_value
        
        # Update weights
        self.weights = weights
        
        # Move to next step
        self.current_step += 1
        
        if self.current_step >= self.n_steps:
            terminated = True
            period_return = 0.0
        else:
            terminated = False
            # Portfolio return for this period
            period_return = (self.returns.iloc[self.current_step].values * weights).sum()
            period_return = np.nan_to_num(period_return, nan=0.0)
        
        # Update portfolio value
        self.portfolio_value = max(0, self.portfolio_value * (1 + period_return) - cost)
        
        # Reward: simple return minus transaction cost
        reward = period_return - (cost / (self.portfolio_value + 1e-8))
        reward = np.nan_to_num(reward, nan=0.0, posinf=1.0, neginf=-1.0)
        
        obs = self._get_observation()
        
        return obs, float(reward), terminated, False, {'portfolio_value': self.portfolio_value}
