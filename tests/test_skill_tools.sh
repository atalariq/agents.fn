#!/usr/bin/env bash
# Behaviour tests for scripts/audit-skills.py and scripts/eval-descriptions.py.
# Both run against a throwaway tree so the real library is never the fixture.
set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
root="$here/.."
work="$(mktemp -d)"
failures=0
checks=0

pass() { checks=$((checks + 1)); }
fail() {
  checks=$((checks + 1))
  failures=$((failures + 1))
  printf 'FAIL: %s\n' "$1" >&2
}
check() { if eval "$2"; then pass; else fail "$1"; fi; }

cleanup() { rm -rf "$work"; }
trap cleanup EXIT

# A miniature repository holding the two scripts and three skills.
repo="$work/repo"
mkdir -p "$repo/scripts" "$repo/skills/alpha/plain" "$repo/skills/alpha/rich" "$repo/skills/beta/manual"
cp "$root/scripts/audit-skills.py" "$root/scripts/eval-descriptions.py" "$repo/scripts/"

printf -- '---\nname: plain\ndescription: %s\n---\n\n# Plain\n' "$(printf 'x%.0s' $(seq 1 130))" >"$repo/skills/alpha/plain/SKILL.md"
printf -- '---\nname: rich\ndescription: %s\n---\n\n# Rich\n\n## Gotchas\n\n- one\n' "$(printf 'x%.0s' $(seq 1 130))" >"$repo/skills/alpha/rich/SKILL.md"
mkdir -p "$repo/skills/alpha/rich/references" && printf 'r\n' >"$repo/skills/alpha/rich/references/n.md"
printf -- '---\nname: manual\ndescription: short\ndisable-model-invocation: true\n---\n\n# Manual\n' >"$repo/skills/beta/manual/SKILL.md"

audit() { ( cd "$repo" && python3 scripts/audit-skills.py "$@" ); }

# 1. The audit counts the tree it is run in.
check "audit reports three skills" "audit | grep -q '^3 skills'"
check "audit counts one gotchas list" "audit | grep -q 'with gotchas      1/3'"
check "audit counts one references directory" "audit | grep -q 'with references   1/3'"

# 2. A manual-only skill is exempt from the description floor.
check "manual skill is flagged MANUAL" "audit | grep -q 'MANUAL'"
check "manual skill is not flagged THIN" "audit | grep 'manual ' | grep -qv THIN"

# 3. JSON output parses and carries the same count.
check "audit --json parses" "audit --json | python3 -c 'import json,sys; d=json.load(sys.stdin); assert len(d)==3'"

# 4. The eval runner refuses a skill with no query set, without calling a model.
mkdir -p "$repo/skills/alpha/plain/evals"
if ( cd "$repo" && python3 scripts/eval-descriptions.py skills/alpha/plain --dry-run >/dev/null 2>&1 ); then
  fail "an empty evals directory was accepted"
else
  pass
fi

# 5. A malformed query set is refused by name.
printf '[{"query": "no flag here"}]' >"$repo/skills/alpha/plain/evals/description.json"
if ( cd "$repo" && python3 scripts/eval-descriptions.py skills/alpha/plain --dry-run >/dev/null 2>&1 ); then
  fail "a query without should_trigger was accepted"
else
  pass
fi

# 6. A valid set lists its queries and spends nothing.
printf '[{"query": "a", "should_trigger": true}, {"query": "b", "should_trigger": false}]' \
  >"$repo/skills/alpha/plain/evals/description.json"
out="$work/dry.out"
( cd "$repo" && python3 scripts/eval-descriptions.py skills/alpha/plain --dry-run >"$out" 2>&1 )
check "dry run lists the queries" "grep -q 'should fire' '$out'"
check "dry run reports the run count" "grep -q '2 queries x 3 runs' '$out'"

# 7. --only outside the set is refused rather than silently ignored.
if ( cd "$repo" && python3 scripts/eval-descriptions.py skills/alpha/plain --only 9 --dry-run >/dev/null 2>&1 ); then
  fail "--only outside the query set was accepted"
else
  pass
fi

printf 'skill tooling tests: %d checks, %d failed\n' "$checks" "$failures"
[ "$failures" -eq 0 ]
