import sys
import subprocess
from pathlib import Path
from config import BASE_DIR

def main():
    cmd = [sys.executable, "run_pipeline.py", "--mode", "daily"]
    proc = subprocess.run(cmd, cwd=BASE_DIR)
    raise SystemExit(proc.returncode)

if __name__ == "__main__":
    main()
