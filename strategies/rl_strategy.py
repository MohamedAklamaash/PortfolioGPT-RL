"""PPO allocation strategy."""
import numpy as np
import pandas as pd

from strategies.base import Strategy


class RLStrategy(Strategy):
    """Trainable PPO policy."""

    name = "rl_ppo"

    def __init__(self, lookback=20, timesteps=20000, seed=7, transaction_cost=0.001):
        self.lookback = lookback
        self.timesteps = timesteps
        self.seed = seed
        self.transaction_cost = transaction_cost
        self.model = None
        self._cur_w = None

    def fit(self, prices):
        from stable_baselines3 import PPO
        from stable_baselines3.common.utils import set_random_seed

        from environment.multi_asset_env import MultiAssetPortfolioEnv

        set_random_seed(self.seed)
        asset_data = {s: prices[[s]].rename(columns={s: "close"}) for s in prices.columns}
        env = MultiAssetPortfolioEnv(asset_data, transaction_cost=self.transaction_cost)
        env.lookback = self.lookback
        self.model = PPO("MlpPolicy", env, seed=self.seed, n_steps=512, batch_size=64,
                         verbose=0)
        self.model.learn(total_timesteps=self.timesteps)
        return self

    def reset(self):
        self._cur_w = None

    def weights(self, history):
        k = history.shape[1]
        if self.model is None:
            return np.full(k, 1.0 / k)
        if self._cur_w is None:
            self._cur_w = np.zeros(k)
        rets = history.pct_change().tail(self.lookback)
        mean = np.nan_to_num(rets.mean().to_numpy(dtype=float))
        vol = np.nan_to_num(rets.std().to_numpy(dtype=float))
        obs = np.concatenate([mean, vol, self._cur_w]).astype(np.float32)
        action, _ = self.model.predict(obs, deterministic=True)
        w = np.clip(np.asarray(action, dtype=float), 0.0, 1.0)
        w = w / w.sum() if w.sum() > 0 else np.full(k, 1.0 / k)
        self._cur_w = w
        return w
