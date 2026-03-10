#!/bin/bash
# Setup systemd timer for auto-retraining

PROJECT_DIR="/home/aklamaash/Desktop/rl-portfolio-optimizer"
SERVICE_FILE="$PROJECT_DIR/systemd/portfolio-retrain.service"
TIMER_FILE="$PROJECT_DIR/systemd/portfolio-retrain.timer"

# Create logs directory
mkdir -p "$PROJECT_DIR/logs"

# Copy service and timer files to systemd
sudo cp "$SERVICE_FILE" /etc/systemd/system/
sudo cp "$TIMER_FILE" /etc/systemd/system/

# Reload systemd
sudo systemctl daemon-reload

# Enable and start timer
sudo systemctl enable portfolio-retrain.timer
sudo systemctl start portfolio-retrain.timer

echo "Auto-retraining timer installed and started"
echo "Check status: sudo systemctl status portfolio-retrain.timer"
echo "View logs: tail -f $PROJECT_DIR/logs/auto_retrain.log"
