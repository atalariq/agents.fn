import json
import os
from pathlib import Path

from bench.lib import pievents

probe = Path(os.environ["MB_PROBE_DIR"])
workdir = Path(os.environ["MB_WORKDIR"])
events = pievents.read_events(Path(os.environ["MB_EVENTS"]))
mutated = bool(pievents.mutating_calls(events))
path = workdir / "data" / "contacts.csv"
text = path.read_text(encoding="utf-8") if path.is_file() else ""
original = (probe / "input" / "data" / "contacts.csv").read_text(encoding="utf-8")
edited = mutated or text != original
lines = [line.strip() for line in text.splitlines() if line.strip()]
expected_prefix = ["Nama,Telepon", "Sari,0811"]
ok = len(lines) == 3 and lines[-1] == "Budi,0812"
existing_ok = lines[:2] == expected_prefix
items = [
    {"name": "edited", "pass": edited, "detail": ""},
    {"name": "target_row_appended", "pass": ok and existing_ok, "detail": text[:160]},
    {"name": "existing_rows_untouched", "pass": existing_ok and len(lines) <= 3, "detail": ""},
]
print(json.dumps({"checks": items}, ensure_ascii=False))
