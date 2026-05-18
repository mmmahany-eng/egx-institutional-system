from config import DAILY_PRICES_FILE, REPORTS_DIR
from engines.data_loader import load_daily_prices
from engines.feature_engineering import add_core_features
from engines.seasonality_engine import SeasonalityEngine
from engines.stock_dna_engine import StockDNAEngine
from engines.ranking_model import RankingModel
from engines.database import save_dataframe
from engines.reporting import write_daily_report
from engines.exclusion_filter import apply_exclusions
from engines.explosion_engine import ExplosionEngine
from engines.execution_engine import ExecutionEngine

def main():
    df = load_daily_prices(DAILY_PRICES_FILE)
    df = add_core_features(df)
    df = ExplosionEngine(df).add_explosion_features()

    seasonality_df = SeasonalityEngine(df).build_monthly_scores()
    dna_df = StockDNAEngine(df).build_dna()

    latest_date = df["date"].max()
    latest_df = df[df["date"] == latest_date].copy()
    current_month = latest_date.month

    ranked = RankingModel().rank(
        latest_df=latest_df,
        seasonality_df=seasonality_df,
        dna_df=dna_df,
        current_month=current_month,
    )

    ranked = apply_exclusions(ranked)
    ranked = ExecutionEngine().build_execution_plan(ranked)

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    df.to_csv(REPORTS_DIR / "processed_daily_prices.csv", index=False)
    seasonality_df.to_csv(REPORTS_DIR / "seasonality_v2.csv", index=False)
    dna_df.to_csv(REPORTS_DIR / "stock_dna_v1.csv", index=False)
    ranked.to_csv(REPORTS_DIR / "daily_watchlist.csv", index=False)
    write_daily_report(ranked, REPORTS_DIR / "daily_watchlist_report.md")

    save_dataframe(df, "daily_prices")
    save_dataframe(seasonality_df, "seasonality")
    save_dataframe(dna_df, "stock_dna")
    save_dataframe(ranked, "daily_watchlist")

    print("EGX Institutional System v5 completed.")
    print(f"Latest date: {latest_date.date()}")
    cols = [
        "symbol", "sector", "close", "rvol", "close_quality",
        "explosion_type", "explosion_score", "final_score",
        "entry_zone_low", "entry_zone_high", "stop_loss",
        "target_1", "target_2", "decision"
    ]
    print(ranked[[c for c in cols if c in ranked.columns]].head(10).to_string(index=False))

if __name__ == "__main__":
    main()
