from config import BASE_DIR, REPORTS_DIR
from engines.intraday_loader import load_intraday_prices
from engines.intraday_engine import IntradayEngine

INTRADAY_FILE = BASE_DIR / "data" / "raw" / "intraday_prices.csv"

def main():
    df = load_intraday_prices(INTRADAY_FILE)
    engine = IntradayEngine(df)

    enriched = engine.add_intraday_features()
    latest = engine.latest_signals()

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    enriched.to_csv(REPORTS_DIR / "intraday_enriched.csv", index=False)
    latest.to_csv(REPORTS_DIR / "intraday_latest_signals.csv", index=False)

    print("Intraday Engine v6 completed.")
    cols = [
        "datetime", "symbol", "timeframe", "close", "vwap",
        "intraday_rvol", "bar_close_quality", "micro_breakout",
        "above_vwap", "ignition_score", "intraday_signal"
    ]
    print(latest[[c for c in cols if c in latest.columns]].head(20).to_string(index=False))

if __name__ == "__main__":
    main()
