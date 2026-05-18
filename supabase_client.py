import pandas as pd
import numpy as np

class IntradayEngine:
    def __init__(self, df: pd.DataFrame):
        self.df = df.copy().sort_values(["symbol", "timeframe", "datetime"])

    def add_intraday_features(self) -> pd.DataFrame:
        df = self.df.copy()

        df["date"] = df["datetime"].dt.date.astype(str)

        df["bar_range_pct"] = np.where(
            df["close"] > 0,
            ((df["high"] - df["low"]) / df["close"]) * 100,
            0
        )

        df["bar_close_quality"] = np.where(
            (df["high"] - df["low"]) > 0,
            ((df["close"] - df["low"]) / (df["high"] - df["low"])) * 100,
            50
        )

        df["typical_price"] = (df["high"] + df["low"] + df["close"]) / 3
        df["tpv"] = df["typical_price"] * df["volume"]

        df["cum_tpv"] = df.groupby(["symbol", "timeframe", "date"])["tpv"].cumsum()
        df["cum_volume"] = df.groupby(["symbol", "timeframe", "date"])["volume"].cumsum()

        df["vwap"] = np.where(df["cum_volume"] > 0, df["cum_tpv"] / df["cum_volume"], df["close"])

        df["avg_volume_20_bars"] = (
            df.groupby(["symbol", "timeframe"])["volume"]
            .transform(lambda x: x.shift(1).rolling(20, min_periods=3).mean())
        )

        df["intraday_rvol"] = np.where(
            df["avg_volume_20_bars"] > 0,
            df["volume"] / df["avg_volume_20_bars"],
            1
        )

        df["prev_high_10"] = (
            df.groupby(["symbol", "timeframe"])["high"]
            .transform(lambda x: x.shift(1).rolling(10, min_periods=3).max())
        )

        df["micro_breakout"] = df["close"] > df["prev_high_10"]

        df["above_vwap"] = df["close"] > df["vwap"]

        df["ignition_score"] = (
            np.clip(df["intraday_rvol"], 0, 5) * 25 +
            np.clip(df["bar_close_quality"] / 100, 0, 1) * 25 +
            df["micro_breakout"].astype(int) * 25 +
            df["above_vwap"].astype(int) * 25
        )

        df["intraday_signal"] = df.apply(self._signal, axis=1)

        return df

    @staticmethod
    def _signal(row) -> str:
        if row.get("ignition_score", 0) >= 85:
            return "Ignition Buy Watch"
        if row.get("ignition_score", 0) >= 70:
            return "Momentum Watch"
        if row.get("above_vwap", False) and row.get("bar_close_quality", 0) >= 65:
            return "Healthy"
        return "No Signal"

    def latest_signals(self) -> pd.DataFrame:
        df = self.add_intraday_features()
        idx = df.groupby(["symbol", "timeframe"])["datetime"].idxmax()
        return df.loc[idx].sort_values("ignition_score", ascending=False).reset_index(drop=True)
