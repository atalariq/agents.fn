#!/usr/bin/env bash
# Behaviour tests for scripts/agents-doctor.sh: modular default mode,
# --strict full-suite mode, --harness selection, optional xmsg/rex reporting,
# Pi config checks, and the stale marksman binary check.
set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
root="$here/.."
script="$root/scripts/agents-doctor.sh"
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

bin="$work/bin"
tools="$work/tools"
agent="$work/agent"
mkdir -p "$bin" "$tools" "$agent" "$work/home"
ln -s "$(command -v bash)" "$tools/bash"
ln -s "$(command -v head)" "$tools/head"
printf '{"ok":true}\n' >"$agent/settings.json"
printf '# Agents\n' >"$agent/AGENTS.md"

stub() {
  local name="$1" version="$2"
  cat >"$bin/$name" <<SH
#!/usr/bin/env bash
if [ "\${1:-}" = "--version" ] || [ "\${1:-}" = "version" ]; then
  printf '%s\n' "$version"
  exit 0
fi
exit 1
SH
  chmod +x "$bin/$name"
}

stub pi "1.10.0"
stub opencode "opencode v2.5.0"
stub codex "codex-cli 0.174.0"
stub claude "2.1.337 (Claude Code)"
stub agy "1.6.2"
stub aven "aven 0.1.56"
stub rtk "rtk 1.3.0"
stub codegraph "1.6.7"
stub agent-browser "agent-browser 0.41.1"
stub anymd "anymd 8.5.19"
stub xmsg "xmsg 0.1.0"
cat >"$bin/rex" <<'SH'
#!/usr/bin/env bash
if [ "${1:-}" = "version" ]; then
  printf 'rex 1.0.1\n'
  exit 0
fi
printf 'Error: unknown flag: %s\n' "${1:-}" >&2
exit 1
SH
chmod +x "$bin/rex"

run_doctor() {
  env -i PATH="$bin:$tools" HOME="$work/home" \
    PI_CODING_AGENT_DIR="$agent" bash "$script" "$@"
}

out="$work/out"
status=0
run_doctor >"$out" 2>&1 || status=$?
if [[ "$status" -eq 0 ]]; then pass; else fail "a complete install exits zero"; fi
if grep -q '^pi .*ok (1\.10\.0) ' "$out"; then pass; else fail "pi version is shown"; fi
if grep -q '^agy .*ok (1\.6\.2) ' "$out"; then pass; else fail "agy version is shown"; fi
if grep -q '^xmsg .*ok (xmsg 0\.1\.0) ' "$out"; then pass; else fail "xmsg version is shown"; fi
if grep -q '^rex .*ok (rex 1\.0\.1) ' "$out"; then pass; else fail "rex version uses subcommand"; fi
if grep -q '^settings\.json .*ok$' "$out"; then pass; else fail "agent settings are checked"; fi
if grep -q '^lens marksman .*ok$' "$out"; then pass; else fail "absent marksman binary is ok"; fi

status=0
run_doctor --strict >"$out" 2>&1 || status=$?
if [[ "$status" -eq 0 ]]; then pass; else fail "--strict passes on a complete install"; fi

mkdir -p "$work/home/.pi-lens/bin"
printf 'stale\n' >"$work/home/.pi-lens/bin/marksman"
status=0
run_doctor >"$out" 2>&1 || status=$?
if [[ "$status" -eq 1 ]] && grep -q '^lens marksman .*managed binary present' "$out"; then
  pass
else
  fail "stale marksman binary fails the check"
fi
rm "$work/home/.pi-lens/bin/marksman"

rm "$bin/agy" "$bin/xmsg" "$bin/rex"
status=0
run_doctor >"$out" 2>&1 || status=$?
if [[ "$status" -eq 0 ]] && grep -q '^agy .*not installed (optional)$' "$out" \
  && grep -q '^xmsg .*not installed (optional)$' "$out" \
  && grep -q '^rex .*not installed (optional)$' "$out"; then
  pass
else
  fail "modular default mode passes with absent agy/xmsg/rex"
fi

status=0
run_doctor --strict >"$out" 2>&1 || status=$?
if [[ "$status" -eq 1 ]] && grep -q '^agy .*missing$' "$out"; then
  pass
else
  fail "--strict fails when agy is missing"
fi

status=0
run_doctor --harness codex >"$out" 2>&1 || status=$?
if [[ "$status" -eq 0 ]]; then pass; else fail "--harness codex passes when codex is present"; fi

status=0
run_doctor --harness agy >"$out" 2>&1 || status=$?
if [[ "$status" -eq 1 ]] && grep -q '^agy .*missing$' "$out"; then
  pass
else
  fail "--harness agy fails when agy is missing"
fi

# Standalone single-harness install (codex only, no pi, no pi config dir)
solo="$work/solo"
mkdir -p "$solo"
cp "$bin/codex" "$solo/codex"
status=0
env -i PATH="$solo:$tools" HOME="$work/home" \
  PI_CODING_AGENT_DIR="$work/nonexistent-pi" bash "$script" >"$out" 2>&1 || status=$?
if [[ "$status" -eq 0 ]] && ! grep -q '^settings\.json' "$out"; then
  pass
else
  fail "single standalone harness passes without pi config"
fi

# Zero harnesses installed must fail
empty="$work/empty"
mkdir -p "$empty"
status=0
env -i PATH="$empty:$tools" HOME="$work/home" bash "$script" >"$out" 2>&1 || status=$?
if [[ "$status" -eq 1 ]] && grep -q '^harnesses .*none installed$' "$out"; then
  pass
else
  fail "zero installed harnesses fails"
fi

# Installed pi missing settings.json must fail
rm "$agent/settings.json"
status=0
run_doctor >"$out" 2>&1 || status=$?
if [[ "$status" -eq 1 ]] && grep -q '^settings\.json .*missing$' "$out"; then
  pass
else
  fail "installed pi missing settings.json fails"
fi

printf 'agents-doctor tests: %d checks, %d failed\n' "$checks" "$failures"
[ "$failures" -eq 0 ]
