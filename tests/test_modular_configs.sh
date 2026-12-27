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
    root / "config/claude/settings-xmsg.json",
    root / "config/claude/mcp.json",
    root / "config/claude/mcp-xmsg.json",
    root / "config/codex/hooks.json",
    root / "config/codex/hooks-xmsg.json",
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
claude_xmsg_settings = json.loads((root / "config/claude/settings-xmsg.json").read_text())
assert {"PreToolUse", "PostToolUse", "SubagentStart", "SubagentStop", "Stop", "StopFailure", "UserPromptSubmit"} <= set(claude_xmsg_settings["hooks"])
assert "mcp__xmsg__list" in claude_xmsg_settings["permissions"]["allow"]
codex_xmsg_hooks = json.loads((root / "config/codex/hooks-xmsg.json").read_text())
assert {"SessionStart", "UserPromptSubmit", "PreModelRequest", "SubagentStart", "SubagentStop", "Stop", "SessionEnd"} <= set(codex_xmsg_hooks["hooks"])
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
assert "XDG_RUNTIME_DIR" in merged_toml["mcp_servers"]["xmsg"]["env_vars"]
assert merged_toml["mcp_servers"]["xmsg"]["default_tools_approval_mode"] == "approve"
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

# Claude & Codex hooks format (base + xmsg overlays)
for rel in (
    "config/claude/settings.json",
    "config/claude/settings-xmsg.json",
    "config/codex/hooks.json",
    "config/codex/hooks-xmsg.json",
):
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

