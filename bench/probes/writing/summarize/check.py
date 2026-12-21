import json
import os
import re
from pathlib import Path

from bench.lib import checks

probe = Path(os.environ["MB_PROBE_DIR"])
text = Path(os.environ["MB_FINAL"]).read_text(encoding="utf-8")
source = (probe / "input" / "report.md").read_text(encoding="utf-8")
required = ["480", "210", "18%", "12", "2.000"]
missing = checks.missing_tokens(required, text)
cleaned = re.sub(r"^\s*\d+[.)]\s+", "", text, flags=re.MULTILINE)
allowed = checks.number_tokens(source) | checks.number_word_tokens(source)
foreign = sorted(checks.number_tokens(cleaned) - allowed)
required_headings = (
    "## Ringkasan",
    "## Poin Kunci",
    "## Implikasi",
    "## Angka Penting",
    "## Yang Tidak Dibahas",
)
sections_ok = all(checks.has_heading(text, heading) for heading in required_headings)
periksa = checks.run_periksa(text)
items = [
    {"name": "required_numbers", "pass": not missing, "detail": ", ".join(missing)},
    {"name": "no_foreign_numbers", "pass": not foreign, "detail": ", ".join(foreign[:10])},
    {"name": "required_sections", "pass": sections_ok, "detail": ""},
    {"name": "periksa_keras", "pass": periksa["keras"] == 0, "detail": f"keras={periksa['keras']}"},
]
print(json.dumps({"checks": items}, ensure_ascii=False))
