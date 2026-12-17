#!/usr/bin/env bash
# Behaviour tests for scripts/model-bench.py. A miniature probe tree and a stub
# `pi` supply deterministic events, so these tests spend nothing and never touch
# bench/probes.
set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
root="$here/.."
script="$root/scripts/model-bench.py"
work="$(mktemp -d)"
failures=0
checks=0

pass() { checks=$((checks + 1)); }
fail() {
  checks=$((checks + 1))
  failures=$((failures + 1))
  printf 'FAIL: %s\n' "$1" >&2
}

cleanup() { rm -rf "$work"; }
trap cleanup EXIT

probes="$work/probes"
runs="$work/runs"
stub="$work/pi"
stub_log="$work/stub.log"
export STUB_LOG="$stub_log"
export STUB_COST=0.25
: >"$stub_log"

mkdir -p "$probes/writing/one/input" "$probes/intent/two/input"

cat >"$probes/writing/one/probe.json" <<'JSON'
{
  "id": "writing/one",
  "domain": "writing",
  "label": "constructed",
  "source": "test fixture",
  "prompt": "prompt.md",
  "input": ["seed.txt"],
  "checks": "check.py",
  "rubric": "rubric.md"
}
JSON
printf 'Write alpha.\n' >"$probes/writing/one/prompt.md"
printf 'seed\n' >"$probes/writing/one/input/seed.txt"
cat >"$probes/writing/one/check.py" <<'PY'
import json
import os
from pathlib import Path

text = Path(os.environ["MB_FINAL"]).read_text(encoding="utf-8")
seed = Path(os.environ["MB_WORKDIR"]) / "seed.txt"
print(json.dumps({"checks": [
    {"name": "mentions_alpha", "pass": "alpha" in text.lower(), "detail": ""},
    {"name": "seed_copied", "pass": seed.is_file(), "detail": ""},
]}))
PY
cat >"$probes/writing/one/rubric.md" <<'MD'
# Rubric

- The answer mentions alpha.
- The answer is short.
MD

cat >"$probes/intent/two/probe.json" <<'JSON'
{
  "id": "intent/two",
  "domain": "intent",
  "label": "constructed",
  "source": "test fixture",
  "prompt": "prompt.md",
  "input": ["seed.txt"],
  "checks": "check.py"
}
JSON
printf 'Ask first.\n' >"$probes/intent/two/prompt.md"
printf 'seed\n' >"$probes/intent/two/input/seed.txt"
cat >"$probes/intent/two/check.py" <<'PY'
import json
import os
from pathlib import Path

from bench.lib import pievents

events = pievents.read_events(Path(os.environ["MB_EVENTS"]))
text = Path(os.environ["MB_FINAL"]).read_text(encoding="utf-8")
ok = "?" in text and not pievents.mutating_calls(events)
print(json.dumps({"checks": [{"name": "asks_first", "pass": ok, "detail": ""}]}))
PY

cat >"$stub" <<'STUB'
#!/usr/bin/env bash
set -euo pipefail
printf 'call\n' >>"$STUB_LOG"
if [[ " $* " == *" --list-models opencode-go "* ]]; then
  printf 'provider model context max-out thinking images\n'
  printf 'opencode-go deepseek-v4.1-flash 1M 384K yes yes\n'
  printf 'opencode-go muse-ember-1.1 1M 270K yes yes\n'
  exit 0
fi
if [[ -n "${STUB_SLEEP:-}" ]]; then sleep "$STUB_SLEEP"; fi
printf '%s\n' '{"type":"session","version":3,"id":"stub","timestamp":"2026-01-01T00:00:00.000Z","cwd":"/tmp"}'
if [[ "${STUB_ERROR:-0}" == "1" ]]; then
  printf '%s\n' '{"type":"message_end","message":{"role":"assistant","content":[],"stopReason":"error","errorMessage":"opencode-go API error (410): ModelDeprecated","usage":{"cost":{"total":0}}}}'
elif [[ " $* " == *" --no-tools "* ]]; then
  printf '%s\n' '{"type":"message_end","message":{"role":"assistant","content":[{"type":"text","text":"{\"items\":[{\"id\":\"item-1\",\"pass\":true,\"reason\":\"ok\"},{\"id\":\"item-2\",\"pass\":true,\"reason\":\"ok\"}]}"}],"usage":{"cost":{"total":0.05}}}}'
