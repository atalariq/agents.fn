#!/usr/bin/env bash
# Behaviour tests for the path check in scripts/check-skills.py. A reference
# into a skill must resolve; a repository- or vault-relative path must not be
# mistaken for one.
set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
root="$here/.."
probe="skills/writing/prose-edit/references/probe-paths.md"
target="$root/skills/writing/prose-edit/SKILL.md"
backup="$(mktemp)"
failures=0
checks=0

pass() { checks=$((checks + 1)); }
fail() {
  checks=$((checks + 1))
  failures=$((failures + 1))
  printf 'FAIL: %s\n' "$1" >&2
}

cleanup() {
  cp "$backup" "$target"
  rm -f "$root/$probe" "$backup"
}
trap cleanup EXIT

cd "$root"
cp "$target" "$backup"

# 1. The checked-in tree passes.
if python3 scripts/check-skills.py >/dev/null 2>&1; then pass; else fail "the current tree failed the check"; fi

# 2. A broken Markdown link is reported and named.
printf '\n[gone](references/not-here.md)\n' >>"$target"
stderr_file="$(mktemp)"
if python3 scripts/check-skills.py >/dev/null 2>"$stderr_file"; then
  fail "a broken Markdown link was accepted"
else
  pass
fi
if grep -q "not-here.md" "$stderr_file"; then pass; else fail "the broken link was not named"; fi
cp "$backup" "$target"

# 3. A broken path into references/ is reported.
printf '\nRun `references/also-gone.md` first.\n' >>"$target"
if python3 scripts/check-skills.py >/dev/null 2>&1; then
  fail "a broken references/ path was accepted"
else
  pass
fi
cp "$backup" "$target"

# 4. Repository- and vault-relative paths are left alone.
printf '\nSee `docs/how-to.md` and `AGENTS.md`.\n' >>"$target"
if python3 scripts/check-skills.py >/dev/null 2>&1; then
  pass
else
  fail "a repository-relative path was rejected"
fi

# 5. A path that resolves is accepted.
mkdir -p "$(dirname "$root/$probe")"
printf 'probe\n' >"$root/$probe"
printf '\nRun `references/probe-paths.md` first.\n' >>"$target"
if python3 scripts/check-skills.py >/dev/null 2>&1; then
  pass
else
  fail "a resolving path was rejected"
fi

# 6. Block descriptions may contain a colon; plain continuations may not.
set_description() {
  cp "$backup" "$target"
  python3 - "$target" "$1" <<'PY'
from pathlib import Path
import sys

path = Path(sys.argv[1])
lines = path.read_text().splitlines(keepends=True)
index = next(i for i, line in enumerate(lines) if line.startswith("description:"))
lines[index] = f"description: {sys.argv[2]}\n  Rewrite text: preserve facts and the writer's voice.\n"
path.write_text("".join(lines))
PY
}
for style in '>' '|-'; do
  set_description "$style"
  if python3 scripts/check-skills.py >/dev/null 2>&1; then
    pass
  else
    fail "a valid $style description with a colon was rejected"
  fi
done
set_description 'Rewrite text'
if python3 scripts/check-skills.py >/dev/null 2>&1; then
  fail "a plain continuation containing a colon was accepted"
else
  pass
fi

rm -f "$stderr_file"
printf 'path tests: %d checks, %d failed\n' "$checks" "$failures"
[ "$failures" -eq 0 ]
