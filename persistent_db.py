import pandas as pd
import numpy as np

class ExecutionEngine:
    def build_execution_plan(self, ranked: pd.DataFrame) -> pd.DataFrame:
        df = ranked.copy()

        df["entry_zone_low"] = df["close"] * 0.995
        df["entry_zone_high"] = df["close"] * 1.010

        df["stop_loss"] = np.minimum(
            df["low"] * 0.995,
            df["close"] * 0.975
        )

        risk = df["close"] - df["stop_loss"]
        df["target_1"] = df["close"] + risk * 1.5
        df["target_2"] = df["close"] + risk * 2.5

        df["risk_pct"] = ((df["close"] - df["stop_loss"]) / df["close"]) * 100
        df["target_1_pct"] = ((df["target_1"] - df["close"]) / df["close"]) * 100
        df["target_2_pct"] = ((df["target_2"] - df["close"]) / df["close"]) * 100

        df["execution_rule"] = df.apply(self._rule, axis=1)

        numeric_cols = [
            "entry_zone_low", "entry_zone_high", "stop_loss",
            "target_1", "target_2", "risk_pct", "target_1_pct", "target_2_pct"
        ]
        for col in numeric_cols:
            df[col] = df[col].round(3)

        return df

    @staticmethod
    def _rule(row) -> str:
        if row.get("decision") == "Avoid":
            return "No Trade"
        if row.get("explosion_type") == "Breakout Explosion":
            return "Buy pullback inside entry zone; avoid chasing above target 1"
        if row.get("explosion_type") == "Ignition / Accumulation":
            return "Watch first 15-30 minutes; enter only if volume expands"
        if row.get("final_score", 0) >= 55:
            return "Watch only; needs intraday confirmation"
        return "No Trade"
