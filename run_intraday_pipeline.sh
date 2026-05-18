#!/usr/bin/env bash
set -e
source .venv/bin/activate
python run_pipeline.py --mode intraday --skip-import
