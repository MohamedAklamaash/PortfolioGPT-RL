#!/bin/bash

echo "Stopping auto-retrain..."

# Stop systemd service if exists
if systemctl --user is-active --quiet portfolio-retrain.timer 2>/dev/null; then
    systemctl --user stop portfolio-retrain.timer
    systemctl --user stop portfolio-retrain.service
    echo "✓ Stopped systemd timer"
fi

# Remove cron job if exists
if crontab -l 2>/dev/null | grep -q "auto_retrain.py"; then
    crontab -l | grep -v "auto_retrain.py" | crontab -
    echo "✓ Removed cron job"
fi

# Kill any running auto_retrain processes
pkill -f "auto_retrain.py" && echo "✓ Killed running processes"

echo "Auto-retrain stopped"
