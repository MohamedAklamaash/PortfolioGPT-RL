"""Trading execution endpoints."""
from fastapi import APIRouter, HTTPException
from api.core.state import app_state

router = APIRouter(prefix="/trading", tags=["trading"])

@router.get("/trades")
def get_trades():
    """Get trade history."""
    if not app_state.trader:
        raise HTTPException(status_code=503, detail="System not initialized")
    
    trades = app_state.trader.get_trade_history()
    if trades.empty:
        return {"trades": []}
    
    return {"trades": trades.to_dict(orient='records')}

@router.post("/step")
def execute_step():
    """Execute one trading step."""
    if not app_state.trader or not app_state.engine:
        raise HTTPException(status_code=503, detail="System not initialized")
    
    if app_state.current_step >= len(app_state.features):
        raise HTTPException(status_code=400, detail="No more steps available")
    
    current_price = app_state.prices.iloc[app_state.current_step]['close']
    volatility = app_state.features.iloc[app_state.current_step]['volatility_20']
    
    # Get observation
    obs = app_state.features.iloc[app_state.current_step].values
    obs = list(obs) + [0.0, app_state.trader.cash / app_state.trader.initial_cash]
    
    # Make decision
    decision = app_state.engine.decide(obs, volatility, app_state.trader.portfolio_value)
    
    # Execute trade
    app_state.trader.execute_trade(app_state.symbol, decision['final_weight'], current_price)
    app_state.trader.update_portfolio_value({app_state.symbol: current_price})
    
    app_state.current_step += 1
    
    return {
        "step": app_state.current_step,
        "price": current_price,
        "decision": decision,
        "portfolio_value": app_state.trader.portfolio_value
    }

@router.post("/reset")
def reset_simulation():
    """Reset trading simulation."""
    if not app_state.trader:
        raise HTTPException(status_code=503, detail="System not initialized")
    
    app_state.current_step = 0
    app_state.trader.reset()
    return {"status": "reset", "initial_cash": app_state.trader.initial_cash}
