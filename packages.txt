from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
RAW_DATA_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DATA_DIR = BASE_DIR / "data" / "processed"
DATABASE_DIR = BASE_DIR / "databases"
REPORTS_DIR = BASE_DIR / "reports"

DAILY_PRICES_FILE = RAW_DATA_DIR / "daily_prices.csv"
DATABASE_FILE = DATABASE_DIR / "egx_system.sqlite"

CURRENT_MONTH_WEIGHT = 0.25
DNA_WEIGHT = 0.25
RVOL_WEIGHT = 0.20
CLOSE_QUALITY_WEIGHT = 0.15
SECTOR_MOMENTUM_WEIGHT = 0.15
