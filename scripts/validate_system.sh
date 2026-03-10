#!/bin/bash
# Validate system startup

echo "Validating Portfolio-GPT-RL..."
echo ""

# Check Python environment
echo "1. Checking Python imports..."
cd /home/aklamaash/Desktop/rl-portfolio-optimizer
source venv/bin/activate
PYTHONPATH=. python -c "from api.server import app; print('   API imports successfully')" 2>&1 | grep "API imports"

if [ $? -ne 0 ]; then
    echo "   API import failed"
    exit 1
fi

# Check environment variables
echo ""
echo "2. Checking environment variables..."
if [ -f .env ]; then
    echo "   Backend .env exists"
else
    echo "   Backend .env missing"
    exit 1
fi

if [ -f frontend/.env ]; then
    echo "   Frontend .env exists"
else
    echo "   Frontend .env missing"
    exit 1
fi

# Check data
echo ""
echo "3. Checking market data..."
if [ -f data/storage/RELIANCE.BSE.parquet ]; then
    echo "   Market data exists"
else
    echo "   Market data missing - run: PYTHONPATH=. python tests/test_data_ingestion.py"
    exit 1
fi

# Check model
echo ""
echo "4. Checking trained model..."
if [ -f models/ppo_portfolio.zip ]; then
    echo "   Trained model exists"
else
    echo "   Model missing - run: PYTHONPATH=. python retrain_model.py"
    exit 1
fi

echo ""
echo "All validations passed!"
echo ""
echo "To start the platform:"
echo "  Terminal 1: ./start_api.sh"
echo "  Terminal 2: ./start_frontend.sh"
