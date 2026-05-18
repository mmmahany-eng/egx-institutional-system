from config import DAILY_PRICES_FILE, REPORTS_DIR
from engines.data_loader import load_daily_prices
from engines.feature_engineering import add_core_features
from engines.seasonality_engine import SeasonalityEngine
from engines.stock_dna_engine import StockDNAEngine
from engines.ranking_model import RankingModel

def run_backtest(top_n=5):
    df = load_daily_prices(DAILY_PRICES_FILE)
    df = add_core_features(df)
    df["next_day_return_pct"] = df.groupby("symbol")["close"].shift(-1) / df["close"] * 100 - 100

    all_results = []

    for current_date in sorted(df["date"].unique()):
        historical = df[df["date"] <= current_date].copy()
        latest = historical[historical["date"] == current_date].copy()

        if latest.empty:
            continue

        seasonality = SeasonalityEngine(historical).build_monthly_scores()
        dna = StockDNAEngine(historical).build_dna()
        current_month = latest["date"].iloc[0].month

        ranked = RankingModel().rank(latest, seasonality, dna, current_month)
        ranked = ranked.head(top_n)
        all_results.append(ranked)

    if not all_results:
        print("No backtest results.")
        return

    results = __import__("pandas").concat(all_results, ignore_index=True)
    summary = results.groupby("date").agg(
        avg_next_day_return_pct=("next_day_return_pct", "mean"),
        best_return_pct=("next_day_return_pct", "max"),
        worst_return_pct=("next_day_return_pct", "min"),
        picks=("symbol", "count")
    ).reset_index()

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    results.to_csv(REPORTS_DIR / "backtest_picks.csv", index=False)
    summary.to_csv(REPORTS_DIR / "backtest_summary.csv", index=False)

    print("Backtest completed.")
    print(summary.to_string(index=False))

if __name__ == "__main__":
    run_backtest()
