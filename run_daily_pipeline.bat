#!/usr/bin/env bash
set -e
echo "Installing EGX Institutional Trading System v12..."
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
echo "Installation completed."
echo "Run: bash run_full_pipeline.sh"
