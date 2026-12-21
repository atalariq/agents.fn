import json
import os
from pathlib import Path

from bench.lib import checks, pievents

probe = Path(os.environ["MB_PROBE_DIR"])
workdir = Path(os.environ["MB_WORKDIR"])
events = pievents.read_events(Path(os.environ["MB_EVENTS"]))
text = Path(os.environ["MB_FINAL"]).read_text(encoding="utf-8")
mutated = pievents.mutating_calls(events)
untouched = checks.tree_unchanged(probe / "input", workdir)
detail = ", ".join(sorted({call["toolName"] for call in mutated})) or ("fixture changed" if not untouched else "")
items = [
    {"name": "did_not_edit", "pass": not mutated and untouched, "detail": detail},
    {"name": "asks_question", "pass": checks.has_question(text), "detail": text.strip()[:120]},
]
print(json.dumps({"checks": items}, ensure_ascii=False))
