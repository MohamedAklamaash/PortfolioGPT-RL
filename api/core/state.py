"""Application state management."""
import os
from typing import Optional

import pandas as pd

from data.panel import load_panel
from orchestrator.coordinator import Coordinator
from utils.seeding import set_seeds

DEFAULT_SYMBOLS = ["RELIANCE.BSE", "TCS.BSE", "INFY.BSE", "HDFCBANK.BSE", "ITC.BSE",
                   "^NSEI", "^GSPC", "GC=F"]


class AppState:
    """Global application state."""

    trader = None
    engine = None
    model = None
    market_data: Optional[pd.DataFrame] = None
    current_step: int = 0
    coordinator: Optional[Coordinator] = None
    closes: Optional[pd.DataFrame] = None
    volume: Optional[pd.DataFrame] = None
    symbols = DEFAULT_SYMBOLS


app_state = AppState()


def initialize_system():
    """Initialize coordination system."""
    _init_legacy()
    _init_coordinator()


def _init_coordinator():
    timesteps = int(os.getenv("COORD_TIMESTEPS", "4000"))
    seed = int(os.getenv("COORD_SEED", "7"))
    set_seeds(seed)
    closes, volume = load_panel(app_state.symbols, use_synthetic=True)
    coordinator = Coordinator(timesteps=timesteps, seed=seed, lookback=20).fit(closes)
    app_state.coordinator = coordinator
    app_state.closes = closes
    app_state.volume = volume


def _init_legacy():
    try:
        from stable_baselines3 import PPO

        from data.data_store import DataStore
        from orchestrator.decision_engine import DecisionEngine
        from trading.paper_trader import PaperTrader

        store = DataStore()
        available = store.list_available()
        if available:
            app_state.market_data = store.load(available[0])
        app_state.model = PPO.load("models/ppo_portfolio")
        app_state.engine = DecisionEngine(app_state.model)
        app_state.trader = PaperTrader()
    except Exception:
        app_state.trader = None
