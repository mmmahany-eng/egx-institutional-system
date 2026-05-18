from pathlib import Path
import json
import pandas as pd

DAILY_ALIASES = {
    "time": "date",
    "Time": "date",
    "date": "date",
    "Date": "date",
    "ticker": "symbol",
    "Ticker": "symbol",
    "symbol": "symbol",
    "Symbol": "symbol",
    "open": "open",
    "Open": "open",
    "high": "high",
    "High": "high",
    "low": "low",
    "Low": "low",
    "close": "close",
    "Close": "close",
    "Volume": "volume",
    "volume": "volume",
    "Vol": "volume",
}

INTRADAY_ALIASES = {
    **DAILY_ALIASES,
    "datetime": "datetime",
    "Datetime": "datetime",
    "timeframe": "timeframe",
    "Timeframe": "timeframe",
    "interval": "timeframe",
    "Interval": "timeframe",
}

def normalize_symbol(value: str, prefix: str = "EGX:") -> str:
    value = str(value).strip().upper()
    if value.startswith(prefix):
        value = value.replace(prefix, "", 1)
    if ":" in value:
        value = value.split(":")[-1]
    return value

def load_json(path: Path) -> dict:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))

def load_sector_map(path: Path) -> dict:
    if not path.exists():
        return {}
    return load_json(path)

def normalize_columns(df: pd.DataFrame, aliases: dict) -> pd.DataFrame:
    return df.rename(columns={c: aliases.get(c, c) for c in df.columns})

def normalize_daily_export(path: Path, sector_map: dict | None = None, prefix: str = "EGX:") -> pd.DataFrame:
    sector_map = sector_map or {}
    df = pd.read_csv(path)
    df = normalize_columns(df, DAILY_ALIASES)

    required = ["date", "symbol", "open", "high", "low", "close", "volume"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"{path.name}: missing TradingView daily columns: {missing}")

    df["date"] = pd.to_datetime(df["date"])
    df["symbol"] = df["symbol"].apply(lambda x: normalize_symbol(x, prefix=prefix))

    for col in ["open", "high", "low", "close", "volume"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    if "sector" not in df.columns:
        df["sector"] = df["symbol"].map(sector_map).fillna("Unknown")
    else:
        df["sector"] = df["sector"].fillna(df["symbol"].map(sector_map)).fillna("Unknown")

    return df[["date", "symbol", "open", "high", "low", "close", "volume", "sector"]]

def normalize_intraday_export(path: Path, prefix: str = "EGX:") -> pd.DataFrame:
    df = pd.read_csv(path)
    df = normalize_columns(df, INTRADAY_ALIASES)

    if "datetime" not in df.columns and "date" in df.columns:
        df = df.rename(columns={"date": "datetime"})

    required = ["datetime", "symbol", "open", "high", "low", "close", "volume", "timeframe"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"{path.name}: missing TradingView intraday columns: {missing}")

    df["datetime"] = pd.to_datetime(df["datetime"])
    df["symbol"] = df["symbol"].apply(lambda x: normalize_symbol(x, prefix=prefix))

    for col in ["open", "high", "low", "close", "volume"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df["timeframe"] = df["timeframe"].astype(str)
    return df[["datetime", "symbol", "open", "high", "low", "close", "volume", "timeframe"]]

def normalize_market_movers(path: Path, prefix: str = "EGX:") -> pd.DataFrame:
    df = pd.read_csv(path)
    df = normalize_columns(df, {
        "ticker": "symbol",
        "Ticker": "symbol",
        "symbol": "symbol",
        "Symbol": "symbol",
        "last": "last",
        "Last": "last",
        "change_pct": "change_pct",
        "Change %": "change_pct",
        "volume": "volume",
        "Volume": "volume",
        "sector": "sector",
        "Sector": "sector",
    })

    required = ["symbol"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"{path.name}: missing market mover columns: {missing}")

    df["symbol"] = df["symbol"].apply(lambda x: normalize_symbol(x, prefix=prefix))
    for col in ["last", "change_pct", "volume"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    if "sector" not in df.columns:
        df["sector"] = "Unknown"
    return df

def combine_exports(folder: Path, normalizer, *args, **kwargs) -> pd.DataFrame:
    frames = []
    for file in sorted(folder.glob("*.csv")):
        frames.append(normalizer(file, *args, **kwargs))
    if not frames:
        return pd.DataFrame()
    return pd.concat(frames, ignore_index=True)
