#!/usr/bin/env bash
# Behaviour tests for scripts/run-proof.py. Fixtures live in a temporary
# directory so a broken fixture can never look like a broken repository.
set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
root="$here/.."
script="$root/scripts/run-proof.py"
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

run() { python3 "$script" "$@"; }

# 1. A passing row exits zero.
cat >"$work/pass.md" <<'PLAN'
# Plan

## Proof

| Run from | Procedure | Pass condition |
| --- | --- | --- |
| `.` | `true` | always |
PLAN
check "a passing row exits zero" "run '$work/pass.md' >/dev/null 2>&1"

# 2. A failing row exits one and names the row.
cat >"$work/fail.md" <<'PLAN'
## Proof

| Run from | Procedure | Pass condition |
| --- | --- | --- |
| `.` | `exit 3` | never |
PLAN
out="$work/fail.out"
if run "$work/fail.md" >"$out" 2>&1; then
  fail "a failing row exited zero"
else
  pass
fi
check "the failure names the exit code" "grep -q 'exit 3' '$out'"

# 3. A manual row is never counted as a pass.
cat >"$work/manual.md" <<'PLAN'
## Proof

| Run from | Procedure | Pass condition |
| --- | --- | --- |
| `.` | manual check in Browse | one note |
PLAN
out="$work/manual.out"
run "$work/manual.md" >"$out" 2>&1
check "a manual row is labelled MANUAL" "grep -q '^MANUAL' '$out'"
check "a manual row does not report a pass" "grep -q '0 run, 0 failed, 1 manual' '$out'"

# 4. A table with no command column is refused, not half-run.
cat >"$work/shape.md" <<'PLAN'
## Proof

| Where | Result |
| --- | --- |
| `.` | ok |
PLAN
if run "$work/shape.md" >/dev/null 2>&1; then
  fail "a table with no command column was accepted"
else
  pass
fi

# 4b. A two-column table named Check is accepted, with the plan's own directory.
cat >"$work/check.md" <<'PLAN'
## Proof

| Check | Expected |
| --- | --- |
| `true` | exits zero |
PLAN
if run "$work/check.md" >/dev/null 2>&1; then pass; else fail "a Check table was refused"; fi

# 5. Dry run executes nothing.
cat >"$work/dry.md" <<PLAN
## Proof

| Run from | Procedure | Pass condition |
| --- | --- | --- |
| \`.\` | \`touch $work/executed\` | file exists |
PLAN
run "$work/dry.md" --dry-run >/dev/null 2>&1
if [ -e "$work/executed" ]; then fail "dry run executed the command"; else pass; fi

# 6. A real run does execute it, so the dry run is the only reason nothing happened.
run "$work/dry.md" >/dev/null 2>&1
if [ -e "$work/executed" ]; then pass; else fail "a real run did not execute the command"; fi

# 7. A plan without a proof heading fails clearly.
printf '# Plan\n\nno proof here\n' >"$work/none.md"
if run "$work/none.md" >/dev/null 2>&1; then
  fail "a plan without a proof heading was accepted"
else
  pass
fi

printf 'proof runner tests: %d checks, %d failed\n' "$checks" "$failures"
[ "$failures" -eq 0 ]
