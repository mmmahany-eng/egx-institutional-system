import pandas as pd

def apply_exclusions(
    ranked: pd.DataFrame,
    min_avg_volume: float = 1_000_000,
    exclude_low_liquidity: bool = True,
) -> pd.DataFrame:
    df = ranked.copy()

    df["excluded_reason"] = ""

    if exclude_low_liquidity and "volume" in df.columns:
        low_liq = df["volume"] < min_avg_volume
        df.loc[low_liq, "excluded_reason"] += "Low liquidity; "
        df.loc[low_liq, "decision"] = "Avoid"

    if "dividend_flag" in df.columns:
        mask = df["dividend_flag"].fillna(False).astype(bool)
        df.loc[mask, "excluded_reason"] += "Dividend event; "
        df.loc[mask, "decision"] = "Avoid"

    if "rights_issue_flag" in df.columns:
        mask = df["rights_issue_flag"].fillna(False).astype(bool)
        df.loc[mask, "excluded_reason"] += "Rights issue; "
        df.loc[mask, "decision"] = "Avoid"

    return df
