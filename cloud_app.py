import streamlit as st
import pandas as pd
import numpy as np
from pathlib import Path
import plotly.express as px
from tempfile import TemporaryDirectory

from engines.feature_engineering import add_core_features
from engines.seasonality_engine import SeasonalityEngine
from engines.stock_dna_engine import StockDNAEngine
from engines.ranking_model import RankingModel
from engines.exclusion_filter import apply_exclusions
from engines.explosion_engine import ExplosionEngine
from engines.execution_engine import ExecutionEngine
from engines.risk_engine import RiskEngine, DEFAULT_RISK_CONFIG
from engines.data_quality import DataQuality
from engines.intraday_engine import IntradayEngine
from engines.live_session_simulator import LiveSessionSimulator
from engines.persistent_db import persist_run, init_persistent_db, table_names, read_df, seed_universe
from engines.tradingview_adapter import normalize_symbol

st.set_page_config(
    page_title="EGX Institutional System Cloud",
    layout="wide",
    page_icon="📈"
)

st.title("EGX Institutional Trading System — Cloud Dashboard")
st.caption("Seasonality v2 + Stock DNA v1 + Explosion Detection + Risk + Intraday")

DAILY_REQUIRED = ["date", "symbol", "open", "high", "low", "close", "volume", "sector"]
INTRADAY_REQUIRED = ["datetime", "symbol", "open", "high", "low", "close", "volume", "timeframe"]

