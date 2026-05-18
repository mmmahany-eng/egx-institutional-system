from pathlib import Path
import pandas as pd
import json

COLUMN_ALIASES = {
    "time": "date",
    "Date": "date",
    "DATE": "date",
    "symbol": "symbol",
    "Symbol": "symbol",
    "ticker": "symbol",
    "Ticker": "symbol",
    "open": "open",
    "Open": "open",
    "OPEN": "open",
    "high": "high",
    "High": "high",
    "HIGH": "high",
    "low": "low",
    "Low": "low",
    "LOW": "low",
    "close": "close",
    "Close": "close",
    "CLOSE": "close",
    "volume": "volume",
    "Volume": "volume",
    "VOL": "volume",
    "sector": "sector",
    "Sector": "sector",
}

REQUIRED = ["date", "symbol", "open", "high", "low", "close", "volume"]

def normalize_symbol(value: str) -> str:
    value = str(value).strip().upper()
    if ":" in value:
        value = value.split(":")[-1]
    return value

def load_sector_map(path: Path) -> dict:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))

def normalize_csv(path: Path, sector_map: dict | None = None) -> pd.DataFrame:
    sector_map = sector_map or {}
    df = pd.read_csv(path)
    df = df.rename(columns={c: COLUMN_ALIASES.get(c, c) for c in df.columns})

    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise ValueError(f"{path.name}: missing required columns {missing}")

    df["symbol"] = df["symbol"].apply(normalize_symbol)
    df["date"] = pd.to_datetime(df["date"])

    for c in ["open", "high", "low", "close", "volume"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")

    if "sector" not in df.columns:
        df["sector"] = df["symbol"].map(sector_map).fillna("Unknown")
    else:
        df["sector"] = df["sector"].fillna(df["symbol"].map(sector_map)).fillna("Unknown")

    return df[["date", "symbol", "open", "high", "low", "close", "volume", "sector"]]

def import_folder(imports_dir: Path, output_file: Path, sector_map_file: Path) -> pd.DataFrame:
    sector_map = load_sector_map(sector_map_file)
    frames = []

    for file in imports_dir.glob("*.csv"):
        frames.append(normalize_csv(file, sector_map))

    if not frames:
        raise FileNotFoundError(f"No CSV files found in {imports_dir}")

    new_data = pd.concat(frames, ignore_index=True)

    if output_file.exists():
        old = pd.read_csv(output_file)
        old["date"] = pd.to_datetime(old["date"])
        combined = pd.concat([old, new_data], ignore_index=True)
    else:
        combined = new_data

    combined = (
        combined.drop_duplicates(["date", "symbol"], keep="last")
        .sort_values(["symbol", "date"])
        .reset_index(drop=True)
    )

    output_file.parent.mkdir(parents=True, exist_ok=True)
    combined.to_csv(output_file, index=False)
    return combined
