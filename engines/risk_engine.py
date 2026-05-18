from pathlib import Path
import json
import pandas as pd
import numpy as np

DEFAULT_RISK_CONFIG = {
    "capital": 20000,
    "max_risk_per_trade_pct": 1.5,
    "max_position_pct": 30,
    "max_total_exposure_pct": 85,
    "min_liquidity_volume": 1000000,
    "max_daily_volume_participation_pct": 2.0,
    "priority_score_threshold": 70,
    "watch_score_threshold": 55,
}

def load_risk_config(path: Path) -> dict:
    if not path.exists():
        return DEFAULT_RISK_CONFIG.copy()
    config = json.loads(path.read_text(encoding="utf-8"))
    merged = DEFAULT_RISK_CONFIG.copy()
    merged.update(config)
    return merged

class RiskEngine:
    def __init__(self, config: dict):
        self.config = config

    def allocate(self, ranked: pd.DataFrame) -> pd.DataFrame:
        df = ranked.copy()

        capital = float(self.config["capital"])
        max_risk_value = capital * float(self.config["max_risk_per_trade_pct"]) / 100
        max_position_value = capital * float(self.config["max_position_pct"]) / 100
        max_volume_participation = float(self.config["max_daily_volume_participation_pct"]) / 100

        df["risk_per_share"] = df["close"] - df["stop_loss"]
        df["risk_per_share"] = df["risk_per_share"].where(df["risk_per_share"] > 0, np.nan)

        df["risk_based_qty"] = np.floor(max_risk_value / df["risk_per_share"])
        df["max_position_qty"] = np.floor(max_position_value / df["close"])

        # Liquidity cap based on latest daily volume. Conservative for EGX.
        df["liquidity_cap_qty"] = np.floor(df["volume"] * max_volume_participation)

        df["suggested_qty"] = df[["risk_based_qty", "max_position_qty", "liquidity_cap_qty"]].min(axis=1)
        df["suggested_qty"] = df["suggested_qty"].fillna(0).clip(lower=0)

        df["position_value"] = df["suggested_qty"] * df["close"]
        df["trade_risk_value"] = df["suggested_qty"] * df["risk_per_share"]
        df["capital_allocation_pct"] = (df["position_value"] / capital) * 100
        df["risk_allocation_pct"] = (df["trade_risk_value"] / capital) * 100

        df["risk_decision"] = df.apply(self._risk_decision, axis=1)

        numeric_cols = [
            "risk_per_share", "risk_based_qty", "max_position_qty",
            "liquidity_cap_qty", "suggested_qty", "position_value",
            "trade_risk_value", "capital_allocation_pct", "risk_allocation_pct"
        ]
        for col in numeric_cols:
            if col in df.columns:
                df[col] = df[col].round(3)

        return df

    def _risk_decision(self, row) -> str:
        if row.get("decision") == "Avoid":
            return "Blocked"
        if row.get("suggested_qty", 0) <= 0:
            return "Blocked - invalid risk"
        if row.get("volume", 0) < self.config["min_liquidity_volume"]:
            return "Blocked - weak liquidity"
        if row.get("final_score", 0) >= self.config["priority_score_threshold"]:
            return "Approved Priority Size"
        if row.get("final_score", 0) >= self.config["watch_score_threshold"]:
            return "Small Size / Confirmation Needed"
        return "No Allocation"
