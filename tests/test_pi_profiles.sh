#!/usr/bin/env bash
set -euo pipefail

pi_bin="$1"
runtime_bin="$2"
test_dir="$(mktemp -d)"
trap 'rm -rf -- "$test_dir"' EXIT

runtime_version="$("$runtime_bin" --version)"
test -n "$runtime_version"

home="$test_dir/home"
state="$test_dir/state"
mkdir -p "$home/.pi/agent"
printf 'owner settings sentinel\n' >"$home/.pi/agent/settings.json"
printf 'owner auth sentinel\n' >"$home/.pi/agent/auth.json"

run_pi() {
  HOME="$home" XDG_STATE_HOME="$state" "$pi_bin" "$@"
}

run_pi --version | grep -Fqx "$runtime_version"
test "$(cat "$home/.pi/agent/settings.json")" = 'owner settings sentinel'
test "$(cat "$home/.pi/agent/auth.json")" = 'owner auth sentinel'

agent="$state/pi/standalone/agent"
test -f "$agent/AGENTS.md"
test -f "$agent/pi-fff.json"
test -f "$agent/extensions/subagent/config.json"
test -f "$agent/extensions/rtk.ts"
test ! -e "$agent/auth.json"
test "$(find "$agent/agents" -maxdepth 1 -name '*.md' | wc -l)" -eq 5
test -f "$agent/agents/researcher.md"
test -f "$agent/agents/tester.md"
test "$(find "$agent/skills" -mindepth 2 -maxdepth 2 -name SKILL.md | wc -l)" -gt 20

python3 - "$agent" <<'PY'
import json, pathlib, re, sys
agent = pathlib.Path(sys.argv[1])
settings = json.loads((agent / "settings.json").read_text())
assert settings["compaction"]["enabled"] is True
assert settings["subagents"]["disableBuiltins"] is True
assert "agentOverrides" not in settings["subagents"]
pin = re.compile(r"npm:(?:@[^/]+/)?[^@]+@[0-9]+\.[0-9]+\.[0-9]+(?:[-+][0-9A-Za-z.-]+)?$")
assert settings["packages"]
for package in settings["packages"]:
    assert pin.fullmatch(package), f"package is not pinned to an exact npm version: {package}"
limits = json.loads((agent / "extensions/subagent/config.json").read_text())
assert limits["globalConcurrencyLimit"] == 3
assert limits["maxSubagentSpawnsPerRun"] == 8
assert limits["maxSubagentSpawnsPerSession"] == 24
PY

printf '{"edited":true}\n' >"$agent/settings.json"
run_pi --version >/dev/null
test "$(cat "$agent/settings.json")" = '{"edited":true}'

# An existing standalone profile from the retired loadout migrates packages only.
python3 - "$agent/settings.json" <<'PY2'
import json, pathlib, sys
path = pathlib.Path(sys.argv[1])
path.write_text(json.dumps({
  "packages": [
    "npm:pi-warden@2.21.4", "npm:pi-tasklist@0.2.8", "npm:@gotgenes/pi-session-tools@1.0.0",
    "npm:pi-custom@1.0.0", "npm:pi-warden-extra@1.0.0", "npm:@custom/pi-tasklist@1.0.0",
    "./plugins/pi-warden"
  ],
  "extensionChangelogVersions": {
    "npm:pi-custom@1.0.0": "1.0.0",
    "npm:pi-warden@2.21.4": "2.21.4",
    "npm:pi-warden-extra@1.0.0": "1.0.0",
    "old": "1.0.0",
  },
  "custom": "keep-me",
}, indent=2) + "\n")
PY2
run_pi --version >/dev/null
python3 - "$agent/settings.json" <<'PY3'
import json, pathlib, sys
settings = json.loads(pathlib.Path(sys.argv[1]).read_text())
assert settings["custom"] == "keep-me"
assert "npm:@ff-labs/pi-fff@0.12.1" in settings["packages"]
assert "npm:pi-custom@1.0.0" in settings["packages"]
assert "npm:pi-warden-extra@1.0.0" in settings["packages"]
assert "npm:@custom/pi-tasklist@1.0.0" in settings["packages"]
assert "./plugins/pi-warden" in settings["packages"]
assert "npm:pi-warden@2.21.4" not in settings["packages"]
assert "npm:pi-tasklist@0.2.8" not in settings["packages"]
assert "npm:@gotgenes/pi-session-tools@1.0.0" not in settings["packages"]
assert settings["extensionChangelogVersions"]["npm:pi-warden-extra@1.0.0"] == "1.0.0"
assert settings["extensionChangelogVersions"]["npm:pi-custom@1.0.0"] == "1.0.0"
assert "npm:pi-warden@2.21.4" not in settings["extensionChangelogVersions"]
assert "old" in settings["extensionChangelogVersions"]
PY3

explicit="$test_dir/explicit"
HOME="$home" XDG_STATE_HOME="$test_dir/explicit-state" "$pi_bin" --agent-dir "$explicit" --version >/dev/null
test ! -e "$test_dir/explicit-state/pi/standalone/agent/settings.json"

printf 'Pi profile checks passed.\n'
