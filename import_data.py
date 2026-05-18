import pandas as pd

REQUIRED_DAILY = ["date", "symbol", "open", "high", "low", "close", "volume", "sector"]

class DataQuality:
    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()

    def run_daily_checks(self) -> pd.DataFrame:
        checks = []

        checks.append({
            "check": "row_count",
            "status": "ok" if len(self.df) > 0 else "error",
            "value": len(self.df),
            "message": "rows available" if len(self.df) > 0 else "no rows"
        })

        for col in REQUIRED_DAILY:
            checks.append({
                "check": f"required_column_{col}",
                "status": "ok" if col in self.df.columns else "error",
                "value": col in self.df.columns,
                "message": "exists" if col in self.df.columns else "missing"
            })

        if "symbol" in self.df.columns:
            checks.append({
                "check": "unique_symbols",
                "status": "ok",
                "value": int(self.df["symbol"].nunique()),
                "message": "unique symbol count"
            })

        numeric_cols = ["open", "high", "low", "close", "volume"]
        for col in numeric_cols:
            if col in self.df.columns:
                missing = int(self.df[col].isna().sum())
                checks.append({
                    "check": f"missing_{col}",
                    "status": "ok" if missing == 0 else "warning",
                    "value": missing,
                    "message": "missing values"
                })

        if {"high", "low"}.issubset(self.df.columns):
            invalid = int((self.df["high"] < self.df["low"]).sum())
            checks.append({
                "check": "high_below_low",
                "status": "ok" if invalid == 0 else "error",
                "value": invalid,
                "message": "invalid OHLC rows"
            })

        return pd.DataFrame(checks)
