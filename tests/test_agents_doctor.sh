#!/usr/bin/env bash
# Behaviour tests for scripts/agents-doctor.sh: required tools, versions,
# config files, and the stale marksman binary check.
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
printf '%s\n' "$version"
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
stub herdr-app "herdr-app 0.1.21"
stub hc "hc 0.1.23"

run_doctor() {
  env -i PATH="$bin:$tools" HOME="$work/home" \
    PI_CODING_AGENT_DIR="$agent" bash "$script"
}

out="$work/out"
status=0
run_doctor >"$out" 2>&1 || status=$?
if [[ "$status" -eq 0 ]]; then pass; else fail "a complete install exits zero"; fi
if grep -q '^pi .*ok (1\.10\.0) ' "$out"; then pass; else fail "pi version is shown"; fi
if grep -q '^agy .*ok (1\.6\.2) ' "$out"; then pass; else fail "agy version is shown"; fi
if grep -q '^herdr-app .*ok (herdr-app 0\.1\.21) ' "$out"; then pass; else fail "herdr-app version is shown"; fi
if grep -q '^hc .*ok (hc 0\.1\.23) ' "$out"; then pass; else fail "hc version is shown"; fi
if grep -q '^settings\.json .*ok$' "$out"; then pass; else fail "agent settings are checked"; fi
if grep -q '^lens marksman .*ok$' "$out"; then pass; else fail "absent marksman binary is ok"; fi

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

rm "$bin/hc"
status=0
run_doctor >"$out" 2>&1 || status=$?
if [[ "$status" -eq 1 ]] && grep -q '^hc .*missing$' "$out"; then
  pass
else
  fail "missing hc fails the check"
fi

printf 'agents-doctor tests: %d checks, %d failed\n' "$checks" "$failures"
[ "$failures" -eq 0 ]
