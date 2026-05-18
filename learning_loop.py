from pathlib import Path
import pandas as pd
from config import REPORTS_DIR
from engines.learning_loop import LearningLoop

WATCHLIST_FILE = REPORTS_DIR / "daily_watchlist.csv"
BACKTEST_PICKS_FILE = REPORTS_DIR / "backtest_picks.csv"
TRADES_FILE = REPORTS_DIR / "journal_trades_enriched.csv"

def main():
    if not WATCHLIST_FILE.exists():
        raise FileNotFoundError("Run python main.py first.")

    watchlist = pd.read_csv(WATCHLIST_FILE)

    # Prefer backtest picks when available because they include next-day return.
    if BACKTEST_PICKS_FILE.exists():
        model_df = pd.read_csv(BACKTEST_PICKS_FILE)
    else:
        model_df = watchlist

    trades = pd.read_csv(TRADES_FILE) if TRADES_FILE.exists() else None

    loop = LearningLoop(model_df, trades=trades)
    feature_perf = loop.feature_performance()
    weights = loop.weight_suggestions(feature_perf)
    report = loop.write_learning_report(feature_perf, weights)

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    feature_perf.to_csv(REPORTS_DIR / "feature_performance.csv", index=False)
    weights.to_csv(REPORTS_DIR / "weight_suggestions.csv", index=False)
    (REPORTS_DIR / "learning_report.md").write_text(report, encoding="utf-8")

    print("Learning Loop v8 completed.")
    print(weights.to_string(index=False))

if __name__ == "__main__":
    main()
