import pandas as pd
import numpy as np

class LiveSessionSimulator:
    def __init__(self, intraday_df: pd.DataFrame, daily_watchlist: pd.DataFrame | None = None):
        self.intraday_df = intraday_df.copy().sort_values(["symbol", "timeframe", "datetime"])
        self.daily_watchlist = daily_watchlist.copy() if daily_watchlist is not None else None

    def generate_session_signals(self) -> pd.DataFrame:
        df = self.intraday_df.copy()

        # Use only actionable micro frames by default
        df = df[df["timeframe"].isin(["1m", "3m", "5m"])].copy()

        if self.daily_watchlist is not None and not self.daily_watchlist.empty:
            cols = ["symbol", "final_score", "decision", "entry_zone_low", "entry_zone_high", "stop_loss", "target_1", "target_2"]
            available = [c for c in cols if c in self.daily_watchlist.columns]
            df = df.merge(self.daily_watchlist[available], on="symbol", how="left")
        else:
            df["final_score"] = 0
            df["decision"] = "Unknown"

        df["inside_entry_zone"] = np.where(
            ("entry_zone_low" in df.columns) and ("entry_zone_high" in df.columns),
            (df["close"] >= df["entry_zone_low"]) & (df["close"] <= df["entry_zone_high"]),
            False
        )

        df["sim_signal"] = df.apply(self._signal, axis=1)
        df["sim_priority"] = df["sim_signal"].map({
            "Execute Buy Watch": 1,
            "Prepare Buy": 2,
            "Monitor": 3,
            "No Action": 4
        }).fillna(9)

        return df.sort_values(["sim_priority", "ignition_score"], ascending=[True, False])

    @staticmethod
    def _signal(row) -> str:
        if row.get("decision") == "Avoid":
            return "No Action"

        if (
            row.get("ignition_score", 0) >= 85
            and row.get("inside_entry_zone", False)
            and row.get("above_vwap", False)
        ):
            return "Execute Buy Watch"

        if (
            row.get("ignition_score", 0) >= 75
            and row.get("above_vwap", False)
        ):
            return "Prepare Buy"

        if row.get("ignition_score", 0) >= 60:
            return "Monitor"

        return "No Action"
