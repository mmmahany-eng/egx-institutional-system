@echo off
echo Installing EGX Institutional Trading System v12...
python -m venv .venv
call .venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
echo Installation completed.
echo Run: run_full_pipeline.bat
pause
