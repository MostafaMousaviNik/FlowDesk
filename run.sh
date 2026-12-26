#!/usr/bin/env bash
# Pulse v2 - Linux / macOS Automatic Setup & Runner
set -e

echo "========================================================"
echo "       ⚡ Pulse v2 - Personal Control Center ⚡"
echo "           Linux / macOS Automated Setup & Runner"
echo "========================================================"
echo ""

# Check for Python 3
if command -v python3 &>/dev/null; then
    PYTHON_CMD=python3
elif command -v python &>/dev/null; then
    PYTHON_CMD=python
else
    echo "[ERROR] Python 3 was not found! Please install Python 3.10+."
    exit 1
fi

# Create Virtual Environment if missing
if [ ! -d ".venv" ]; then
    echo "[INFO] Creating Python virtual environment in .venv..."
    $PYTHON_CMD -m venv .venv
fi

VENV_PY="./.venv/bin/python"
VENV_PIP="./.venv/bin/pip"

# Install Requirements
echo "[INFO] Installing / verifying dependencies..."
$VENV_PIP install -r requirements.txt --quiet

# Apply Migrations
echo "[INFO] Running database migrations..."
$VENV_PY manage.py migrate --noinput

# Seed Demo Data
$VENV_PY seed_demo_data.py

echo ""
echo "========================================================"
echo "  ✅ Pulse v2 is ready!"
echo "  🌐 Web App:     http://127.0.0.1:8000"
echo "  🔑 Admin Panel:  http://127.0.0.1:8000/admin/"
echo "  👤 Username:     demo"
echo "  🔒 Password:     demo1234"
echo "========================================================"
echo ""

# Try opening default browser in background
if command -v xdg-open &>/dev/null; then
    xdg-open "http://127.0.0.1:8000" &>/dev/null &
elif command -v open &>/dev/null; then
    open "http://127.0.0.1:8000" &>/dev/null &
fi

# Start Server
$VENV_PY manage.py runserver 0.0.0.0:8000
