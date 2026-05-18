from pathlib import Path
import pandas as pd
import numpy as np

TRADE_COLUMNS = [
    "date", "symbol", "side", "entry_price", "exit_price", "quantity",
    "entry_time", "exit_time", "setup", "reason", "result_notes"
]

def load_trades(path: Path) -> pd.DataFrame:
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        pd.DataFrame(columns=TRADE_COLUMNS).to_csv(path, index=False)

    df = pd.read_csv(path)
    for col in TRADE_COLUMNS:
        if col not in df.columns:
            df[col] = None
    return df[TRADE_COLUMNS]

def enrich_trades(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    df["entry_price"] = pd.to_numeric(df["entry_price"], errors="coerce")
    df["exit_price"] = pd.to_numeric(df["exit_price"], errors="coerce")
    df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce").fillna(0)

    df["pnl"] = np.where(
        df["side"].astype(str).str.lower() == "buy",
        (df["exit_price"] - df["entry_price"]) * df["quantity"],
        (df["entry_price"] - df["exit_price"]) * df["quantity"]
    )

    df["return_pct"] = np.where(
        df["entry_price"] > 0,
        ((df["exit_price"] - df["entry_price"]) / df["entry_price"]) * 100,
        0
    )

    df["win"] = df["pnl"] > 0
    return df

def summarize_trades(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame()

    enriched = enrich_trades(df)

    summary = enriched.groupby("date").agg(
        trades=("symbol", "count"),
        total_pnl=("pnl", "sum"),
        avg_return_pct=("return_pct", "mean"),
        win_rate_pct=("win", lambda x: x.mean() * 100),
    ).reset_index()

    return summary
