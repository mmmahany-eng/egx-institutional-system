import pandas as pd
import numpy as np

class ExplosionEngine:
    def __init__(self, df: pd.DataFrame):
        self.df = df.copy().sort_values(["symbol", "date"])

    def add_explosion_features(self) -> pd.DataFrame:
        df = self.df.copy()

        df["prev_close"] = df.groupby("symbol")["close"].shift(1)
        df["prev_high_20"] = (
            df.groupby("symbol")["high"]
            .transform(lambda x: x.shift(1).rolling(20, min_periods=5).max())
        )
        df["avg_range_20"] = (
            df.groupby("symbol")["daily_range_pct"]
            .transform(lambda x: x.shift(1).rolling(20, min_periods=5).mean())
        )

        df["breakout_pressure"] = np.where(
            df["prev_high_20"] > 0,
            ((df["close"] - df["prev_high_20"]) / df["prev_high_20"]) * 100,
            0
        )

        df["range_expansion"] = np.where(
            df["avg_range_20"] > 0,
            df["daily_range_pct"] / df["avg_range_20"],
            1
        )

        df["gap_pct"] = np.where(
            df["prev_close"] > 0,
            ((df["open"] - df["prev_close"]) / df["prev_close"]) * 100,
            0
        )

        df["explosion_score"] = (
            np.clip(df["rvol"], 0, 5) * 18 +
            np.clip(df["close_quality"] / 100, 0, 1) * 25 +
            np.clip(df["range_expansion"], 0, 3) * 15 +
            np.clip(df["breakout_pressure"], -5, 10) * 2
        )

        df["explosion_type"] = df.apply(self._classify_explosion, axis=1)
        return df

    @staticmethod
    def _classify_explosion(row) -> str:
        if row.get("rvol", 0) >= 2 and row.get("close_quality", 0) >= 75 and row.get("breakout_pressure", 0) > 0:
            return "Breakout Explosion"
        if row.get("rvol", 0) >= 1.5 and row.get("close_quality", 0) >= 65:
            return "Ignition / Accumulation"
        if row.get("range_expansion", 1) >= 1.7 and row.get("close_quality", 0) < 50:
            return "Volatile / Risky"
        return "Normal"
