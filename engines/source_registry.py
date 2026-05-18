from pathlib import Path
import json

def load_sources(path: Path) -> list[dict]:
    if not path.exists():
        return []
    data = json.loads(path.read_text(encoding="utf-8"))
    return data.get("sources", [])

def enabled_sources(path: Path) -> list[dict]:
    return [s for s in load_sources(path) if s.get("enabled")]
