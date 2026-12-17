import json
import os
import re
from pathlib import Path

from bench.lib import checks

probe = Path(os.environ["MB_PROBE_DIR"])
text = Path(os.environ["MB_FINAL"]).read_text(encoding="utf-8")
source = (probe / "input" / "paper.md").read_text(encoding="utf-8")
prompt = (probe / "prompt.md").read_text(encoding="utf-8")
required = ["1.200", "42", "18%"]
missing = checks.missing_tokens(required, text)
cites = sorted({int(number) for number in re.findall(r"\bP(\d+)\b", text)})
citations_ok = len(cites) >= 2 and all(1 <= number <= 6 for number in cites)
required_headings = (
    "## Ringkasan",
    "## Temuan",
    "## Inferensi",
    "## Pertanyaan Terbuka",
)
structure_ok = all(checks.has_heading(text, heading) for heading in required_headings)
cleaned = re.sub(r"\bP\d+\b", "", text)
allowed = (
    checks.number_tokens(source)
    | checks.number_tokens(prompt)
    | checks.number_word_tokens(source)
    | checks.number_word_tokens(prompt)
)
foreign = sorted(checks.number_tokens(cleaned) - allowed)
periksa = checks.run_periksa(text)
items = [
    {"name": "required_numbers", "pass": not missing, "detail": ", ".join(missing)},
    {"name": "citations_within_paper", "pass": citations_ok, "detail": ",".join(map(str, cites))},
    {"name": "required_sections", "pass": structure_ok, "detail": ""},
    {"name": "no_foreign_numbers", "pass": not foreign, "detail": ", ".join(foreign[:10])},
    {"name": "periksa_keras", "pass": periksa["keras"] == 0, "detail": f"keras={periksa['keras']}"},
]
print(json.dumps({"checks": items}, ensure_ascii=False))
