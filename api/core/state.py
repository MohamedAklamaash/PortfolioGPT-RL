"""Application state management."""
from typing import Optional
from data.data_store import DataStore
from features.feature_builder import FeatureBuilder
from environment.portfolio_env import PortfolioEnv
from training.train_rl import RLTrainer
from orchestrator.decision_engine import DecisionEngine
from trading.paper_trader import PaperTrader
import pandas as pd

class AppState:
    """Global application state."""
    trader: Optional[PaperTrader] = None
    engine: Optional[DecisionEngine] = None
    features: Optional[pd.DataFrame] = None
    prices: Optional[pd.DataFrame] = None
    current_step: int = 0
    symbol: str = "RELIANCE.BSE"

app_state = AppState()

def initialize_system():
    """Initialize trading system."""
    store = DataStore()
    df = store.load(app_state.symbol)
    builder = FeatureBuilder()
    app_state.features = builder.build(df)
    app_state.prices = df.loc[app_state.features.index]
    
    env = PortfolioEnv(app_state.features, app_state.prices)
    trainer = RLTrainer(env)
    model = trainer.load()
    app_state.engine = DecisionEngine(model)
    app_state.trader = PaperTrader()
    app_state.current_step = 0
