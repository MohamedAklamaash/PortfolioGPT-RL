"""Application state management."""
from typing import Optional
from data.data_store import DataStore
from orchestrator.decision_engine import DecisionEngine
from trading.paper_trader import PaperTrader
from stable_baselines3 import PPO
import pandas as pd

class AppState:
    """Global application state."""
    trader: Optional[PaperTrader] = None
    engine: Optional[DecisionEngine] = None
    model: Optional[any] = None
    market_data: Optional[pd.DataFrame] = None
    current_step: int = 0

app_state = AppState()

def initialize_system():
    """Initialize trading system."""
    store = DataStore()
    
    # Load market data from any available asset for signals
    available = store.list_available()
    if not available:
        raise ValueError("No asset data available. Run download_multi_asset_data.py first")
    
    # Use first available asset for market signals
    app_state.market_data = store.load(available[0])
    
    # Load trained multi-asset model
    try:
        app_state.model = PPO.load("models/ppo_portfolio")
    except Exception as e:
        raise ValueError(f"Model not found. Run train_multi_asset.py first: {e}")
    
    app_state.engine = DecisionEngine(app_state.model)
    app_state.trader = PaperTrader()
    app_state.current_step = 0
