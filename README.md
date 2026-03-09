# RL Portfolio Optimizer

Agentic Reinforcement Learning Portfolio Optimizer for Indian Equity Markets

## Architecture

- **Data Ingestion**: Alpha Vantage API integration
- **Feature Engineering**: Technical indicators (RSI, MACD, volatility, etc.)
- **RL Environment**: Gym-compatible portfolio simulation
- **RL Training**: PPO algorithm via Stable-Baselines3
- **AI Agents**: LangChain-based risk management
- **Decision Engine**: Orchestrates RL + AI agents
- **Paper Trading**: Simulated portfolio execution
- **API**: FastAPI backend
- **Dashboard**: React TypeScript frontend

## Quick Start

### 1. Install Dependencies

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure Environment

Edit `.env` with your API keys:
```
ALPHA_VANTAGE_API_KEY=your_key
INTERNAL_OPENAI_KEY=your_key
```

### 3. Run Tests

```bash
PYTHONPATH=. python tests/test_data_ingestion.py
PYTHONPATH=. python tests/test_features.py
PYTHONPATH=. python tests/test_environment.py
PYTHONPATH=. python tests/test_training.py
PYTHONPATH=. python tests/test_risk_agent.py
PYTHONPATH=. python tests/test_orchestrator.py
PYTHONPATH=. python tests/test_paper_trading.py
```

### 4. Start Backend

```bash
./start_api.sh
```

API will be available at `http://localhost:8000`
API docs at `http://localhost:8000/docs`

### 5. Start Frontend

```bash
./start_frontend.sh
```

Dashboard will be available at `http://localhost:5173`

## Project Structure

```
├── data/              # Data ingestion
├── features/          # Feature engineering
├── environment/       # RL environment
├── training/          # RL training & backtesting
├── agents/            # AI agents
├── orchestrator/      # Decision engine
├── trading/           # Paper trading
├── api/               # FastAPI backend
│   ├── core/         # State management
│   └── routes/       # API routes
├── frontend/          # React TypeScript dashboard
├── utils/             # Shared utilities
├── tests/             # Test scripts
└── models/            # Trained models
```

## Development Workflow

Each milestone was developed incrementally with:
1. Implementation
2. Validation
3. Git commit

See commit history for detailed progression.