def normalize_daily(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = [c.strip() for c in df.columns]

    aliases = {
        "time": "date", "Time": "date", "Date": "date",
        "ticker": "symbol", "Ticker": "symbol", "Symbol": "symbol",
        "Open": "open", "High": "high", "Low": "low", "Close": "close",
        "Volume": "volume", "Vol": "volume", "Sector": "sector",
    }
    df = df.rename(columns={c: aliases.get(c, c) for c in df.columns})

    missing = [c for c in ["date", "symbol", "open", "high", "low", "close", "volume"] if c not in df.columns]
    if missing:
        raise ValueError(f"Missing daily/TradingView columns: {missing}")

    df["date"] = pd.to_datetime(df["date"])
    df["symbol"] = df["symbol"].apply(lambda x: normalize_symbol(x, prefix="EGX:"))

    for col in ["open", "high", "low", "close", "volume"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    if "sector" not in df.columns:
        df["sector"] = "Unknown"
    df["sector"] = df["sector"].fillna("Unknown").astype(str)
    return df[["date", "symbol", "open", "high", "low", "close", "volume", "sector"]].sort_values(["symbol", "date"]).reset_index(drop=True)

def normalize_intraday(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = [c.strip() for c in df.columns]

    aliases = {
        "time": "datetime", "Time": "datetime", "Date": "datetime",
        "ticker": "symbol", "Ticker": "symbol", "Symbol": "symbol",
        "Open": "open", "High": "high", "Low": "low", "Close": "close",
        "Volume": "volume", "Vol": "volume",
        "interval": "timeframe", "Interval": "timeframe", "Timeframe": "timeframe",
    }
    df = df.rename(columns={c: aliases.get(c, c) for c in df.columns})

    missing = [c for c in ["datetime", "symbol", "open", "high", "low", "close", "volume", "timeframe"] if c not in df.columns]
    if missing:
        raise ValueError(f"Missing intraday/TradingView columns: {missing}")

    df["datetime"] = pd.to_datetime(df["datetime"])
    df["symbol"] = df["symbol"].apply(lambda x: normalize_symbol(x, prefix="EGX:"))

    for col in ["open", "high", "low", "close", "volume"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df["timeframe"] = df["timeframe"].astype(str)
    return df[["datetime", "symbol", "open", "high", "low", "close", "volume", "timeframe"]].sort_values(["symbol", "timeframe", "datetime"]).reset_index(drop=True)

def run_daily_engine(daily_df: pd.DataFrame, risk_config: dict):
    df = normalize_daily(daily_df)
    quality = DataQuality(df).run_daily_checks()

    df = add_core_features(df)
    df = ExplosionEngine(df).add_explosion_features()

    seasonality_df = SeasonalityEngine(df).build_monthly_scores()
    required_seasonality_cols = [
        "symbol", "month", "avg_return_pct", "win_rate_pct",
        "explosion_rate_pct", "seasonality_score"
    ]
    if seasonality_df is None or seasonality_df.empty:
        seasonality_df = pd.DataFrame(columns=required_seasonality_cols)
    else:
        for col in required_seasonality_cols:
            if col not in seasonality_df.columns:
                seasonality_df[col] = 0

    dna_df = StockDNAEngine(df).build_dna()
    if dna_df is None or dna_df.empty:
        dna_df = pd.DataFrame({
            "symbol": df["symbol"].drop_duplicates(),
            "dna_score": 0
        })
    elif "dna_score" not in dna_df.columns:
        dna_df["dna_score"] = 0

    latest_date = df["date"].max()
    latest_df = df[df["date"] == latest_date].copy()
    current_month = latest_date.month

    ranked = RankingModel().rank(
        latest_df=latest_df,
        seasonality_df=seasonality_df,
        dna_df=dna_df,
        current_month=current_month,
    )

    ranked = apply_exclusions(ranked)
    ranked = ExecutionEngine().build_execution_plan(ranked)
    risk = RiskEngine(risk_config).allocate(ranked)

    return {
        "processed": df,
        "quality": quality,
        "seasonality": seasonality_df,
        "dna": dna_df,
        "watchlist": ranked,
        "risk": risk,
        "latest_date": latest_date,
    }

def run_intraday_engine(intraday_df: pd.DataFrame, watchlist: pd.DataFrame | None):
    raw = normalize_intraday(intraday_df)
    intraday = IntradayEngine(raw).add_intraday_features()
    latest = IntradayEngine(raw).latest_signals()
    live = LiveSessionSimulator(intraday, watchlist).generate_session_signals()
    return intraday, latest, live

with st.sidebar:
    st.header("Data Upload")
    daily_file = st.file_uploader("Upload Daily OHLCV CSV", type=["csv"])
    intraday_file = st.file_uploader("Upload Intraday CSV optional", type=["csv"])

    st.header("Risk Settings")
    capital = st.number_input("Capital", min_value=1000.0, value=float(DEFAULT_RISK_CONFIG["capital"]), step=1000.0)
    max_risk = st.number_input("Max risk per trade %", min_value=0.1, max_value=10.0, value=float(DEFAULT_RISK_CONFIG["max_risk_per_trade_pct"]), step=0.1)
    max_position = st.number_input("Max position %", min_value=1.0, max_value=100.0, value=float(DEFAULT_RISK_CONFIG["max_position_pct"]), step=1.0)
    min_volume = st.number_input("Min liquidity volume", min_value=0.0, value=float(DEFAULT_RISK_CONFIG["min_liquidity_volume"]), step=100000.0)

    save_to_db = st.checkbox("Save this run to persistent SQLite DB", value=True)
    run_button = st.button("Run Cloud Engine", type="primary")

risk_config = DEFAULT_RISK_CONFIG.copy()
risk_config.update({
    "capital": capital,
    "max_risk_per_trade_pct": max_risk,
    "max_position_pct": max_position,
    "min_liquidity_volume": min_volume,
})

if daily_file is None:
    st.info("Upload daily OHLCV CSV to start. Required columns: date, symbol, open, high, low, close, volume, sector.")
    st.stop()

if run_button or daily_file is not None:
    try:
        daily_df = pd.read_csv(daily_file)
        result = run_daily_engine(daily_df, risk_config)

        watchlist = result["watchlist"]
        risk = result["risk"]
        quality = result["quality"]
        seasonality = result["seasonality"]
        dna = result["dna"]

        if save_to_db:
            try:
                init_persistent_db()
                seed_universe()
                run_id = persist_run(
                    processed=result["processed"],
                    watchlist=watchlist,
                    risk=risk,
                    dna=dna,
                    seasonality=seasonality,
                )
                st.success(f"Run saved to persistent DB: {run_id}")
            except Exception as db_exc:
                st.warning(f"Dashboard ran successfully, but DB save failed: {db_exc}")

        tabs = st.tabs([
            "Overview", "Daily Ranking", "Execution Plan", "Risk Allocation",
            "Intraday", "Stock DNA", "Seasonality", "Data Quality", "Database", "Downloads"
        ])

        with tabs[0]:
            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Latest Date", str(result["latest_date"].date()))
            col2.metric("Stocks Ranked", len(watchlist))
            col3.metric("Top Score", round(watchlist["final_score"].max(), 2))
            col4.metric("Priority Picks", int((watchlist["decision"] == "Priority Watch / Possible Entry").sum()))

            top = watchlist.sort_values("final_score", ascending=False).head(20)
            st.plotly_chart(
                px.bar(top, x="symbol", y="final_score", hover_data=["sector", "decision", "rvol", "close_quality", "explosion_type"]),
                use_container_width=True
            )

        with tabs[1]:
            st.dataframe(watchlist.sort_values("final_score", ascending=False), use_container_width=True)

        with tabs[2]:
            cols = [
                "symbol", "sector", "close", "explosion_type", "explosion_score",
                "entry_zone_low", "entry_zone_high", "stop_loss",
                "target_1", "target_2", "risk_pct",
                "target_1_pct", "target_2_pct", "execution_rule", "decision"
            ]
            st.dataframe(watchlist[[c for c in cols if c in watchlist.columns]].sort_values("explosion_score", ascending=False), use_container_width=True)

        with tabs[3]:
            approved = risk[risk["risk_decision"].str.contains("Approved|Small Size", na=False)]
            c1, c2, c3 = st.columns(3)
            c1.metric("Allocated Trades", len(approved))
            c2.metric("Total Exposure", round(approved["position_value"].sum(), 2))
            c3.metric("Total Risk", round(approved["trade_risk_value"].sum(), 2))

            st.dataframe(risk.sort_values("position_value", ascending=False), use_container_width=True)
            st.plotly_chart(
                px.bar(risk.head(20), x="symbol", y="position_value", color="risk_decision"),
                use_container_width=True
            )

        with tabs[4]:
            if intraday_file is not None:
                intraday_df = pd.read_csv(intraday_file)
                intraday, latest_intraday, live = run_intraday_engine(intraday_df, watchlist)

                st.subheader("Latest Intraday Signals")
                st.dataframe(latest_intraday.sort_values("ignition_score", ascending=False), use_container_width=True)

                st.subheader("Live Session Simulator")
                st.dataframe(live.sort_values(["sim_priority", "ignition_score"], ascending=[True, False]), use_container_width=True)

                st.plotly_chart(
                    px.scatter(
                        latest_intraday,
                        x="intraday_rvol",
                        y="bar_close_quality",
                        size="ignition_score",
                        color="intraday_signal",
                        hover_name="symbol",
                        hover_data=["timeframe", "close", "vwap", "micro_breakout", "above_vwap"]
                    ),
                    use_container_width=True
                )
            else:
                st.info("Upload intraday CSV to activate 1m/3m/5m ignition engine.")

        with tabs[5]:
            st.dataframe(dna.sort_values("dna_score", ascending=False), use_container_width=True)

        with tabs[6]:
            st.dataframe(seasonality.sort_values("seasonality_score", ascending=False), use_container_width=True)

        with tabs[7]:
            st.dataframe(quality, use_container_width=True)

        with tabs[8]:
            st.subheader("Persistent Database Browser")
            try:
                init_persistent_db()
                tables = table_names()
                selected_table = st.selectbox("Select table", tables)
                if selected_table:
                    db_df = read_df(selected_table)
                    st.dataframe(db_df.tail(500), use_container_width=True)
                    st.download_button(
                        f"Download {selected_table}.csv",
                        db_df.to_csv(index=False).encode("utf-8"),
                        file_name=f"{selected_table}.csv",
                        mime="text/csv"
                    )
            except Exception as db_exc:
                st.warning(f"Database browser unavailable: {db_exc}")

        with tabs[9]:
            st.download_button(
                "Download Daily Watchlist CSV",
                watchlist.to_csv(index=False).encode("utf-8"),
                file_name="daily_watchlist.csv",
                mime="text/csv"
            )
            st.download_button(
                "Download Risk Allocation CSV",
                risk.to_csv(index=False).encode("utf-8"),
                file_name="risk_allocation.csv",
                mime="text/csv"
            )
            st.download_button(
                "Download Stock DNA CSV",
                dna.to_csv(index=False).encode("utf-8"),
                file_name="stock_dna_v1.csv",
                mime="text/csv"
            )
            st.download_button(
                "Download Seasonality CSV",
                seasonality.to_csv(index=False).encode("utf-8"),
                file_name="seasonality_v2.csv",
                mime="text/csv"
            )

    except Exception as exc:
        st.error(f"Engine failed: {exc}")
        st.exception(exc)
