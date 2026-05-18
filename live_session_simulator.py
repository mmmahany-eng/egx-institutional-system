import pandas as pd
import numpy as np

def add_core_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    df["daily_range_pct"] = ((df["high"] - df["low"]) / df["close"]) * 100

    price_range = df["high"] - df["low"]
    df["close_quality"] = np.where(
        price_range > 0,
        ((df["close"] - df["low"]) / price_range) * 100,
        50
    )

    df["avg_20_volume"] = (
        df.groupby("symbol")["volume"]
        .transform(lambda x: x.rolling(20, min_periods=5).mean())
    )

    df["rvol"] = np.where(
        df["avg_20_volume"] > 0,
        df["volume"] / df["avg_20_volume"],
        1
    )

    df["daily_return_pct"] = (
        df.groupby("symbol")["close"].pct_change() * 100
    )

    df["month"] = df["date"].dt.month

    return df