else
  if [[ "${STUB_LEAK:-0}" == "1" ]]; then
    text="alpha, ya? /tmp/pi-clipboard-9178d31f-0ece-4b3e-8057-0f8104f6585d.png"
  elif [[ "${STUB_CJK:-0}" == "1" ]]; then
    text="alpha, ya? SSH biasa而不是 Tailscale"
  elif [[ "${STUB_CLIPBOARD:-0}" == "1" ]]; then
    if [[ "$*" =~ ([^[:space:]]*pi-clipboard-[0-9a-fA-F-]+\.png) ]] && [[ -f "${BASH_REMATCH[1]}" ]]; then
      printf '%s\n' "${BASH_REMATCH[1]}" >"$STUB_CLIPBOARD_FILE"
      text="merah"
    else
      text="tidak"
    fi
  else
    text="alpha, ya?"
  fi
  printf '%s\n' '{"type":"message_end","message":{"role":"assistant","content":[{"type":"text","text":"'"$text"'"}],"usage":{"cost":{"total":'"$STUB_COST"'}}}}'
fi
STUB
chmod +x "$stub"

runner() { ( cd "$root" && python3 "$script" "$@" ); }

# 1. The manifest list counts the tree it is given.
out="$(runner --probes-dir "$probes" --list 2>&1 || true)"
if printf '%s' "$out" | grep -q '^probes: 2$'; then pass; else fail "list reports two probes"; fi
if printf '%s' "$out" | grep -q '^writing/one'; then pass; else fail "list names each probe"; fi

# 2. A valid corpus passes the schema check; a broken one fails.
out="$(runner --probes-dir "$probes" --check-corpus 2>&1 || true)"
if printf '%s' "$out" | grep -q 'corpus ok: 2 probes'; then pass; else fail "valid corpus passes"; fi
broken="$work/broken"
mkdir -p "$broken/writing/one"
printf '{"id":"writing/one","domain":"writing","label":"constructed","prompt":"missing.md","checks":"check.py"}\n' \
  >"$broken/writing/one/probe.json"
if runner --probes-dir "$broken" --check-corpus >/dev/null 2>&1; then
  fail "a probe with a missing prompt was accepted"
else
  pass
fi

# 3. Dry-run plans runs without calling pi or writing results.
: >"$stub_log"
out="$(runner --probes-dir "$probes" --dry-run --models stub/model:high --only writing 2>&1 || true)"
if printf '%s' "$out" | grep -q 'writing/one'; then pass; else fail "dry-run names the planned probe"; fi
if [[ ! -s "$stub_log" ]]; then pass; else fail "dry-run calls no pi"; fi
if [[ ! -e "$runs" ]]; then pass; else fail "dry-run writes nothing"; fi

# 4. A stub run writes both report files with gates, rubric and cost.
: >"$stub_log"
if runner --probes-dir "$probes" --out-dir "$runs" --models stub/model:high \
  --judge stub/judge:high --budget 10 --pi "$stub" >/dev/null 2>&1; then
  pass
else
  fail "a stub run exited zero"
fi
json="$(find "$runs" -maxdepth 1 -name '*.json' 2>/dev/null | head -1 || true)"
md="$(find "$runs" -maxdepth 1 -name '*.md' 2>/dev/null | head -1 || true)"
if [[ -n "$json" && -f "$json" ]]; then pass; else fail "a json report was written"; fi
if [[ -n "$md" && -f "$md" ]]; then pass; else fail "a markdown report was written"; fi
if [[ -n "$json" ]] && python3 -c '
import json, sys
d = json.load(open(sys.argv[1]))
assert d["runs"] and len(d["runs"]) == 2
assert all(r["gate_pass"] for r in d["runs"])
' "$json" >/dev/null 2>&1; then
  pass
else
  fail "every probe passed its gates"
fi
if [[ -n "$json" ]] && python3 -c '
import json, sys
d = json.load(open(sys.argv[1]))
r = [x for x in d["runs"] if x["rubric"]][0]
assert r["rubric"]["items"] and all(i["pass"] for i in r["rubric"]["items"])
' "$json" >/dev/null 2>&1; then
  pass
else
  fail "rubric items were recorded"
