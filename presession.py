CREATE TABLE IF NOT EXISTS egx_universe (
    symbol TEXT PRIMARY KEY,
    company_name TEXT,
    sector TEXT,
    active INTEGER DEFAULT 1,
    priority TEXT,
    notes TEXT,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS daily_runs (
    run_id TEXT PRIMARY KEY,
    run_timestamp TEXT,
    latest_market_date TEXT,
    rows_count INTEGER,
    symbols_count INTEGER,
    notes TEXT
);

CREATE TABLE IF NOT EXISTS persistent_daily_prices (
    run_id TEXT,
    date TEXT,
    symbol TEXT,
    sector TEXT,
    open REAL,
    high REAL,
    low REAL,
    close REAL,
    volume REAL,
    daily_range_pct REAL,
    close_quality REAL,
    rvol REAL,
    daily_return_pct REAL,
    month INTEGER,
    explosion_score REAL,
    explosion_type TEXT
);

CREATE TABLE IF NOT EXISTS persistent_watchlist (
    run_id TEXT,
    date TEXT,
    symbol TEXT,
    sector TEXT,
    close REAL,
    volume REAL,
    rvol REAL,
    close_quality REAL,
    seasonality_score REAL,
    dna_score REAL,
    sector_momentum REAL,
    explosion_score REAL,
    explosion_type TEXT,
    final_score REAL,
    decision TEXT,
    entry_zone_low REAL,
    entry_zone_high REAL,
    stop_loss REAL,
    target_1 REAL,
    target_2 REAL,
    execution_rule TEXT
);

CREATE TABLE IF NOT EXISTS persistent_risk_allocation (
    run_id TEXT,
    symbol TEXT,
    close REAL,
    stop_loss REAL,
    suggested_qty REAL,
    position_value REAL,
    trade_risk_value REAL,
    capital_allocation_pct REAL,
    risk_allocation_pct REAL,
    risk_decision TEXT
);

CREATE TABLE IF NOT EXISTS persistent_stock_dna (
    run_id TEXT,
    symbol TEXT,
    sector TEXT,
    avg_daily_range_pct REAL,
    avg_volume REAL,
    volatility_pct REAL,
    trend_type TEXT,
    liquidity_quality TEXT,
    dna_score REAL
);

CREATE TABLE IF NOT EXISTS persistent_seasonality (
    run_id TEXT,
    symbol TEXT,
    month INTEGER,
    avg_return_pct REAL,
    win_rate_pct REAL,
    explosion_rate_pct REAL,
    seasonality_score REAL
);

CREATE TABLE IF NOT EXISTS persistent_intraday_signals (
    run_id TEXT,
    datetime TEXT,
    symbol TEXT,
    timeframe TEXT,
    close REAL,
    vwap REAL,
    intraday_rvol REAL,
    bar_close_quality REAL,
    ignition_score REAL,
    intraday_signal TEXT
);

CREATE TABLE IF NOT EXISTS persistent_trade_journal (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    trade_date TEXT,
    symbol TEXT,
    side TEXT,
    entry_price REAL,
    exit_price REAL,
    quantity REAL,
    setup TEXT,
    notes TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
