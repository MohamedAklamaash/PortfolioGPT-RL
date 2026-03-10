#!/bin/bash

set -e

echo "=========================================="
echo "Portfolio Optimizer - Complete Setup"
echo "=========================================="
echo ""

if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

echo "Activating virtual environment..."
source venv/bin/activate

echo "Installing dependencies..."
pip install -q --upgrade pip
pip install -q -r requirements.txt

if [ ! -f ".env" ]; then
    echo ""
    echo " .env file not found"
    if [ -f ".env.example" ]; then
        echo "Creating .env from .env.example..."
        cp .env.example .env
        echo "✓ Please edit .env and add your ALPHA_VANTAGE_API_KEY"
        echo ""
        read -p "Press Enter after adding your API key to .env..."
    else
        echo "Please create .env file with ALPHA_VANTAGE_API_KEY"
        exit 1
    fi
fi

echo "Creating directories..."
mkdir -p data/storage
mkdir -p models
mkdir -p logs

echo ""
echo "Downloading asset data (this takes ~6 minutes)..."
read -p "Download all 28 assets now? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    python download_multi_asset_data.py
else
    echo "Skipping data download. Run manually: python download_multi_asset_data.py"
fi

echo ""
echo "Training multi-asset RL model..."
read -p "Train model now? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    python train_multi_asset.py
else
    echo "Skipping training. Run manually: python train_multi_asset.py"
fi

echo ""
echo "Verifying setup..."
python verify_setup.py

echo ""
echo "=========================================="
echo "Setup Complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "  1. ./start_api.sh"
echo "  2. ./start_frontend.sh"
echo "  3. Visit http://localhost:5173"
echo ""
echo "Optional: Enable auto-retraining"
echo "  ./setup_cron.sh"
echo ""
