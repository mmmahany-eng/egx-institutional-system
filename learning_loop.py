import pandas as pd

class StockDNAEngine:
    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()

    def build_dna(self) -> pd.DataFrame:
        rows = []

        for symbol, group in self.df.groupby("symbol"):
            group = group.sort_values("date")
            last = group.iloc[-1]

            avg_range = group["daily_range_pct"].tail(60).mean()
            avg_volume = group["volume"].tail(60).mean()
            volatility = group["daily_return_pct"].tail(60).std()

            ma20 = group["close"].tail(20).mean()
            ma60 = group["close"].tail(60).mean()

            if ma20 > ma60:
                trend = "uptrend"
            elif ma20 < ma60:
                trend = "downtrend"
            else:
                trend = "sideways"

            if avg_volume >= 5_000_000:
                liquidity = "high"
            elif avg_volume >= 1_000_000:
                liquidity = "medium"
            else:
                liquidity = "low"

            dna_score = 0
            dna_score += min(avg_range or 0, 10) * 4
            dna_score += min((avg_volume or 0) / 1_000_000, 20) * 2
            dna_score += 20 if trend == "uptrend" else 5 if trend == "sideways" else 0

            rows.append({
                "symbol": symbol,
                "sector": last.get("sector", None),
                "avg_daily_range_pct": round(avg_range, 2),
                "avg_volume": round(avg_volume, 0),
                "volatility_pct": round(volatility, 2),
                "trend_type": trend,
                "liquidity_quality": liquidity,
                "dna_score": round(dna_score, 2),
            })

        return pd.DataFrame(rows)
