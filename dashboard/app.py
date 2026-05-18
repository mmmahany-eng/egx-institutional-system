import streamlit as st
import pandas as pd
from pathlib import Path
import plotly.express as px
import json

BASE_DIR = Path(__file__).resolve().parents[1]
REPORTS_DIR = BASE_DIR / "reports"
LOGS_DIR = BASE_DIR / "logs"

st.set_page_config(page_title="EGX Institutional System", layout="wide")

st.title("EGX Institutional Trading System v11")
st.caption("Real EGX Universe + Persistent Database + Data Quality")

paths = {
    "watchlist": REPORTS_DIR / "daily_watchlist.csv",
    "presession": REPORTS_DIR / "presession_watchlist.csv",
    "seasonality": REPORTS_DIR / "seasonality_v2.csv",
    "dna": REPORTS_DIR / "stock_dna_v1.csv",
    "backtest": REPORTS_DIR / "backtest_summary.csv",
    "intraday": REPORTS_DIR / "intraday_latest_signals.csv",
    "live": REPORTS_DIR / "live_session_signals.csv",
    "journal": REPORTS_DIR / "journal_review.csv",
    "journal_trades": REPORTS_DIR / "journal_trades_enriched.csv",
    "feature_perf": REPORTS_DIR / "feature_performance.csv",
    "weights": REPORTS_DIR / "weight_suggestions.csv",
    "risk": REPORTS_DIR / "risk_allocation.csv",
    "health": REPORTS_DIR / "healthcheck.csv",
    "manifest": LOGS_DIR / "run_manifest.json",
    "quality": REPORTS_DIR / "data_quality_report.csv",
}

tabs = st.tabs([
    "System", "Data Ops", "Daily Ranking", "Execution Plan", "Risk", "Intraday",
    "Live Simulator", "Journal", "Learning", "Pre-session", "Stock DNA", "Seasonality", "Backtest"
])

with tabs[0]:
    st.subheader("System Health")
    if paths["health"].exists():
        st.dataframe(pd.read_csv(paths["health"]), use_container_width=True)
    else:
        st.info("Run: python run_pipeline.py --mode full")

    st.subheader("Run Manifest")
    if paths["manifest"].exists():
        st.json(json.loads(paths["manifest"].read_text(encoding="utf-8")))
    else:
        st.info("No manifest yet.")

with tabs[1]:
    st.subheader("Data Quality")
    if paths["quality"].exists():
        quality = pd.read_csv(paths["quality"])
        st.dataframe(quality, use_container_width=True)
    else:
        st.info("Run: python collect_data.py")

    sources_file = BASE_DIR / "config" / "sources.json"
    if sources_file.exists():
        st.subheader("Source Registry")
        st.json(json.loads(sources_file.read_text(encoding="utf-8")))

if not paths["watchlist"].exists():
    with tabs[2]:
        st.warning("No daily_watchlist.csv found. Run: python run_pipeline.py --mode full")
    st.stop()

watchlist = pd.read_csv(paths["watchlist"])

with tabs[2]:
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Stocks Ranked", len(watchlist))
    col2.metric("Top Score", round(watchlist["final_score"].max(), 2))
    col3.metric("Priority Picks", int((watchlist["decision"] == "Priority Watch / Possible Entry").sum()))
    col4.metric("Average RVOL", round(watchlist["rvol"].mean(), 2))
    st.dataframe(watchlist.sort_values("final_score", ascending=False), use_container_width=True)
    top = watchlist.sort_values("final_score", ascending=False).head(20)
    st.plotly_chart(px.bar(top, x="symbol", y="final_score", hover_data=["sector", "decision", "rvol", "close_quality", "explosion_type"]), use_container_width=True)

with tabs[3]:
    cols = ["symbol", "sector", "close", "explosion_type", "explosion_score", "entry_zone_low", "entry_zone_high", "stop_loss", "target_1", "target_2", "risk_pct", "target_1_pct", "target_2_pct", "execution_rule", "decision"]
    st.dataframe(watchlist[[c for c in cols if c in watchlist.columns]].sort_values("explosion_score", ascending=False), use_container_width=True)

with tabs[4]:
    if paths["risk"].exists():
        risk = pd.read_csv(paths["risk"])
        approved = risk[risk["risk_decision"].str.contains("Approved|Small Size", na=False)]
        c1, c2, c3 = st.columns(3)
        c1.metric("Allocated Trades", len(approved))
        c2.metric("Total Exposure", round(approved["position_value"].sum(), 2))
        c3.metric("Total Risk", round(approved["trade_risk_value"].sum(), 2))
        st.dataframe(risk.sort_values("position_value", ascending=False), use_container_width=True)
        st.plotly_chart(px.bar(risk.head(20), x="symbol", y="position_value", color="risk_decision"), use_container_width=True)
    else:
        st.info("Run: python risk_allocation.py")

with tabs[5]:
    if paths["intraday"].exists():
        intraday = pd.read_csv(paths["intraday"])
        st.dataframe(intraday.sort_values("ignition_score", ascending=False), use_container_width=True)
        st.plotly_chart(px.scatter(intraday, x="intraday_rvol", y="bar_close_quality", size="ignition_score", color="intraday_signal", hover_name="symbol"), use_container_width=True)
    else:
        st.info("Run: python intraday.py")

with tabs[6]:
    if paths["live"].exists():
        live = pd.read_csv(paths["live"])
        st.dataframe(live.sort_values(["sim_priority", "ignition_score"], ascending=[True, False]), use_container_width=True)
    else:
        st.info("Run: python live_simulator.py")

with tabs[7]:
    if paths["journal"].exists():
        st.dataframe(pd.read_csv(paths["journal"]), use_container_width=True)
    else:
        st.info("Run: python journal_review.py")
    if paths["journal_trades"].exists():
        st.subheader("Trades")
        st.dataframe(pd.read_csv(paths["journal_trades"]), use_container_width=True)

with tabs[8]:
    if paths["feature_perf"].exists():
        perf = pd.read_csv(paths["feature_perf"])
        st.dataframe(perf, use_container_width=True)
        st.plotly_chart(px.bar(perf, x="feature", y="correlation_to_return", hover_data=["top_quartile_avg_return", "coverage_count"]), use_container_width=True)
    else:
        st.info("Run: python learning_loop.py")
    if paths["weights"].exists():
        weights = pd.read_csv(paths["weights"])
        st.subheader("Suggested Weights")
        st.dataframe(weights, use_container_width=True)
        st.plotly_chart(px.pie(weights, names="feature", values="suggested_weight"), use_container_width=True)

with tabs[9]:
    if paths["presession"].exists():
        st.dataframe(pd.read_csv(paths["presession"]).sort_values("final_score", ascending=False), use_container_width=True)
    else:
        st.info("Run: python presession.py")

with tabs[10]:
    if paths["dna"].exists():
        st.dataframe(pd.read_csv(paths["dna"]).sort_values("dna_score", ascending=False), use_container_width=True)

with tabs[11]:
    if paths["seasonality"].exists():
        st.dataframe(pd.read_csv(paths["seasonality"]).sort_values("seasonality_score", ascending=False), use_container_width=True)

with tabs[12]:
    if paths["backtest"].exists():
        st.dataframe(pd.read_csv(paths["backtest"]), use_container_width=True)
    else:
        st.info("Run: python backtest.py")
