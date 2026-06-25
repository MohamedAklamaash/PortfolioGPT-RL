from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import sys
sys.path.insert(0, '..')

from api.core.state import initialize_system
from api.routes import health, portfolio, trading, intelligence, coordinator


@asynccontextmanager
async def lifespan(app):
    initialize_system()
    yield


app = FastAPI(
    lifespan=lifespan,
    title="Portfolio-GPT-RL",
    description="""
## AI-Driven Portfolio Intelligence for Indian Equity Markets

This platform uses **reinforcement learning** and **AI agents** to analyze market conditions 
and generate diversified portfolio allocation ideas.

### Key Features

- **Market Signal Analysis**: Real-time regime, volatility, and momentum detection
- **RL-Based Allocation**: PPO-trained model for optimal portfolio weights
- **Multi-Asset Diversification**: 9 assets across Indian stocks, indices, global markets, and commodities
- **AI Explanations**: Natural language reasoning for allocation decisions

### Architecture

```
Market Data → Signal Extraction → RL Model (PPO) → Diversification → Allocation Engine → AI Reasoning
```

### Disclaimer

**Educational platform only.** Not financial advice. For research and demonstration purposes.
    """,
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(portfolio.router)
app.include_router(trading.router)
app.include_router(intelligence.router)
app.include_router(coordinator.router)

