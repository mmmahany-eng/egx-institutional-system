CREATE TABLE IF NOT EXISTS daily_prices (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT NOT NULL,
    symbol TEXT NOT NULL,
    sector TEXT,
    open REAL,
    high REAL,
    low REAL,
    close REAL,
    volume REAL,
    daily_range_pct REAL,
    close_quality REAL,
    rvol REAL,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS stock_dna (
    symbol TEXT PRIMARY KEY,
    sector TEXT,
    avg_daily_range_pct REAL,
    avg_volume REAL,
    volatility_pct REAL,
    trend_type TEXT,
    liquidity_quality TEXT,
    continuation_behavior TEXT,
    risk_level TEXT,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS seasonality (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    symbol TEXT NOT NULL,
    month INTEGER NOT NULL,
    avg_return_pct REAL,
    win_rate_pct REAL,
    explosion_rate_pct REAL,
    seasonality_score REAL,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS daily_watchlist (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT NOT NULL,
    symbol TEXT NOT NULL,
    final_score REAL,
    seasonality_score REAL,
    dna_score REAL,
    rvol REAL,
    close_quality REAL,
    sector_momentum REAL,
    decision TEXT,
    notes TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
