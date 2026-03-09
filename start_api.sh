#!/bin/bash
# Start the API server
cd /home/aklamaash/Desktop/rl-portfolio-optimizer
source venv/bin/activate
PYTHONPATH=. uvicorn api.server:app --host 0.0.0.0 --port 8000 --reload
