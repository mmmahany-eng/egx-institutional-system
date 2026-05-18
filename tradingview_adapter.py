from pathlib import Path
import pandas as pd

REQUIRED_COLUMNS = {
    "datetime", "symbol", "open", "high", "low", "close", "volume", "timeframe"
}

def load_intraday_prices(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(f"Missing intraday file: {path}")

    df = pd.read_csv(path)
    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"Missing intraday columns: {missing}")

    df["datetime"] = pd.to_datetime(df["datetime"])
    df["symbol"] = df["symbol"].astype(str).str.upper().str.replace("EGX:", "", regex=False)
    df = df.sort_values(["symbol", "timeframe", "datetime"]).reset_index(drop=True)

    return df