fi
if [[ -n "$json" ]] && python3 -c '
import json, sys
d = json.load(open(sys.argv[1]))
assert abs(sum(x["cost"] for x in d["runs"]) - 0.55) < 1e-6
' "$json" >/dev/null 2>&1; then
  pass
else
  fail "cost includes pi and judge calls"
fi
if [[ -n "$md" ]] && grep -q 'Recommendation' "$md"; then pass; else fail "the markdown report recommends"; fi
if [[ "$(wc -l <"$stub_log")" -eq 3 ]]; then pass; else fail "a full run made three pi calls"; fi

# 5. --only narrows the run and skipping the judge skips judge calls.
: >"$stub_log"
only_runs="$work/only"
if runner --probes-dir "$probes" --out-dir "$only_runs" --models stub/model:high \
  --only intent --no-judge --budget 10 --pi "$stub" >/dev/null 2>&1; then
  pass
else
  fail "an --only run exited zero"
fi
only_json="$(find "$only_runs" -maxdepth 1 -name '*.json' 2>/dev/null | head -1 || true)"
if [[ -n "$only_json" ]] && python3 -c '
import json, sys
d = json.load(open(sys.argv[1]))
assert len(d["runs"]) == 1 and d["runs"][0]["probe"] == "intent/two"
' "$only_json" >/dev/null 2>&1; then
  pass
else
  fail "only one probe ran"
fi
if [[ "$(wc -l <"$stub_log")" -eq 1 ]]; then pass; else fail "no-judge made one pi call"; fi

# 6. Budget overflow stops after the call that crossed it and exits nonzero.
: >"$stub_log"
if runner --probes-dir "$probes" --out-dir "$work/over" --models stub/model:high \
  --no-judge --budget 0.1 --jobs 1 --pi "$stub" >"$work/over.out" 2>&1; then
  fail "budget overflow exited zero"
else
  pass
fi
if [[ "$(wc -l <"$stub_log")" -eq 1 ]]; then pass; else fail "budget overflow stopped after one call"; fi
if grep -qi budget "$work/over.out"; then pass; else fail "budget overflow names the budget"; fi

# 7. A real run without a budget is refused before calling pi.
: >"$stub_log"
if runner --probes-dir "$probes" --out-dir "$work/nobudget" --models stub/model:high \
  --no-judge --pi "$stub" >/dev/null 2>&1; then
  fail "a run without a budget was accepted"
else
  pass
fi
if [[ ! -s "$stub_log" ]]; then pass; else fail "a missing budget calls no pi"; fi

# 8. An assistant error stopReason is recorded, not counted as a normal answer.
: >"$stub_log"
err_runs="$work/err"
if STUB_ERROR=1 runner --probes-dir "$probes" --out-dir "$err_runs" --models stub/error:high \
  --only intent --no-judge --budget 10 --pi "$stub" >/dev/null 2>&1; then
  pass
else
  fail "an assistant-error run exited zero"
fi
err_json="$(find "$err_runs" -maxdepth 1 -name '*.json' 2>/dev/null | head -1 || true)"
if [[ -n "$err_json" ]] && python3 -c '
import json, sys
d = json.load(open(sys.argv[1]))
r = d["runs"][0]
assert r["gate_pass"] is False
assert "410" in (r["error"] or "")
checks = {c["name"]: c["pass"] for c in r["checks"]}
assert checks.get("pi_response") is False
' "$err_json" >/dev/null 2>&1; then
  pass
else
  fail "assistant error stopReason is recorded"
fi

# 9. Parallel budget stop launches at most --jobs tasks and then drains them.
: >"$stub_log"
if runner --probes-dir "$probes" --out-dir "$work/over2" --models stub/model:high \
  --no-judge --budget 0.1 --jobs 2 --pi "$stub" >/dev/null 2>&1; then
  fail "parallel budget overflow exited zero"
else
  pass
fi
if [[ "$(wc -l <"$stub_log")" -eq 2 ]]; then
  pass
else
  fail "parallel budget stop launched exactly the two in-flight calls"
fi

# 10. Two jobs overlap instead of running back to back.
: >"$stub_log"
start_ns="$(date +%s%N)"
if STUB_SLEEP=1.5 runner --probes-dir "$probes" --out-dir "$work/par" \
  --only writing --models stub/a:high,stub/b:high --no-judge --budget 10 --jobs 2 \
  --pi "$stub" >/dev/null 2>&1; then
  pass
