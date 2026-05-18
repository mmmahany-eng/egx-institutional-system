import argparse
import sys
from pathlib import Path
import json

from config import BASE_DIR, DAILY_PRICES_FILE, REPORTS_DIR
from engines.healthcheck import check_csv_columns, check_file_exists, summarize_checks
from engines.pipeline import PipelineRunner
from engines.system_info import system_info

LOGS_DIR = BASE_DIR / "logs"

DAILY_REQUIRED_COLUMNS = ["date", "symbol", "open", "high", "low", "close", "volume", "sector"]
INTRADAY_REQUIRED_COLUMNS = ["datetime", "symbol", "open", "high", "low", "close", "volume", "timeframe"]

def run_healthcheck(mode: str):
    checks = []
    checks.append(check_file_exists(DAILY_PRICES_FILE, required=True))
    checks.append(check_csv_columns(DAILY_PRICES_FILE, DAILY_REQUIRED_COLUMNS, required=True))

    if mode in ["intraday", "full"]:
        intraday_file = BASE_DIR / "data" / "raw" / "intraday_prices.csv"
        checks.append(check_file_exists(intraday_file, required=False))
        checks.append(check_csv_columns(intraday_file, INTRADAY_REQUIRED_COLUMNS, required=False))

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    import pandas as pd
    pd.DataFrame(checks).to_csv(REPORTS_DIR / "healthcheck.csv", index=False)

    ok = summarize_checks(checks)
    print("Healthcheck:")
    for c in checks:
        print(f"- {c['status'].upper()} {c['check']}: {c['message']}")
    if not ok:
        raise SystemExit("Healthcheck failed. Fix required input files first.")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["daily", "intraday", "full"], default="full")
    parser.add_argument("--skip-import", action="store_true")
    args = parser.parse_args()

    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    (LOGS_DIR / "system_info.json").write_text(
        json.dumps(system_info(BASE_DIR), indent=2),
        encoding="utf-8"
    )

    runner = PipelineRunner(BASE_DIR, LOGS_DIR)

    if not args.skip_import:
        runner.run_step("Collect/import data", [sys.executable, "collect_data.py"], required=False)

    run_healthcheck(args.mode)

    runner.run_step("Initialize database", [sys.executable, "init_db.py"], required=True)

    if args.mode in ["daily", "full"]:
        runner.run_step("Build daily ranking", [sys.executable, "main.py"], required=True)
        runner.run_step("Build pre-session watchlist", [sys.executable, "presession.py"], required=True)
        runner.run_step("Run backtest", [sys.executable, "backtest.py"], required=False)
        runner.run_step("Review journal", [sys.executable, "journal_review.py"], required=False)
        runner.run_step("Run learning loop", [sys.executable, "learning_loop.py"], required=False)
        runner.run_step("Run risk allocation", [sys.executable, "risk_allocation.py"], required=True)

    if args.mode in ["intraday", "full"]:
        runner.run_step("Build intraday signals", [sys.executable, "intraday.py"], required=False)
        runner.run_step("Run live simulator", [sys.executable, "live_simulator.py"], required=False)

    manifest = runner.write_manifest()
    print(f"Pipeline completed. Manifest: {manifest}")

if __name__ == "__main__":
    main()
