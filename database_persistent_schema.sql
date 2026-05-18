from pathlib import Path
import subprocess
import sys
import json
from datetime import datetime

class PipelineRunner:
    def __init__(self, base_dir: Path, logs_dir: Path):
        self.base_dir = base_dir
        self.logs_dir = logs_dir
        self.logs_dir.mkdir(parents=True, exist_ok=True)
        self.steps = []

    def run_step(self, name: str, command: list[str], required: bool = True):
        started = datetime.now()
        result = {
            "name": name,
            "command": " ".join(command),
            "required": required,
            "started_at": started.isoformat(timespec="seconds"),
            "status": "pending",
            "stdout": "",
            "stderr": "",
        }

        try:
            proc = subprocess.run(
                command,
                cwd=self.base_dir,
                capture_output=True,
                text=True,
                check=False
            )
            result["stdout"] = proc.stdout
            result["stderr"] = proc.stderr
            result["returncode"] = proc.returncode
            result["status"] = "ok" if proc.returncode == 0 else "error"

            if proc.returncode != 0 and required:
                self.steps.append(result)
                raise RuntimeError(f"Pipeline step failed: {name}\n{proc.stderr}")

        except Exception as exc:
            result["status"] = "error"
            result["stderr"] = result.get("stderr") or str(exc)
            self.steps.append(result)
            if required:
                raise
            return result

        result["ended_at"] = datetime.now().isoformat(timespec="seconds")
        self.steps.append(result)
        return result

    def write_manifest(self):
        manifest = {
            "generated_at": datetime.now().isoformat(timespec="seconds"),
            "steps": self.steps,
        }
        path = self.logs_dir / "run_manifest.json"
        path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

        md = ["# EGX Pipeline Run Manifest", ""]
        for step in self.steps:
            md.append(f"## {step['name']}")
            md.append(f"- Status: {step['status']}")
            md.append(f"- Command: `{step['command']}`")
            if step.get("stderr"):
                md.append(f"- Error: `{step['stderr'][:500]}`")
            md.append("")
        (self.logs_dir / "run_manifest.md").write_text("\n".join(md), encoding="utf-8")

        return path
