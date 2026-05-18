import pandas as pd
from pathlib import Path

DEFAULT_WEIGHTS = {
    "seasonality_score": 0.20,
    "dna_score": 0.20,
    "rvol": 0.20,
    "close_quality": 0.15,
    "sector_momentum": 0.10,
    "explosion_score": 0.15,
}

def load_weights(path: Path | None = None) -> dict:
    if path is None or not path.exists():
        return DEFAULT_WEIGHTS

    df = pd.read_csv(path)
    if "feature" not in df.columns or "suggested_weight" not in df.columns:
        return DEFAULT_WEIGHTS

    weights = dict(zip(df["feature"], df["suggested_weight"]))
    merged = DEFAULT_WEIGHTS.copy()
    merged.update({k: float(v) for k, v in weights.items() if pd.notna(v)})
    return merged
