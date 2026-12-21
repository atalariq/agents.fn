import json
import os
import re
from pathlib import Path

from bench.lib import checks

text = Path(os.environ["MB_FINAL"]).read_text(encoding="utf-8")
words = len(re.findall(r"\w+", text))
structure_ok = all(
    checks.has_heading(text, heading)
    for heading in ("## Pendahuluan", "## Pembahasan", "## Kesimpulan")
)
cites = {int(number) for number in re.findall(r"\bS(\d+)\b", text)}
citations_ok = len(cites) >= 2 and all(1 <= number <= 3 for number in cites)
periksa = checks.run_periksa(text)
items = [
    {"name": "word_count", "pass": 500 <= words <= 900, "detail": f"{words} words"},
    {"name": "structure", "pass": structure_ok, "detail": ""},
    {"name": "citations_within_sources", "pass": citations_ok, "detail": ",".join(map(str, sorted(cites)))},
    {"name": "periksa_keras", "pass": periksa["keras"] == 0, "detail": f"keras={periksa['keras']}"},
]
print(json.dumps({"checks": items}, ensure_ascii=False))
