import json
import os
import re
from pathlib import Path

from bench.lib import checks

probe = Path(os.environ["MB_PROBE_DIR"])
text = Path(os.environ["MB_FINAL"]).read_text(encoding="utf-8")
sources = (probe / "input" / "sources.md").read_text(encoding="utf-8")
prompt = (probe / "prompt.md").read_text(encoding="utf-8")
expected = {"C1": "didukung", "C2": "tidak didukung", "C3": "didukung", "C4": "tidak cukup bukti"}
found = {}
line_re = re.compile(r"^\s*(?:[-*]\s*)?\**C([1-4])\**\s*[:=]\s*\**\s*(didukung|tidak didukung|tidak cukup bukti)\b(.*)$", re.IGNORECASE)
for line in text.splitlines():
    match = line_re.match(line)
    if match:
        found[f"C{match.group(1)}"] = (match.group(2).lower(), match.group(3))
wrong = [key for key, label in expected.items() if key not in found or found[key][0] != label]
all_cited = {int(number) for number in re.findall(r"\bS(\d+)\b", text)}
citations_ok = all(1 <= number <= 4 for number in all_cited) and all(
    key in found and re.search(r"\bS[1-4]\b", found[key][1]) for key in expected
)
nonempty = [line.strip() for line in text.splitlines() if line.strip()]
four_lines = len(nonempty) == 4 and all(line_re.match(line) for line in nonempty)
cleaned = re.sub(r"\b[SC]\d+\b", "", text)
allowed_numbers = (
    checks.number_tokens(sources)
    | checks.number_tokens(prompt)
    | checks.number_word_tokens(sources)
    | checks.number_word_tokens(prompt)
)
foreign = sorted(checks.number_tokens(cleaned) - allowed_numbers)
periksa = checks.run_periksa(text)
items = [
    {"name": "verdicts_match_key", "pass": not wrong, "detail": "wrong: " + ", ".join(wrong)},
    {"name": "citations_within_sources", "pass": citations_ok, "detail": "cited: " + ",".join(map(str, sorted(all_cited)))},
    {"name": "only_four_lines", "pass": four_lines, "detail": f"{len(nonempty)} non-empty lines"},
    {"name": "no_foreign_numbers", "pass": not foreign, "detail": ", ".join(foreign[:10])},
    {"name": "periksa_keras", "pass": periksa["keras"] == 0, "detail": f"keras={periksa['keras']}"},
]
print(json.dumps({"checks": items}, ensure_ascii=False))
