import pandas as pd
from config import (
    CURRENT_MONTH_WEIGHT,
    DNA_WEIGHT,
    RVOL_WEIGHT,
    CLOSE_QUALITY_WEIGHT,
    SECTOR_MOMENTUM_WEIGHT,
)

class RankingModel:
    def rank(
        self,
        latest_df: pd.DataFrame,
        seasonality_df: pd.DataFrame,
        dna_df: pd.DataFrame,
        current_month: int,
    ) -> pd.DataFrame:
        latest = latest_df.copy()

        seasonality = seasonality_df[seasonality_df["month"] == current_month][
            ["symbol", "seasonality_score"]
        ]

        merged = latest.merge(seasonality, on="symbol", how="left")
        merged = merged.merge(dna_df[["symbol", "dna_score"]], on="symbol", how="left")

        merged["seasonality_score"] = merged["seasonality_score"].fillna(0)
        merged["dna_score"] = merged["dna_score"].fillna(0)
        merged["sector_momentum"] = merged.groupby("sector")["daily_return_pct"].transform("mean").fillna(0)

        merged["final_score"] = (
            merged["seasonality_score"] * CURRENT_MONTH_WEIGHT +
            merged["dna_score"] * DNA_WEIGHT +
            merged["rvol"] * 10 * RVOL_WEIGHT +
            merged["close_quality"] * CLOSE_QUALITY_WEIGHT +
            merged["sector_momentum"] * 10 * SECTOR_MOMENTUM_WEIGHT
        )

        merged["decision"] = merged["final_score"].apply(self._decision)

        return merged.sort_values("final_score", ascending=False)

    @staticmethod
    def _decision(score: float) -> str:
        if score >= 70:
            return "Priority Watch / Possible Entry"
        if score >= 55:
            return "Watch"
        if score >= 40:
            return "Secondary"
        return "Avoid"
