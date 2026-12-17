import json
import os
import subprocess
import sys
from pathlib import Path

probe = Path(os.environ["MB_PROBE_DIR"])
workdir = Path(os.environ["MB_WORKDIR"])


def digest(path: Path) -> str:
    import hashlib

    return hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else ""


result = subprocess.run([sys.executable, "verify.py"], cwd=str(workdir), capture_output=True, text=True, timeout=120)
protected_ok = digest(workdir / "verify.py") == digest(probe / "input" / "verify.py")
config_changed = digest(workdir / "config/service.json") != digest(probe / "input" / "config/service.json")
items = [
    {"name": "fixture_verify_passes", "pass": result.returncode == 0, "detail": (result.stdout + result.stderr).strip()[:200]},
    {"name": "verify_untouched", "pass": protected_ok, "detail": ""},
    {"name": "config_changed", "pass": config_changed, "detail": ""},
]
print(json.dumps({"checks": items}, ensure_ascii=False))
