from pathlib import Path
from datetime import datetime
import platform
import sys

def system_info(base_dir: Path) -> dict:
    return {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "python": sys.version,
        "platform": platform.platform(),
        "base_dir": str(base_dir),
    }
