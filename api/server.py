from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import sys
sys.path.insert(0, '..')

from api.core.state import initialize_system
from api.routes import health, portfolio, trading

app = FastAPI(
    title="RL Portfolio Optimizer API",
    description="Agentic Reinforcement Learning Portfolio Optimizer for Indian Equity Markets",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health.router)
app.include_router(portfolio.router)
app.include_router(trading.router)

@app.on_event("startup")
async def startup():
    """Initialize trading system on startup."""
    initialize_system()

