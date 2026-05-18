from config import BASE_DIR, REPORTS_DIR
from engines.journal import load_trades, enrich_trades, summarize_trades

TRADES_FILE = BASE_DIR / "data" / "journal" / "trades.csv"

def main():
    trades = load_trades(TRADES_FILE)
    enriched = enrich_trades(trades)
    summary = summarize_trades(trades)

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    enriched.to_csv(REPORTS_DIR / "journal_trades_enriched.csv", index=False)
    summary.to_csv(REPORTS_DIR / "journal_review.csv", index=False)

    print("Journal Review v7 completed.")
    if not summary.empty:
        print(summary.to_string(index=False))
    else:
        print("No trades found.")

if __name__ == "__main__":
    main()
