from __future__ import annotations

import uuid
from datetime import datetime
from typing import Optional

import pandas as pd
import streamlit as st

try:
    from supabase import create_client
except Exception:
    create_client = None


def supabase_available() -> bool:
    return (
        create_client is not None
        and "SUPABASE_URL" in st.secrets
        and "SUPABASE_KEY" in st.secrets
        and bool(st.secrets.get("SUPABASE_URL"))
        and bool(st.secrets.get("SUPABASE_KEY"))
    )


def get_supabase():
    if not supabase_available():
        return None
    return create_client(st.secrets["SUPABASE_URL"], st.secrets["SUPABASE_KEY"])


def _clean_records(df: pd.DataFrame) -> list[dict]:
    clean = df.copy()
    for col in clean.columns:
        if pd.api.types.is_datetime64_any_dtype(clean[col]):
            clean[col] = clean[col].dt.strftime("%Y-%m-%d %H:%M:%S")
    clean = clean.where(pd.notna(clean), None)
    return clean.to_dict(orient="records")


def upload_daily_prices(df: pd.DataFrame, file_name: str = "uploaded.csv") -> str:
    sb = get_supabase()
    if sb is None:
        raise RuntimeError("Supabase is not configured.")

    upload_id = datetime.now().strftime("%Y%m%d_%H%M%S_") + uuid.uuid4().hex[:8]
    out = df.copy()
    out["upload_id"] = upload_id

    cols = ["upload_id", "date", "symbol", "sector", "open", "high", "low", "close", "volume"]
    out = out[[c for c in cols if c in out.columns]]
    records = _clean_records(out)

    # Insert in chunks to avoid API limits
    for i in range(0, len(records), 500):
        sb.table("egx_daily_prices").insert(records[i:i+500]).execute()

    meta = {
        "upload_id": upload_id,
        "file_name": file_name,
        "source_type": "daily_upload",
        "rows_count": int(len(df)),
        "symbols_count": int(df["symbol"].nunique()) if "symbol" in df.columns else 0,
        "latest_date": str(pd.to_datetime(df["date"]).max().date()) if "date" in df.columns and not df.empty else None,
    }
    sb.table("egx_uploads").insert(meta).execute()
    return upload_id


def load_latest_daily_prices(limit: int = 20000) -> pd.DataFrame:
    sb = get_supabase()
    if sb is None:
        raise RuntimeError("Supabase is not configured.")

    uploads = sb.table("egx_uploads").select("*").eq("source_type", "daily_upload").order("upload_timestamp", desc=True).limit(1).execute()
    if not uploads.data:
        return pd.DataFrame()

    upload_id = uploads.data[0]["upload_id"]
    res = sb.table("egx_daily_prices").select("*").eq("upload_id", upload_id).limit(limit).execute()
    df = pd.DataFrame(res.data)
    if df.empty:
        return df

    for col in ["id", "created_at", "upload_id"]:
        if col in df.columns:
            df = df.drop(columns=[col])
    df["date"] = pd.to_datetime(df["date"])
    return df


def save_engine_outputs(run_id: str, processed: pd.DataFrame, watchlist: pd.DataFrame, risk: pd.DataFrame, dna: pd.DataFrame, seasonality: pd.DataFrame):
    sb = get_supabase()
    if sb is None:
        raise RuntimeError("Supabase is not configured.")

    latest_date = str(pd.to_datetime(processed["date"]).max().date()) if processed is not None and not processed.empty else None
    run_meta = {
        "run_id": run_id,
        "latest_market_date": latest_date,
        "symbols_count": int(processed["symbol"].nunique()) if processed is not None and not processed.empty else 0,
        "rows_count": int(len(processed)) if processed is not None else 0,
        "source": "cloud_engine",
    }
    sb.table("egx_runs").insert(run_meta).execute()

    def save_table(table: str, df: pd.DataFrame, cols: list[str]):
        if df is None or df.empty:
            return
        out = df.copy()
        out.insert(0, "run_id", run_id)
        out = out[[c for c in cols if c in out.columns]]
        records = _clean_records(out)
        for i in range(0, len(records), 500):
            sb.table(table).insert(records[i:i+500]).execute()

    save_table("egx_watchlist", watchlist, [
        "run_id","date","symbol","sector","close","volume","rvol","close_quality",
        "seasonality_score","dna_score","sector_momentum","explosion_score",
        "explosion_type","final_score","decision","entry_zone_low","entry_zone_high",
        "stop_loss","target_1","target_2","execution_rule"
    ])
    save_table("egx_risk_allocation", risk, [
        "run_id","symbol","close","stop_loss","suggested_qty","position_value",
        "trade_risk_value","capital_allocation_pct","risk_allocation_pct","risk_decision"
    ])
    save_table("egx_stock_dna", dna, [
        "run_id","symbol","sector","avg_daily_range_pct","avg_volume","volatility_pct",
        "trend_type","liquidity_quality","dna_score"
    ])
    save_table("egx_seasonality", seasonality, [
        "run_id","symbol","month","avg_return_pct","win_rate_pct","explosion_rate_pct","seasonality_score"
    ])


def read_cloud_table(table: str, limit: int = 1000) -> pd.DataFrame:
    sb = get_supabase()
    if sb is None:
        raise RuntimeError("Supabase is not configured.")
    res = sb.table(table).select("*").limit(limit).execute()
    return pd.DataFrame(res.data)
