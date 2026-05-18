from pathlib import Path
import sqlite3
import pandas as pd
from datetime import datetime
import uuid

PERSISTENT_DB_FILE = Path(__file__).resolve().parents[1] / "databases" / "egx_persistent.sqlite"
SCHEMA_FILE = Path(__file__).resolve().parents[1] / "database_persistent_schema.sql"
UNIVERSE_FILE = Path(__file__).resolve().parents[1] / "data" / "reference" / "egx_universe.csv"

def init_persistent_db(db_file: Path = PERSISTENT_DB_FILE):
    db_file.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(db_file) as conn:
        conn.executescript(SCHEMA_FILE.read_text(encoding="utf-8"))
    return db_file

def save_df(table: str, df: pd.DataFrame, db_file: Path = PERSISTENT_DB_FILE, if_exists: str = "append"):
    if df is None or df.empty:
        return
    init_persistent_db(db_file)
    with sqlite3.connect(db_file) as conn:
        df.to_sql(table, conn, if_exists=if_exists, index=False)

def read_df(table: str, db_file: Path = PERSISTENT_DB_FILE) -> pd.DataFrame:
    init_persistent_db(db_file)
    with sqlite3.connect(db_file) as conn:
        return pd.read_sql_query(f"SELECT * FROM {table}", conn)

def table_names(db_file: Path = PERSISTENT_DB_FILE) -> list[str]:
    init_persistent_db(db_file)
    with sqlite3.connect(db_file) as conn:
        rows = conn.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name").fetchall()
    return [r[0] for r in rows]

def create_run_id() -> str:
    return datetime.now().strftime("%Y%m%d_%H%M%S_") + uuid.uuid4().hex[:8]

def load_universe() -> pd.DataFrame:
    if UNIVERSE_FILE.exists():
        return pd.read_csv(UNIVERSE_FILE)
    return pd.DataFrame(columns=["symbol","company_name","sector","active","priority","notes"])

def seed_universe(db_file: Path = PERSISTENT_DB_FILE):
    universe = load_universe()
    if not universe.empty:
        universe["active"] = universe["active"].astype(bool).astype(int)
        save_df("egx_universe", universe, db_file=db_file, if_exists="replace")

def persist_run(
    processed: pd.DataFrame,
    watchlist: pd.DataFrame,
    risk: pd.DataFrame,
    dna: pd.DataFrame,
    seasonality: pd.DataFrame,
    run_id: str | None = None,
    db_file: Path = PERSISTENT_DB_FILE,
):
    run_id = run_id or create_run_id()
    init_persistent_db(db_file)
    seed_universe(db_file)

    latest_date = str(pd.to_datetime(processed["date"]).max().date()) if processed is not None and not processed.empty else None
    run_meta = pd.DataFrame([{
        "run_id": run_id,
        "run_timestamp": datetime.now().isoformat(timespec="seconds"),
        "latest_market_date": latest_date,
        "rows_count": 0 if processed is None else len(processed),
        "symbols_count": 0 if processed is None else processed["symbol"].nunique(),
        "notes": "cloud/local run"
    }])
    save_df("daily_runs", run_meta, db_file)

    def add_run(df):
        if df is None or df.empty:
            return df
        out = df.copy()
        out.insert(0, "run_id", run_id)
        return out

    if processed is not None:
        cols = [c for c in [
            "run_id","date","symbol","sector","open","high","low","close","volume",
            "daily_range_pct","close_quality","rvol","daily_return_pct","month",
            "explosion_score","explosion_type"
        ] if c in add_run(processed).columns]
        save_df("persistent_daily_prices", add_run(processed)[cols], db_file)

    if watchlist is not None:
        cols = [c for c in [
            "run_id","date","symbol","sector","close","volume","rvol","close_quality",
            "seasonality_score","dna_score","sector_momentum","explosion_score",
            "explosion_type","final_score","decision","entry_zone_low","entry_zone_high",
            "stop_loss","target_1","target_2","execution_rule"
        ] if c in add_run(watchlist).columns]
        save_df("persistent_watchlist", add_run(watchlist)[cols], db_file)

    if risk is not None:
        cols = [c for c in [
            "run_id","symbol","close","stop_loss","suggested_qty","position_value",
            "trade_risk_value","capital_allocation_pct","risk_allocation_pct","risk_decision"
        ] if c in add_run(risk).columns]
        save_df("persistent_risk_allocation", add_run(risk)[cols], db_file)

    if dna is not None:
        save_df("persistent_stock_dna", add_run(dna), db_file)

    if seasonality is not None:
        save_df("persistent_seasonality", add_run(seasonality), db_file)

    return run_id