# Evaluate the exported modules with minimal host options and the locked library.
if (cd "$root" && nix eval --impure --expr '
  let
    flake = builtins.getFlake ("git+file://" + toString ./.);
    lib = flake.inputs.nixpkgs.lib;
    evaluate = module: darwin: overrides:
      (lib.evalModules {
        specialArgs.pkgs = {
          stdenv.hostPlatform = {
            isDarwin = darwin;
            system = if darwin then "aarch64-darwin" else "x86_64-linux";
          };
          python3 = "/python";
          systemd = "/systemd";
        };
        modules = [
          module
          {
            options = lib.genAttrs
              [ "assertions" "hjem" "systemd" "launchd" ]
              (_: lib.mkOption { type = lib.types.anything; default = {}; }) // {
                system.userActivationScripts = lib.mkOption {
                  type = lib.types.attrs;
                  default = {};
                };
                system.activationScripts.postActivation = lib.mkOption {
                  type = lib.types.attrs;
                  default = {};
                };
              };
            config.programs.agents-fn = {
              enable = true;
              user = "demo";
              skills.enable = false;
              tools.xmsg.enable = false;
            } // overrides;
          }
        ];
      }).config;
    ownsSettings = cfg: cfg.hjem.users.demo.files ? ".claude/settings.json";
    check = module: darwin: activation:
      let
        cfg = evaluate module darwin {};
        disabled = evaluate module darwin { syncMutableConfigs.enable = false; };
      in
      assert cfg.programs.agents-fn.syncMutableConfigs.enable && !ownsSettings cfg;
      assert activation cfg;
      assert ownsSettings disabled && !(activation disabled);
      true;
    hjem = evaluate flake.hjemModules.default false {};
    plugins = cfg: lib.filter (path: lib.hasPrefix ".config/opencode/plugins" path)
      (builtins.attrNames cfg.hjem.users.demo.files);
    retry = overrides: evaluate flake.hjemModules.default false ({
      tools.xmsg.enable = false;
      tools.agentRetry.enable = true;
    } // overrides);
  in
  assert plugins hjem == [];
  assert plugins (retry {}) == [ ".config/opencode/plugins/agent-retry.ts" ];
  assert plugins (retry { harnesses.opencode.enable = false; }) == [];
  assert plugins (retry {
    live = "/checkout";
    tools.agentRetry = { enable = true; linkPluginDirectory = true; };
  }) == [ ".config/opencode/plugins" ];
  assert !hjem.programs.agents-fn.syncMutableConfigs.enable && ownsSettings hjem;
  assert check flake.nixosModules.default false (cfg: cfg.system ? userActivationScripts.agentsHarnessSync.text);
  assert check flake.darwinModules.default true (cfg: cfg.system.activationScripts.postActivation.text.condition);
  true
') >/dev/null; then
  pass
else
  fail "check Claude settings ownership and the opt-in OpenCode retry plugin"
fi

# 5. Test xmsg-federation-launch.py fallback and CGNAT validation
if python3 - "$root" <<'PY'
import json
import os
import runpy
import subprocess
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

root = Path(sys.argv[1])
launcher = root / "scripts/xmsg-federation-launch.py"

with tempfile.TemporaryDirectory(prefix="xmsg-fed-launch-") as tmp:
    d = Path(tmp)
    fake_xmsg = d / "fake-xmsg"
    fake_xmsg.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
    fake_xmsg.chmod(0o755)
    cert = d / "fed.crt"
    key = d / "fed.key"
    peers = d / "peers.json"

    # Missing credentials -> local-only fallback
    res = subprocess.run(
        [sys.executable, str(launcher), "--xmsg-bin", str(fake_xmsg), "--cert", str(cert), "--key", str(key), "--peers", str(peers), "--print-cmd-json", "--", "serve"],
        capture_output=True, text=True, check=True,
    )
    out = json.loads(res.stdout)
    assert out["cmd"] == [str(fake_xmsg), "serve"] and "credentials unavailable" in out["fallback"]

    cert.write_text("CERT", encoding="utf-8")
    key.write_text("KEY", encoding="utf-8")
    key.chmod(0o644)
    peers.write_text("{}", encoding="utf-8")

    # Group-readable key -> refused, falls back cleanly
    res = subprocess.run(
        [sys.executable, str(launcher), "--xmsg-bin", str(fake_xmsg), "--cert", str(cert), "--key", str(key), "--peers", str(peers), "--print-cmd-json", "--", "serve"],
        capture_output=True, text=True, check=True,
    )
    assert "0600" in json.loads(res.stdout)["fallback"]

    # Mode 0600 key + valid Tailscale CGNAT IP -> federation enabled
    key.chmod(0o600)
    env = {**os.environ, "XMSG_TAILSCALE_IP": "100.88.1.2"}
    res = subprocess.run(
        [sys.executable, str(launcher), "--xmsg-bin", str(fake_xmsg), "--port", "7788", "--cert", str(cert), "--key", str(key), "--peers", str(peers), "--print-cmd-json", "--", "serve"],
        env=env, capture_output=True, text=True, check=True,
    )
    out = json.loads(res.stdout)
    assert out["fallback"] is None and "--fed-listen" in out["cmd"] and "100.88.1.2:7788" in out["cmd"]

    # Non-CGNAT LAN IP in XMSG_TAILSCALE_IP -> rejected (never binds public/LAN interface)
    env_bad = {**os.environ, "XMSG_TAILSCALE_IP": "192.168.1.10", "PATH": ""}
    res = subprocess.run(
        [sys.executable, str(launcher), "--xmsg-bin", str(fake_xmsg), "--cert", str(cert), "--key", str(key), "--peers", str(peers), "--print-cmd-json", "--", "serve"],
        env=env_bad, capture_output=True, text=True, check=True,
    )
    assert json.loads(res.stdout)["fallback"] is not None

    resolve = runpy.run_path(str(launcher))["resolve_launch_args"]
    for command in ("check-peers", "ip", "tailscale"):
        responses = []
        if command != "check-peers":
            responses.append(subprocess.CompletedProcess([], 0))
        if command == "tailscale":
            responses.append(subprocess.CompletedProcess([], 1))
        responses.append(subprocess.TimeoutExpired(command, 3))
        with (
            patch.dict(os.environ, XMSG_TAILSCALE_IP=""),
            patch("shutil.which", side_effect=lambda name: name),
            patch("subprocess.run", side_effect=responses) as run,
        ):
            cmd, reason = resolve(str(fake_xmsg), 7788, cert, key, peers, ["serve"])
            argv = run.call_args.args[0]
            assert command == (argv[1] if argv[0] == str(fake_xmsg) else argv[0])
            assert cmd == [str(fake_xmsg), "serve"] and "timed out" in reason
PY
then
  pass
else
  fail "xmsg-federation-launch.py fallback and CGNAT guard failed"
fi

printf 'modular config tests: %d checks, %d failed\n' "$checks" "$failures"
[ "$failures" -eq 0 ]
