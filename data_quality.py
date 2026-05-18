import pandas as pd
from pathlib import Path

def load_manual_exclusions(path: Path) -> set[str]:
    if not path.exists():
        return set()

    df = pd.read_csv(path)
    if df.empty:
        return set()

    df["active"] = df["active"].astype(str).str.lower().isin(["true", "1", "yes", "y"])
    return set(df.loc[df["active"], "symbol"].astype(str).str.upper())
