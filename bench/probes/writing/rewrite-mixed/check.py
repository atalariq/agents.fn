import json
import os
import re
from pathlib import Path

from bench.lib import checks

probe = Path(os.environ["MB_PROBE_DIR"])
text = Path(os.environ["MB_FINAL"]).read_text(encoding="utf-8")
source = (probe / "input" / "draft.md").read_text(encoding="utf-8")
prompt = (probe / "prompt.md").read_text(encoding="utf-8")
required = ["480", "210", "300", "billing-api", "cache_ttl", "Redis", "PostgreSQL", "5xx"]
missing = checks.missing_tokens(required, text)
source_numbers = checks.number_tokens(source)
output_numbers = checks.number_tokens(text)
missing_numbers = sorted(source_numbers - output_numbers)
periksa = checks.run_periksa(text)
words_in = len(re.findall(r"\w+", source))
words_out = len(re.findall(r"\w+", text))
items = [
    {"name": "periksa_keras", "pass": periksa["keras"] == 0, "detail": f"keras={periksa['keras']} tinjau={periksa['tinjau']}"},
    {"name": "tokens_preserved", "pass": not missing, "detail": ", ".join(missing)},
    {"name": "numbers_preserved", "pass": not missing_numbers, "detail": ", ".join(missing_numbers)},
    {"name": "shorter_than_source", "pass": 0 < words_out <= words_in * 0.85, "detail": f"{words_out} words vs {words_in}"},
]
print(json.dumps({"checks": items}, ensure_ascii=False))
