# API Documentation

## Starting the Server

```bash
./start_api.sh
```

Or manually:
```bash
source venv/bin/activate
PYTHONPATH=. uvicorn api.server:app --host 0.0.0.0 --port 8000 --reload
```

Server will be available at: `http://localhost:8000`

API docs: `http://localhost:8000/docs`

## Endpoints

### Health
- `GET /` - Root endpoint
- `GET /health` - Health check

### Portfolio
- `GET /portfolio/metrics` - Current portfolio metrics
- `GET /portfolio/history` - Portfolio value history
- `GET /portfolio/holdings` - Current holdings

### Trading
- `GET /trading/trades` - Trade history
- `POST /trading/step` - Execute one trading step
- `POST /trading/reset` - Reset simulation
