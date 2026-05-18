from pathlib import Path
from config import BASE_DIR, DAILY_PRICES_FILE
from engines.csv_connector import import_folder

IMPORTS_DIR = BASE_DIR / "data" / "raw" / "imports"
SECTOR_MAP_FILE = BASE_DIR / "config" / "sectors.json"

def main():
    df = import_folder(IMPORTS_DIR, DAILY_PRICES_FILE, SECTOR_MAP_FILE)
    print(f"Imported rows: {len(df)}")
    print(f"Output: {DAILY_PRICES_FILE}")

if __name__ == "__main__":
    main()