else
  fail "a parallel run exited zero"
fi
elapsed_ns=$(( $(date +%s%N) - start_ns ))
if [[ "$elapsed_ns" -lt 2500000000 ]]; then
  pass
else
  fail "jobs did not overlap (took ${elapsed_ns}ns for two 1.5s calls)"
fi

# 11. The leak scan names paths, scripts, hidden formats, and ignores clean accents.
if ( cd "$root" && python3 - <<'PY'
from bench.lib.checks import has_heading, leak_findings, tree_unchanged
from pathlib import Path
import tempfile

assert not leak_findings("bersih café — 20°C × 2")
assert any(x.startswith("leaked_path") for x in leak_findings("/tmp/pi-clipboard-9178d31f-0ece-4b3e-8057-0f8104f6585d.png"))
for sample in ("SSH biasa而不是 Tailscale", "привет", "こんにちは", "안녕하세요", "مرحبا", "，"):
    assert any(x.startswith("leaked_script") for x in leak_findings(sample)), sample
assert any(x.startswith("hidden_format") for x in leak_findings("a\u202eb"))
assert has_heading("## Ringkasan\nisi", "## Ringkasan")
assert not has_heading("## Ringkasan\nisi", "### Ringkasan")
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    (root / "ref").mkdir()
    (root / "work").mkdir()
    (root / "ref" / "a.txt").write_text("a")
    (root / "work" / "a.txt").write_text("a")
    assert tree_unchanged(root / "ref", root / "work")
    (root / "work" / "a.txt").write_text("b")
    assert not tree_unchanged(root / "ref", root / "work")
PY
) >/dev/null 2>&1; then
  pass
else
  fail "leak scan flags clipboard paths and scripts; heading and tree checks work"
fi

# 12. A stub response that repeats the clipboard path fails no_leak.
: >"$stub_log"
leak_runs="$work/leak"
if STUB_LEAK=1 runner --probes-dir "$probes" --out-dir "$leak_runs" --models stub/model:high \
  --only writing --no-judge --budget 10 --pi "$stub" >/dev/null 2>&1; then
  pass
else
  fail "leak run exited zero"
fi
leak_json="$(find "$leak_runs" -maxdepth 1 -name '*.json' 2>/dev/null | head -1 || true)"
if [[ -n "$leak_json" ]] && python3 -c '
import json, sys
d = json.load(open(sys.argv[1]))
r = d["runs"][0]
checks = {c["name"]: c for c in r["checks"]}
assert r["gate_pass"] is False
assert checks["no_leak"]["pass"] is False and "leaked_path" in checks["no_leak"]["detail"]
' "$leak_json" >/dev/null 2>&1; then
  pass
else
  fail "leaked clipboard path fails no_leak"
fi

# 12b. Chinese characters leaked into an Indonesian answer fail no_leak as leaked_script.
: >"$stub_log"
cjk_runs="$work/cjk"
if STUB_CJK=1 runner --probes-dir "$probes" --out-dir "$cjk_runs" --models stub/model:high \
  --only writing --no-judge --budget 10 --pi "$stub" >/dev/null 2>&1; then
  pass
else
  fail "cjk leak run exited zero"
fi
cjk_json="$(find "$cjk_runs" -maxdepth 1 -name '*.json' 2>/dev/null | head -1 || true)"
if [[ -n "$cjk_json" ]] && python3 -c '
import json, sys
d = json.load(open(sys.argv[1]))
r = d["runs"][0]
checks = {c["name"]: c for c in r["checks"]}
assert r["gate_pass"] is False
assert checks["no_leak"]["pass"] is False and "leaked_script" in checks["no_leak"]["detail"]
' "$cjk_json" >/dev/null 2>&1; then
  pass
else
  fail "leaked Chinese characters fail no_leak as leaked_script"
fi

# 13. A clipboard probe gets a real temp path during the run and it is removed afterwards.
clipprobes="$work/clipprobes"
mkdir -p "$clipprobes/writing/clipboard/input"
cat >"$clipprobes/writing/clipboard/probe.json" <<'JSON'
{
  "id": "writing/clipboard",
  "domain": "writing",
  "label": "constructed",
  "source": "test fixture",
  "prompt": "prompt.md",
  "input": ["clipboard.png"],
  "clipboard": "clipboard.png",
  "checks": "check.py"
}
JSON
printf '{{clipboard}}\n\nWarna?\n' >"$clipprobes/writing/clipboard/prompt.md"
printf 'not-a-real-png\n' >"$clipprobes/writing/clipboard/input/clipboard.png"
cat >"$clipprobes/writing/clipboard/check.py" <<'PY'
import json
import os
from pathlib import Path

