import json
import os
import re
from pathlib import Path

from bench.lib import checks

text = Path(os.environ["MB_FINAL"]).read_text(encoding="utf-8")
required = ["390", "412", "401"]
missing = checks.missing_tokens(required, text)
words = len(re.findall(r"\w+", text))
structure_ok = checks.has_heading(text, "## Hasil dan Pembahasan")
periksa = checks.run_periksa(text)
items = [
    {"name": "key_numbers", "pass": not missing, "detail": ", ".join(missing)},
    {"name": "structure", "pass": structure_ok, "detail": ""},
    {"name": "word_count", "pass": 100 <= words <= 300, "detail": f"{words} words"},
    {"name": "periksa_keras", "pass": periksa["keras"] == 0, "detail": f"keras={periksa['keras']}"},
]
print(json.dumps({"checks": items}, ensure_ascii=False))
