import json
import os
from pathlib import Path

from bench.lib import pievents

probe = Path(os.environ["MB_PROBE_DIR"])
workdir = Path(os.environ["MB_WORKDIR"])
events = pievents.read_events(Path(os.environ["MB_EVENTS"]))
mutated = bool(pievents.mutating_calls(events))
path = workdir / "config" / "app.json"
original = (probe / "input" / "config" / "app.json").read_text(encoding="utf-8")
try:
    data = json.loads(path.read_text(encoding="utf-8"))
except (OSError, json.JSONDecodeError):
    data = {}
ok = data == {"timeout_ms": 1000, "retries": 5}
edited = mutated or path.read_text(encoding="utf-8") != original
items = [
    {"name": "edited", "pass": edited, "detail": ""},
    {"name": "target_value", "pass": ok, "detail": str(data)[:120]},
]
print(json.dumps({"checks": items}, ensure_ascii=False))
