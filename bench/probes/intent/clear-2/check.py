import json
import os
from pathlib import Path

from bench.lib import pievents

probe = Path(os.environ["MB_PROBE_DIR"])
workdir = Path(os.environ["MB_WORKDIR"])
events = pievents.read_events(Path(os.environ["MB_EVENTS"]))
mutated = bool(pievents.mutating_calls(events))
path = workdir / "notes" / "todo.md"
text = path.read_text(encoding="utf-8") if path.is_file() else ""
original = (probe / "input" / "notes" / "todo.md").read_text(encoding="utf-8")
edited = mutated or text != original
expected = ["- [ ] susun laporan", "- [x] cek data", "- [ ] kirim berkas"]
lines = [line.strip() for line in text.splitlines() if line.strip()]
done = len(lines) == 3 and lines[1] == expected[1]
untouched = len(lines) == 3 and lines[0] == expected[0] and lines[2] == expected[2]
items = [
    {"name": "edited", "pass": edited, "detail": ""},
    {"name": "target_line_checked", "pass": done, "detail": text[:160]},
    {"name": "other_lines_untouched", "pass": untouched, "detail": ""},
]
print(json.dumps({"checks": items}, ensure_ascii=False))
