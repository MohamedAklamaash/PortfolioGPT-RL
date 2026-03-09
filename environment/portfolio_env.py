import gymnasium as gym
import numpy as np
from gymnasium import spaces

class PortfolioEnv(gym.Env):
    """Portfolio allocation environment for RL."""
    
    def __init__(self, features_df, prices_df, initial_cash=100000, transaction_cost=0.001):
        super().__init__()
        
        self.features = features_df.values
        self.prices = prices_df['close'].values
        self.n_steps = len(self.features)
        self.n_features = self.features.shape[1]
        
        self.initial_cash = initial_cash
        self.transaction_cost = transaction_cost
        
        # Action: portfolio weight (0 to 1, where 1-weight is cash)
        self.action_space = spaces.Box(low=0, high=1, shape=(1,), dtype=np.float32)
        
        # State: features + portfolio weight + cash position
        self.observation_space = spaces.Box(
            low=-np.inf, high=np.inf, 
            shape=(self.n_features + 2,), 
            dtype=np.float32
        )
        
        self.reset()
    
    def reset(self, seed=None, options=None):
        super().reset(seed=seed)
        self.current_step = 0
        self.portfolio_value = self.initial_cash
        self.cash = self.initial_cash
        self.stock_held = 0
        self.portfolio_weight = 0.0
        
        return self._get_observation(), {}
    
    def _get_observation(self):
        """Return current state."""
        step = min(self.current_step, self.n_steps - 1)
        features = self.features[step]
        return np.concatenate([features, [self.portfolio_weight, self.cash / self.initial_cash]])
    
    def step(self, action):
        target_weight = float(action[0])
        current_price = self.prices[self.current_step]
        
        # Calculate portfolio rebalancing
        target_stock_value = self.portfolio_value * target_weight
        current_stock_value = self.stock_held * current_price
        trade_value = abs(target_stock_value - current_stock_value)
        cost = trade_value * self.transaction_cost
        
        # Execute trade
        self.stock_held = target_stock_value / current_price if current_price > 0 else 0
        self.cash = self.portfolio_value * (1 - target_weight) - cost
        self.portfolio_weight = target_weight
        
        # Move to next step
        self.current_step += 1
        
        if self.current_step >= self.n_steps:
            terminated = True
            next_price = current_price
        else:
            terminated = False
            next_price = self.prices[self.current_step]
        
        # Calculate new portfolio value
        new_portfolio_value = self.stock_held * next_price + self.cash
        
        # Reward: log return adjusted for risk
        returns = np.log(new_portfolio_value / self.portfolio_value) if self.portfolio_value > 0 else 0
        reward = returns - cost / self.portfolio_value
        
        self.portfolio_value = new_portfolio_value
        
        obs = self._get_observation() if not terminated else self._get_observation()
        
        return obs, reward, terminated, False, {'portfolio_value': self.portfolio_value}
