#!/usr/bin/env bash
# Start the MarketPulse dashboard.
# Usage: bash scripts/run.sh

# Stop at the first error.
set -e

# Go to the project folder, so the script works from anywhere.
cd "$(dirname "$0")/.."

# Use the virtual environment if it exists (Linux/macOS, then Windows Git Bash).
if [ -f .venv/bin/activate ]; then
    source .venv/bin/activate
elif [ -f .venv/Scripts/activate ]; then
    source .venv/Scripts/activate
fi

echo "MarketPulse starts on http://127.0.0.1:8050 (Ctrl+C to stop)"
python -m src.app.main
