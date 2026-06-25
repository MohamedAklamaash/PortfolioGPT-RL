"""Specialist bank assembly."""
from strategies.benchmarks import BuyAndHold, EqualWeight, Markowitz
from strategies.defensive import DefensiveCash, MinVariance
from strategies.momentum import Momentum
from strategies.risk_parity import RiskParity
from strategies.rl_strategy import RLStrategy


def build_specialists(timesteps=15000, seed=7, lookback=20):
    """Heterogeneous strategy bank."""
    return [
        RLStrategy(timesteps=timesteps, seed=seed, lookback=lookback),
        Markowitz(),
        RiskParity(),
        Momentum(),
        MinVariance(),
        DefensiveCash(),
    ]


def build_baselines():
    """Naive reference strategies."""
    return [EqualWeight(), BuyAndHold()]
