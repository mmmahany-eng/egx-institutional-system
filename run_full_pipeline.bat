@echo off
call .venv\Scripts\activate
python run_pipeline.py --mode full
pause
