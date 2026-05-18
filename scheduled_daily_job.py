import argparse
import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

def run(cmd):
    proc = subprocess.run([sys.executable] + cmd, cwd=BASE_DIR)
    raise SystemExit(proc.returncode)

def main():
    parser = argparse.ArgumentParser(description="EGX Institutional System CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("full")
    sub.add_parser("daily")
    sub.add_parser("intraday")
    sub.add_parser("dashboard")
    sub.add_parser("collect")
    sub.add_parser("risk")
    sub.add_parser("learn")

    args = parser.parse_args()

    if args.command == "full":
        run(["run_pipeline.py", "--mode", "full"])
    elif args.command == "daily":
        run(["run_pipeline.py", "--mode", "daily"])
    elif args.command == "intraday":
        run(["run_pipeline.py", "--mode", "intraday", "--skip-import"])
    elif args.command == "collect":
        run(["collect_data.py"])
    elif args.command == "risk":
        run(["risk_allocation.py"])
    elif args.command == "learn":
        run(["learning_loop.py"])
    elif args.command == "dashboard":
        subprocess.run(["streamlit", "run", "dashboard/app.py"], cwd=BASE_DIR)

if __name__ == "__main__":
    main()
