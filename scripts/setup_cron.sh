#!/bin/bash
# Setup cron job for auto-retraining (runs every 2 minutes)

PROJECT_DIR="/home/aklamaash/Desktop/rl-portfolio-optimizer"
CRON_CMD="*/2 * * * * cd $PROJECT_DIR && $PROJECT_DIR/venv/bin/python $PROJECT_DIR/auto_retrain.py >> $PROJECT_DIR/logs/auto_retrain.log 2>&1"

# Create logs directory
mkdir -p "$PROJECT_DIR/logs"

# Add cron job if not already present
(crontab -l 2>/dev/null | grep -v "auto_retrain.py"; echo "$CRON_CMD") | crontab -

echo "Cron job installed: runs every 2 minutes"
echo "View cron jobs: crontab -l"
echo "View logs: tail -f $PROJECT_DIR/logs/auto_retrain.log"
echo ""
echo "To remove: crontab -e (then delete the auto_retrain.py line)"
