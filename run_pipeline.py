from config import DAILY_PRICES_FILE, REPORTS_DIR, BASE_DIR
from engines.data_loader import load_daily_prices
from engines.feature_engineering import add_core_features
from engines.seasonality_engine import SeasonalityEngine
from engines.stock_dna_engine import StockDNAEngine
from engines.ranking_model import RankingModel
from engines.exclusion_filter import apply_exclusions
from engines.manual_exclusions import load_manual_exclusions
from engines.explosion_engine import ExplosionEngine
from engines.execution_engine import ExecutionEngine

def main():
    df = load_daily_prices(DAILY_PRICES_FILE)
    df = add_core_features(df)
    df = ExplosionEngine(df).add_explosion_features()

    latest_date = df["date"].max()
    latest_df = df[df["date"] == latest_date].copy()
    current_month = latest_date.month

    seasonality_df = SeasonalityEngine(df).build_monthly_scores()
    dna_df = StockDNAEngine(df).build_dna()

    ranked = RankingModel().rank(latest_df, seasonality_df, dna_df, current_month)
    ranked = apply_exclusions(ranked)

    manual_excluded = load_manual_exclusions(BASE_DIR / "config" / "exclusions.csv")
    if manual_excluded:
        mask = ranked["symbol"].astype(str).str.upper().isin(manual_excluded)
        ranked.loc[mask, "decision"] = "Avoid"
        ranked.loc[mask, "excluded_reason"] = ranked.loc[mask, "excluded_reason"].fillna("") + "Manual exclusion; "

    ranked = ExecutionEngine().build_execution_plan(ranked)

    presession = ranked[
        ranked["decision"].isin(["Priority Watch / Possible Entry", "Watch"])
    ].copy()

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    presession.to_csv(REPORTS_DIR / "presession_watchlist.csv", index=False)

    print("Pre-session watchlist generated.")
    cols = [
        "symbol", "sector", "close", "rvol", "close_quality",
        "explosion_type", "final_score", "entry_zone_low",
        "entry_zone_high", "stop_loss", "target_1", "target_2", "decision"
    ]
    print(presession[[c for c in cols if c in presession.columns]].head(15).to_string(index=False))

if __name__ == "__main__":
    main()
