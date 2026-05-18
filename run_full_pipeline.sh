from config import BASE_DIR, REPORTS_DIR
from pathlib import Path
import pandas as pd
from engines.intraday_loader import load_intraday_prices
from engines.intraday_engine import IntradayEngine
from engines.live_session_simulator import LiveSessionSimulator

INTRADAY_FILE = BASE_DIR / "data" / "raw" / "intraday_prices.csv"
WATCHLIST_FILE = REPORTS_DIR / "daily_watchlist.csv"

def main():
    raw = load_intraday_prices(INTRADAY_FILE)
    intraday = IntradayEngine(raw).add_intraday_features()

    watchlist = pd.read_csv(WATCHLIST_FILE) if WATCHLIST_FILE.exists() else None

    signals = LiveSessionSimulator(intraday, watchlist).generate_session_signals()

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    signals.to_csv(REPORTS_DIR / "live_session_signals.csv", index=False)

    cols = [
        "datetime", "symbol", "timeframe", "close", "vwap",
        "intraday_rvol", "bar_close_quality", "ignition_score",
        "decision", "inside_entry_zone", "sim_signal",
        "entry_zone_low", "entry_zone_high", "stop_loss", "target_1", "target_2"
    ]
    print("Live Session Simulator v7 completed.")
    print(signals[[c for c in cols if c in signals.columns]].head(30).to_string(index=False))

if __name__ == "__main__":
    main()
