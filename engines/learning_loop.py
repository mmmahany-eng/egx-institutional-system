import pandas as pd
import numpy as np

FEATURES = [
    "seasonality_score",
    "dna_score",
    "rvol",
    "close_quality",
    "sector_momentum",
    "explosion_score",
]

class LearningLoop:
    def __init__(self, watchlist: pd.DataFrame, backtest: pd.DataFrame | None = None, trades: pd.DataFrame | None = None):
        self.watchlist = watchlist.copy()
        self.backtest = backtest.copy() if backtest is not None else None
        self.trades = trades.copy() if trades is not None else None

    def feature_performance(self) -> pd.DataFrame:
        df = self.watchlist.copy()

        target_col = None
        if "next_day_return_pct" in df.columns:
            target_col = "next_day_return_pct"
        elif "return_pct" in df.columns:
            target_col = "return_pct"

        rows = []
        for feature in FEATURES:
            if feature not in df.columns:
                continue

            clean = df[[feature]].copy()
            if target_col:
                clean[target_col] = df[target_col]
                clean = clean.dropna()
                if len(clean) >= 3:
                    corr = clean[feature].corr(clean[target_col])
                    top_q = clean[clean[feature] >= clean[feature].quantile(0.75)]
                    avg_top_return = top_q[target_col].mean()
                else:
                    corr = 0
                    avg_top_return = 0
            else:
                corr = 0
                avg_top_return = 0

            rows.append({
                "feature": feature,
                "coverage_count": int(df[feature].notna().sum()),
                "average_value": round(df[feature].mean(), 3),
                "correlation_to_return": round(0 if pd.isna(corr) else corr, 3),
                "top_quartile_avg_return": round(0 if pd.isna(avg_top_return) else avg_top_return, 3),
            })

        return pd.DataFrame(rows)

    def weight_suggestions(self, feature_perf: pd.DataFrame) -> pd.DataFrame:
        if feature_perf.empty:
            return pd.DataFrame()

        df = feature_perf.copy()
        df["raw_strength"] = (
            df["correlation_to_return"].fillna(0).clip(lower=0) +
            (df["top_quartile_avg_return"].fillna(0).clip(lower=0) / 10)
        )

        if df["raw_strength"].sum() == 0:
            # fallback: keep balanced institutional weights
            fallback = {
                "seasonality_score": 0.20,
                "dna_score": 0.20,
                "rvol": 0.20,
                "close_quality": 0.15,
                "sector_momentum": 0.10,
                "explosion_score": 0.15,
            }
            df["suggested_weight"] = df["feature"].map(fallback).fillna(0.05)
        else:
            df["suggested_weight"] = df["raw_strength"] / df["raw_strength"].sum()

        df["suggested_weight"] = df["suggested_weight"].round(3)
        return df[["feature", "suggested_weight", "raw_strength", "correlation_to_return", "top_quartile_avg_return"]]

    def write_learning_report(self, feature_perf: pd.DataFrame, weights: pd.DataFrame) -> str:
        lines = [
            "# EGX Learning Loop Report",
            "",
            "## Purpose",
            "This report checks which factors are helping the ranking model and suggests weight changes.",
            "",
            "## Feature Performance",
            "",
        ]

        if feature_perf.empty:
            lines.append("No feature performance data available.")
        else:
            for row in feature_perf.itertuples(index=False):
                lines.append(
                    f"- {row.feature}: coverage={row.coverage_count}, "
                    f"avg={row.average_value}, corr={row.correlation_to_return}, "
                    f"top_q_return={row.top_quartile_avg_return}"
                )

        lines += ["", "## Suggested Weights", ""]

        if weights.empty:
            lines.append("No weight suggestions available.")
        else:
            for row in weights.itertuples(index=False):
                lines.append(f"- {row.feature}: {row.suggested_weight}")

        lines += [
            "",
            "## Rule",
            "Do not auto-apply weights blindly. Use this as a diagnostic layer until enough real trades exist.",
        ]

        return "\n".join(lines)
