# Portfolio-GPT-RL

Portfolio optimization for Indian equity markets using reinforcement learning. Enter an investment amount and receive a diversified portfolio allocation across multiple assets with reasoning.

![Portfolio Allocation Demo](demo/allocation.png)

## What It Does

This platform demonstrates how **reinforcement learning** and **AI agents** can analyze market conditions and generate portfolio allocation ideas.

**Input:** Investment amount (e.g., ₹10,000)

**Output:**
- Diversified allocation across 9 assets
- Specific percentages and rupee amounts
- Explanation of the reasoning

## Example Allocation

For ₹10,000 investment:

```
Reliance Industries    3.6%  →  ₹360
TCS                    3.0%  →  ₹300
Infosys                2.4%  →  ₹240
HDFC Bank              1.8%  →  ₹180
ICICI Bank             1.2%  →  ₹120
Nifty 50 Index         9.0%  →  ₹900
S&P 500 Index          6.0%  →  ₹600
Gold                   3.0%  →  ₹300
Cash                  70.0%  →  ₹7,000
```

## Architecture

```
Market Data APIs (28 assets)
      ↓
Signal Extraction (regime, volatility, momentum)
      ↓
Asset Scoring Engine → Score all N assets
      ↓
Top-K Selection → Select best K assets (default: 9)
      ↓
RL Model (PPO) → equity vs cash decision
      ↓
Weight Allocation → Distribute based on scores
      ↓
Reasoning Engine → natural language explanation
      ↓
REST API (FastAPI)
      ↓
Web Dashboard (React + Tailwind + shadcn/ui)
```

### Dynamic Asset Selection

The platform evaluates **28 assets** across:
- 15 Indian stocks (IT, Banking, FMCG, Pharma, Auto, etc.)
- 6 Indices (Nifty 50, Sensex, S&P 500, NASDAQ, etc.)
- 4 Commodities (Gold, Silver, Oil, Copper)
- Cash

**Scoring System:**
- Asset type (equity, index, commodity, cash)
- Sector preferences (IT, Banking, Diversified, etc.)
- Market regime adjustment (bullish favors equities, bearish favors cash)
- Volatility penalty

**Top-K Selection:**
- Default: Top 9 assets
- Customizable via API parameter
- Always includes cash for liquidity

## Quick Start

### 1. Install Dependencies

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

cd frontend
npm install
cd ..
```

### 2. Configure Environment

```bash
cp .env.example .env

cd frontend
cp .env.example .env
cd ..
```

### 3. Download Asset Data

**Option A: Real Market Data** (requires API key, ~6 minutes):
```bash
python scripts/download_multi_asset_data.py
```

**Option B: Synthetic Data** (instant, for testing):
```bash
python scripts/generate_synthetic_data.py
cp data/synthetic/*.parquet data/storage/
```

### 4. Train RL Model

```bash
python training/train_multi_asset.py
```

### 5. Verify Setup

```bash
scripts/validate_system.sh
```

### 6. Run the Platform

```bash
./start_api.sh

./start_frontend.sh
```

**Access:**
- Dashboard: http://localhost:5173
- API Docs: http://localhost:8000/docs

### 7. (Optional) Setup Auto-Retraining

Enable automatic data refresh and model retraining:

**Option A: Using Cron (Simpler)**
```bash
scripts/setup_cron.sh
```

**Option B: Using Systemd (More robust)**
```bash
scripts/setup_auto_retrain.sh
```

**Stop auto-retraining:**
```bash
scripts/stop_auto_retrain.sh
```

View logs:
```bash
tail -f logs/auto_retrain.log
```

## Documentation

See [SETUP.md](SETUP.md) for detailed setup instructions and troubleshooting.

## Technology Stack

**Backend:**
- FastAPI - REST API
- Stable-Baselines3 - RL training (PPO)
- LangChain + OpenAI - AI explanations
- Pandas + NumPy - Data processing

**Frontend:**
- React + TypeScript
- Tailwind CSS + shadcn/ui
- Framer Motion - Animations
- Vite - Build tool

**Data:**
- Alpha Vantage - Market data API

## API Documentation

Visit `/docs` or `/redoc` when the API is running for interactive Swagger/OpenAPI documentation.

## Key Features

- **Market Signal Analysis** - Detects regime, volatility, momentum
- **RL-Based Allocation** - PPO model trained on historical data
- **Multi-Asset Diversification** - k assets across stocks, indices, commodities
- **Transparent Reasoning** - Natural language explanations
- **Real Market Data** - Historical price data from Alpha Vantage
