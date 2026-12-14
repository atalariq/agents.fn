#!/usr/bin/env bash
set -euo pipefail

pi_bin="$1"
runtime_bin="$2"
test_dir="$(mktemp -d)"
trap 'rm -rf -- "$test_dir"' EXIT

"$runtime_bin" --version | grep -Fqx '1.10.0'

home="$test_dir/home"
state="$test_dir/state"
mkdir -p "$home/.pi/agent"
printf 'owner settings sentinel\n' >"$home/.pi/agent/settings.json"
printf 'owner auth sentinel\n' >"$home/.pi/agent/auth.json"

run_pi() {
  HOME="$home" XDG_STATE_HOME="$state" "$pi_bin" "$@"
}

run_pi --version | grep -Fqx '1.10.0'
test "$(cat "$home/.pi/agent/settings.json")" = 'owner settings sentinel'
test "$(cat "$home/.pi/agent/auth.json")" = 'owner auth sentinel'

agent="$state/pi/standalone/agent"
test -f "$agent/AGENTS.md"
test -f "$agent/starline.json"
test -f "$agent/extensions/subagent/config.json"
test -f "$agent/extensions/rtk.ts"
test ! -e "$agent/auth.json"
test "$(find "$agent/agents" -maxdepth 1 -name '*.md' | wc -l)" -eq 5
test -f "$agent/agents/researcher.md"
test -f "$agent/agents/tester.md"
test "$(find "$agent/skills" -mindepth 2 -maxdepth 2 -name SKILL.md | wc -l)" -gt 20

python3 - "$agent" <<'PY'
import json, pathlib, sys
agent = pathlib.Path(sys.argv[1])
settings = json.loads((agent / "settings.json").read_text())
assert settings["compaction"]["enabled"] is True
assert settings["subagents"]["disableBuiltins"] is True
assert "agentOverrides" not in settings["subagents"]
packages = "\n".join(settings["packages"])
for retired in ("model-router", "pi-freeflow", "pi-codegraph", "pi-rtk-optimizer",
                "pi-progress", "pi-inline", "pi-caffeinate", "speak-like-you-eat"):
    assert retired not in packages, retired
assert "pi-starline@" in packages
assert "pi-analytics@" in packages
limits = json.loads((agent / "extensions/subagent/config.json").read_text())
assert limits["globalConcurrencyLimit"] == 3
assert limits["maxSubagentSpawnsPerRun"] == 8
assert limits["maxSubagentSpawnsPerSession"] == 24
PY

printf '{"edited":true}\n' >"$agent/settings.json"
run_pi --version >/dev/null
test "$(cat "$agent/settings.json")" = '{"edited":true}'

explicit="$test_dir/explicit"
HOME="$home" XDG_STATE_HOME="$test_dir/explicit-state" "$pi_bin" --agent-dir "$explicit" --version >/dev/null
test ! -e "$test_dir/explicit-state/pi/standalone/agent/settings.json"

printf 'Pi profile checks passed.\n'
