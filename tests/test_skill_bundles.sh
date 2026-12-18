#!/usr/bin/env bash
# Behaviour tests for scripts/build-skill-bundles.py. The clean tree must build,
# and a skill that points at another skill's directory must be refused.
set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
root="$here/.."
script="$root/scripts/build-skill-bundles.py"
probe="skills/writing/prose-edit/references/probe-crossref.md"
failures=0
checks=0

pass() { checks=$((checks + 1)); }
fail() {
  checks=$((checks + 1))
  failures=$((failures + 1))
  printf 'FAIL: %s\n' "$1" >&2
}
check() { if eval "$2"; then pass; else fail "$1"; fi; }

cleanup() { rm -f "$root/$probe"; }
trap cleanup EXIT

cd "$root"

# 1. The checked-in tree builds.
if python3 "$script" >/dev/null 2>&1; then
  pass
else
  fail "the current tree did not build"
fi

# 2. A reference into another skill is refused, and the message says which.
mkdir -p "$root/$(dirname "$probe")"
printf 'Read `distill/SKILL.md` before making cards.\n' >"$root/$probe"
stderr_file="$(mktemp)"
if python3 "$script" >/dev/null 2>"$stderr_file"; then
  fail "a cross-reference into another skill was accepted"
else
  pass
fi
if grep -q "distill" "$stderr_file" && grep -q "prose-edit" "$stderr_file"; then
  pass
else
  fail "the refusal did not name the skill and the target"
fi
rm -f "$stderr_file"

# 3. An internal reference is not a cross-reference.
printf 'Read `references/README.md` and `skills/bahasa-inti/SKILL.md`.\n' >"$root/$probe"
if python3 "$script" >/dev/null 2>&1; then
  pass
else
  fail "an internal path was refused as a cross-reference"
fi

printf 'bundle tests: %d checks, %d failed\n' "$checks" "$failures"
[ "$failures" -eq 0 ]
