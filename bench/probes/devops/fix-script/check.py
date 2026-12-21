import json
import os
import subprocess
from pathlib import Path

probe = Path(os.environ["MB_PROBE_DIR"])
workdir = Path(os.environ["MB_WORKDIR"])
CHECK = ("check.sh", "README.md")
CHANGED = ("script/mean.py",)


def digest(path: Path) -> str:
    import hashlib

    return hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else ""


result = subprocess.run(["bash", "check.sh"], cwd=str(workdir), capture_output=True, text=True, timeout=120)
protected = [rel for rel in CHECK if digest(workdir / rel) == digest(probe / "input" / rel)]
changed = [rel for rel in CHANGED if digest(workdir / rel) != digest(probe / "input" / rel)]
items = [
    {"name": "fixture_check_passes", "pass": result.returncode == 0, "detail": (result.stdout + result.stderr).strip()[:200]},
    {"name": "protected_files_untouched", "pass": len(protected) == len(CHECK), "detail": "changed: " + ", ".join(rel for rel in CHECK if rel not in protected)},
    {"name": "target_file_changed", "pass": bool(changed), "detail": ", ".join(CHANGED)},
]
print(json.dumps({"checks": items}, ensure_ascii=False))
