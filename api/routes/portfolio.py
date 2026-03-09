"""Portfolio metrics endpoints."""
from fastapi import APIRouter, HTTPException
from api.core.state import app_state

router = APIRouter(prefix="/portfolio", tags=["portfolio"])

@router.get("/metrics")
def get_metrics():
    """Get current portfolio metrics."""
    if not app_state.trader:
        raise HTTPException(status_code=503, detail="System not initialized")
    
    metrics = app_state.trader.get_metrics()
    return {
        "portfolio_value": metrics['portfolio_value'],
        "cash": metrics['cash'],
        "total_return": metrics['total_return'],
        "total_trades": metrics['total_trades'],
        "max_drawdown": metrics['max_drawdown']
    }

@router.get("/history")
def get_portfolio_history():
    """Get portfolio value history."""
    if not app_state.trader:
        raise HTTPException(status_code=503, detail="System not initialized")
    
    return {
        "history": [
            {"timestamp": v['timestamp'].isoformat(), "value": v['value']}
            for v in app_state.trader.value_history
        ]
    }

@router.get("/holdings")
def get_holdings():
    """Get current holdings."""
    if not app_state.trader:
        raise HTTPException(status_code=503, detail="System not initialized")
    
    return {
        "holdings": app_state.trader.holdings,
        "cash": app_state.trader.cash
    }
