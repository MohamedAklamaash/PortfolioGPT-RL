#!/bin/bash
# Start the API server
cd /home/aklamaash/Desktop/rl-portfolio-optimizer
source venv/bin/activate

# Load environment variables
set -a
source .env
set +a

# Use env vars with defaults
HOST=${API_HOST:-0.0.0.0}
PORT=${API_PORT:-8000}

PYTHONPATH=. uvicorn api.server:app --host $HOST --port $PORT --reload
