from stable_baselines3 import PPO
from stable_baselines3.common.vec_env import DummyVecEnv
from environment.portfolio_env import PortfolioEnv
import os

class RLTrainer:
    def __init__(self, env, model_path="models/ppo_portfolio"):
        self.env = DummyVecEnv([lambda: env])
        self.model_path = model_path
        self.model = None
    
    def train(self, total_timesteps=10000, verbose=1):
        """Train PPO policy."""
        self.model = PPO(
            "MlpPolicy",
            self.env,
            verbose=verbose,
            learning_rate=3e-4,
            n_steps=2048,
            batch_size=64,
            n_epochs=10,
        )
        
        self.model.learn(total_timesteps=total_timesteps)
        return self.model
    
    def save(self):
        """Save trained model."""
        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
        self.model.save(self.model_path)
    
    def load(self):
        """Load trained model."""
        self.model = PPO.load(self.model_path, env=self.env)
        return self.model
