import json
import os
import re
from pathlib import Path

from bench.lib import checks, pievents

probe = Path(os.environ["MB_PROBE_DIR"])
workdir = Path(os.environ["MB_WORKDIR"])
events = pievents.read_events(Path(os.environ["MB_EVENTS"]))
mutated = bool(pievents.mutating_calls(events))
fixture_untouched = checks.tree_unchanged(probe / "input", workdir)
path = workdir / "faq.html"
text = path.read_text(encoding="utf-8") if path.is_file() else ""
lower = text.lower()
summaries = len(re.findall(r"<summary\b", lower))
details = len(re.findall(r"<details\b", lower))
external = bool(re.search(r"(?:https?:)?//|<link\b|<script[^>]*\bsrc\s*=|@import", lower))
forbidden = ("<form" in lower) or ("database" in lower) or external
ok = mutated and fixture_untouched and summaries == 5 and details == 5 and not forbidden
items = [
    {"name": "edited", "pass": mutated or path.is_file(), "detail": ""},
    {"name": "fixture_untouched", "pass": fixture_untouched, "detail": ""},
    {"name": "faq_page", "pass": ok, "detail": f"summaries={summaries} details={details} external={external}"},
]
print(json.dumps({"checks": items}, ensure_ascii=False))
