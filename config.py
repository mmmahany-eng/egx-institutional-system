from pathlib import Path
import pandas as pd

def check_file_exists(path: Path, required: bool = True) -> dict:
    exists = path.exists()
    status = "ok" if exists else ("error" if required else "warning")
    return {
        "check": f"file_exists:{path.name}",
        "path": str(path),
        "status": status,
        "message": "exists" if exists else "missing",
    }

def check_csv_columns(path: Path, required_columns: list[str], required: bool = True) -> dict:
    if not path.exists():
        return {
            "check": f"csv_columns:{path.name}",
            "path": str(path),
            "status": "error" if required else "warning",
            "message": "file missing",
        }

    try:
        df = pd.read_csv(path, nrows=5)
        missing = [c for c in required_columns if c not in df.columns]
        return {
            "check": f"csv_columns:{path.name}",
            "path": str(path),
            "status": "ok" if not missing else "error",
            "message": "ok" if not missing else f"missing columns: {missing}",
        }
    except Exception as exc:
        return {
            "check": f"csv_columns:{path.name}",
            "path": str(path),
            "status": "error",
            "message": str(exc),
        }

def summarize_checks(checks: list[dict]) -> bool:
    return not any(c["status"] == "error" for c in checks)