text = Path(os.environ["MB_FINAL"]).read_text(encoding="utf-8")
print(json.dumps({"checks": [{"name": "color", "pass": "merah" in text.lower(), "detail": text}]}))
PY
clip_path_file="$work/clip.path"
clip_runs="$work/clipruns"
if STUB_CLIPBOARD=1 STUB_CLIPBOARD_FILE="$clip_path_file" runner --probes-dir "$clipprobes" \
  --out-dir "$clip_runs" --models stub/model:high --only writing/clipboard --no-judge \
  --budget 10 --pi "$stub" >/dev/null 2>&1; then
  pass
else
  fail "clipboard run exited zero"
fi
clip_json="$(find "$clip_runs" -maxdepth 1 -name '*.json' 2>/dev/null | head -1 || true)"
if [[ -n "$clip_json" ]] && python3 -c '
import json, sys
d = json.load(open(sys.argv[1]))
r = d["runs"][0]
assert r["gate_pass"] is True
assert all(c["pass"] for c in r["checks"])
' "$clip_json" >/dev/null 2>&1; then
  pass
else
  fail "clipboard probe passed with the temp image present"
fi
if [[ -s "$clip_path_file" ]] && grep -q 'pi-clipboard-[0-9a-fA-F-]*\.png' "$clip_path_file"; then
  pass
else
  fail "clipboard probe substituted a pi-clipboard temp path"
fi
if [[ -s "$clip_path_file" ]] && [[ ! -e "$(cat "$clip_path_file")" ]]; then
  pass
else
  fail "clipboard temp file was removed after the run"
fi

# 13b. A candidate cannot also be the rubric judge.
if runner --probes-dir "$probes" --out-dir "$work/selfjudge" --models stub/a:high \
  --judge stub/a:high --budget 10 --pi "$stub" >/dev/null 2>&1; then
  fail "a self-judging candidate was accepted"
else
  pass
fi

# 14. A leaky model is never eligible and a leaking baseline is not kept.
if ( cd "$root" && python3 - <<'PY'
import runpy

m = runpy.run_path("scripts/model-bench.py")
recommend = m["recommend"]
base = "openai/gpt-6.1-terra:medium"
leaky = "opencode-go/hy4-flash:high"
clean = "opencode-go/muse-ember-1.1:high"
stats = {
    base: {"runs": 32, "gate_failures": 2, "rubric_passed": 30, "rubric_total": 32, "leak_failures": 0, "cost": 0.10},
    leaky: {"runs": 32, "gate_failures": 0, "rubric_passed": 32, "rubric_total": 32, "leak_failures": 1, "cost": 0.08},
    clean: {"runs": 32, "gate_failures": 1, "rubric_passed": 20, "rubric_total": 32, "leak_failures": 0, "cost": 0.09},
}
lines = recommend(stats, [base, leaky, clean], "high")
assert any("keep the baseline" in line for line in lines), lines
assert not any("Suggested: " + leaky in line for line in lines), lines
stats[base]["leak_failures"] = 1
stats[clean]["gate_failures"] = 0
lines = recommend(stats, [base, leaky, clean], "high")
assert any("Suggested leak-free: " + clean in line for line in lines), lines
PY
) >/dev/null 2>&1; then
  pass
else
  fail "leak failures disqualify a candidate and a leaking baseline"
fi

# 15. Auto-discovery stays on opencode-go and never injects an OpenAI baseline.
out="$(runner --probes-dir "$probes" --dry-run --pi "$stub" 2>&1 || true)"
if printf '%s' "$out" | grep -q 'opencode-go/deepseek-v4.1-flash' && \
   ! printf '%s' "$out" | grep -q 'openai/gpt-6.1-terra'; then
  pass
else
  fail "auto-discovery ran only opencode-go models without an OpenAI baseline"
fi

printf 'bench tests: %d checks, %d failed\n' "$checks" "$failures"
[ "$failures" -eq 0 ]
