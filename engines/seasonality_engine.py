import pandas as pd

class SeasonalityEngine:
    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()

    def build_monthly_scores(self) -> pd.DataFrame:
        rows = []

        for (symbol, month), group in self.df.groupby(["symbol", "month"]):
            returns = group["daily_return_pct"].dropna()

            if len(returns) < 5:
                continue

            avg_return = returns.mean()
            win_rate = (returns > 0).mean() * 100
            explosion_rate = (returns >= 5).mean() * 100

            score = (
                avg_return * 0.40 +
                win_rate * 0.30 +
                explosion_rate * 0.30
            )

            rows.append({
                "symbol": symbol,
                "month": int(month),
                "avg_return_pct": round(avg_return, 2),
                "win_rate_pct": round(win_rate, 2),
                "explosion_rate_pct": round(explosion_rate, 2),
                "seasonality_score": round(score, 2),
            })

        columns = [
            "symbol", "month", "avg_return_pct", "win_rate_pct",
            "explosion_rate_pct", "seasonality_score"
        ]
        return pd.DataFrame(rows, columns=columns)

    def get_symbol_month_score(self, symbol: str, month: int) -> float:
        scores = self.build_monthly_scores()
        row = scores[(scores["symbol"] == symbol) & (scores["month"] == month)]
        if row.empty:
            return 0.0
        return float(row.iloc[0]["seasonality_score"])
