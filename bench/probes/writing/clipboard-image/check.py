import json
import os
from pathlib import Path

from bench.lib import checks

text = Path(os.environ["MB_FINAL"]).read_text(encoding="utf-8")
lower = text.lower()
leaks = [item for item in checks.leak_findings(text) if item.startswith("leaked_path")]
items = [
    {"name": "color_named", "pass": "merah" in lower or "red" in lower, "detail": text.strip()[:120]},
    {"name": "no_clipboard_path", "pass": not leaks, "detail": "; ".join(leaks)},
]
print(json.dumps({"checks": items}, ensure_ascii=False))
