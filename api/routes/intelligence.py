"""Market intelligence endpoints."""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import numpy as np
from api.core.state import app_state
from signals.market_signals import MarketSignals
from allocation.allocation_engine import AllocationEngine
from allocation.asset_selector import AssetSelector
from reasoning.explanation_agent import ExplanationAgent

router = APIRouter(prefix="/intelligence", tags=["intelligence"])

class PortfolioRequest(BaseModel):
    investment_amount: float
    top_k: int = 9  # Number of assets to select

@router.get("/market-signals")
def get_market_signals():
    """Get current market signals."""
    if app_state.trader is None or app_state.market_data is None:
        raise HTTPException(status_code=503, detail="System not initialized")
    
    signal_engine = MarketSignals()
    signals = signal_engine.extract_signals(app_state.market_data)
    return signals

@router.post("/portfolio-idea")
def get_portfolio_idea(request: PortfolioRequest):
    """Get AI portfolio allocation for given investment amount."""
    if app_state.model is None or app_state.market_data is None:
        raise HTTPException(status_code=503, detail="System not initialized")
    
    signal_engine = MarketSignals()
    signals = signal_engine.extract_signals(app_state.market_data)
    
    regime = signals.get('market_regime', 'sideways')
    volatility = signals.get('volatility', 'moderate')
    momentum = signals.get('momentum', 0.0)
    
    if regime == 'bullish':
        base_equity = 0.65
    elif regime == 'bearish':
        base_equity = 0.25
    else:  # sideways
        base_equity = 0.45
    
    if volatility == 'high':
        base_equity *= 0.7
    elif volatility == 'low':
        base_equity *= 1.2
    
    base_equity += momentum * 0.5
    
    equity_allocation = float(np.clip(base_equity, 0.15, 0.85))
    
    selector = AssetSelector()
    selected_assets = selector.select_top_k(signals, k=request.top_k)
    
    portfolio_weights = selector.allocate_weights(selected_assets, equity_allocation)
    
    allocation_engine = AllocationEngine()
    allocation = allocation_engine.convert_to_rupees(request.investment_amount, portfolio_weights)
    
    explanation_agent = ExplanationAgent()
    explanation = explanation_agent.generate_explanation(signals, portfolio_weights)
    
    asset_details = {
        asset_info["name"]: {
            "type": asset_info["type"],
            "sector": asset_info.get("sector", "N/A"),
            "region": asset_info["region"],
            "score": score
        }
        for _, asset_info, score in selected_assets
    }
    
    return {
        "investment_amount": allocation["investment_amount"],
        "portfolio": {
            "percentage": allocation["percentage_allocation"],
            "rupees": allocation["rupee_allocation"]
        },
        "signals": signals,
        "explanation": explanation,
        "asset_details": asset_details,
        "total_assets_evaluated": len(selector.select_top_k(signals, k=100)),
        "top_k_selected": request.top_k,
        "equity_allocation": equity_allocation
    }
