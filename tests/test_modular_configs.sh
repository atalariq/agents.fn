#!/usr/bin/env bash
# Contract tests for modular harness configs and graceful hook degradation:
# - Base harness configs must parse cleanly and never hardcode xmsg.
# - Optional xmsg overlays/plugins must parse cleanly.
# - Every configured shell hook must exit 0 with an empty PATH (no xmsg/rex).
set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
root="$here/.."
failures=0
checks=0

pass() { checks=$((checks + 1)); }
fail() {
  checks=$((checks + 1))
  failures=$((failures + 1))
  printf 'FAIL: %s\n' "$1" >&2
}

# 1. Base standalone configs must not mention xmsg
for file in \
  "$root/config/claude/mcp.json" \
  "$root/config/codex/settings.toml" \
  "$root/config/opencode/opencode.jsonc" \
  "$root/config/agy/mcp_config.json"; do
  if [ -f "$file" ] && ! grep -qi 'xmsg' "$file"; then
    pass
  else
    fail "base config must exist and not reference xmsg: $file"
  fi
done

# 2. Validate JSON/TOML structure of base + modular overlays
if python3 - "$root" <<'PY'
import json
import sys
import tomllib
from pathlib import Path

root = Path(sys.argv[1])

json_files = [
    root / "config/agy/mcp_config.json",
    root / "config/agy/plugins/xmsg/plugin.json",
    root / "config/agy/plugins/xmsg/hooks.json",
    root / "config/agy/plugins/xmsg/mcp_config.json",
    root / "config/claude/settings.json",
    root / "config/claude/mcp.json",
    root / "config/claude/mcp-xmsg.json",
    root / "config/codex/hooks.json",
    root / "config/opencode/opencode.jsonc",
    root / "config/opencode/mcp-xmsg.json",
]
for path in json_files:
    data = json.loads(path.read_text(encoding="utf-8"))
    assert isinstance(data, dict), f"{path} is not a JSON object"

# Validate xmsg overlay schemas
assert json.loads((root / "config/agy/plugins/xmsg/plugin.json").read_text())["name"] == "xmsg"
assert "xmsg" in json.loads((root / "config/agy/plugins/xmsg/mcp_config.json").read_text())["mcpServers"]
assert "xmsg" in json.loads((root / "config/claude/mcp-xmsg.json").read_text())["mcpServers"]
assert "xmsg" in json.loads((root / "config/opencode/mcp-xmsg.json").read_text())["mcp"]["servers"]

# Validate TOML base + overlay
base_toml = tomllib.loads((root / "config/codex/settings.toml").read_text(encoding="utf-8"))
assert "xmsg" not in base_toml.get("mcp_servers", {})
merged_toml = tomllib.loads(
    (root / "config/codex/settings.toml").read_text(encoding="utf-8")
    + "\n"
    + (root / "config/codex/xmsg.toml").read_text(encoding="utf-8")
)
assert merged_toml["mcp_servers"]["xmsg"]["command"] == "xmsg"
assert merged_toml["mcp_servers"]["xmsg"]["args"] == ["mcp"]
PY
then
  pass
else
  fail "JSON/TOML modular config schema validation failed"
fi

# 3. Every shell hook must degrade cleanly (exit 0) when PATH is empty
if python3 - "$root" <<'PY'
import json
import subprocess
import sys
from pathlib import Path

root = Path(sys.argv[1])
commands = []

# Claude & Codex hooks format
for rel in ("config/claude/settings.json", "config/codex/hooks.json"):
    data = json.loads((root / rel).read_text(encoding="utf-8"))
    for entries in data.get("hooks", {}).values():
        for group in entries:
            for hook in group.get("hooks", []):
                if hook.get("type") == "command":
                    commands.append((rel, hook["command"]))

# AGY plugin hooks format
agy_hooks = json.loads((root / "config/agy/plugins/xmsg/hooks.json").read_text(encoding="utf-8"))
for spec in agy_hooks.values():
    for event, entries in spec.items():
        if not isinstance(entries, list):
            continue
        for item in entries:
            if "hooks" in item:
                for hook in item["hooks"]:
                    if hook.get("type") == "command":
                        commands.append(("config/agy/plugins/xmsg/hooks.json", hook["command"]))
            elif item.get("type") == "command":
                commands.append(("config/agy/plugins/xmsg/hooks.json", item["command"]))

assert len(commands) >= 5, f"expected at least 5 hooks, found {len(commands)}"
for source, cmd in commands:
    res = subprocess.run(
        ["/bin/sh", "-c", cmd],
        env={"PATH": ""},
        capture_output=True,
        text=True,
        timeout=5,
    )
    assert res.returncode == 0, f"hook from {source} failed with empty PATH: {cmd!r} -> rc={res.returncode} stderr={res.stderr!r}"
PY
then
  pass
else
  fail "one or more shell hooks failed with empty PATH"
fi

printf 'modular config tests: %d checks, %d failed\n' "$checks" "$failures"
[ "$failures" -eq 0 ]
