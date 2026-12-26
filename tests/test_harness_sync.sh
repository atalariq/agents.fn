#!/usr/bin/env bash
# Contract tests for scripts/sync-agent-harnesses.py.
set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
root="$here/.."

python3 - "$root" <<'PY'
import hashlib
import json
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

root = Path(sys.argv[1])
script = root / "scripts/sync-agent-harnesses.py"

with tempfile.TemporaryDirectory(prefix="agents-harness-sync-") as tmp:
    home = Path(tmp)
    (home / ".claude.json").write_text(
        json.dumps(
            {
                "oauthAccount": {"email": "user@example.com"},
                "mcpServers": {"custom": {"command": "custom-mcp"}},
            }
        ),
        encoding="utf-8",
    )
    (home / ".codex").mkdir()
    (home / ".codex/config.toml").write_text(
        '# keep comment\nmodel = "gpt-6.2-sol"\n\n[projects."/tmp/demo"]\ntrust_level = "trusted"\n',
        encoding="utf-8",
    )

    claude_mcp = home / "claude-mcp.json"
    claude_mcp.write_text(
        json.dumps(
            {
                "mcpServers": {
                    **json.loads((root / "config/claude/mcp.json").read_text())["mcpServers"],
                    **json.loads((root / "config/claude/mcp-xmsg.json").read_text())["mcpServers"],
                }
            }
        ),
        encoding="utf-8",
    )

    codex_settings = home / "codex-settings.toml"
    codex_settings.write_text(
        (root / "config/codex/settings.toml").read_text()
        + "\n"
        + (root / "config/codex/xmsg.toml").read_text(),
        encoding="utf-8",
    )

    base_hooks = json.loads((root / "config/codex/hooks.json").read_text())["hooks"]
    xmsg_hooks = json.loads((root / "config/codex/hooks-xmsg.json").read_text())["hooks"]
    merged_hooks = {
        "hooks": {
            k: base_hooks.get(k, []) + xmsg_hooks.get(k, [])
            for k in sorted(set(base_hooks) | set(xmsg_hooks))
        }
    }
    codex_hooks = home / "codex-hooks.json"
    codex_hooks.write_text(json.dumps(merged_hooks), encoding="utf-8")

    # Run twice to verify idempotency.
    for _ in range(2):
        subprocess.run(
            [
                sys.executable,
                str(script),
                "--home",
                str(home),
                "--xmsg-enabled",
                "true",
                "--claude-mcp",
                str(claude_mcp),
                "--codex-settings",
                str(codex_settings),
                "--codex-hooks",
                str(codex_hooks),
            ],
            check=True,
        )

    claude_out = json.loads((home / ".claude.json").read_text(encoding="utf-8"))
    assert claude_out["oauthAccount"]["email"] == "user@example.com"
    assert {"custom", "agent-browser", "codegraph", "context7", "xmsg"} <= set(
        claude_out["mcpServers"]
    )

    codex_text = (home / ".codex/config.toml").read_text(encoding="utf-8")
    assert "# keep comment" in codex_text
    codex_out = tomllib.loads(codex_text)
    assert codex_out["model"] == "gpt-6.2-sol"
    assert codex_out["projects"]["/tmp/demo"]["trust_level"] == "trusted"
    assert codex_out["features"]["codex_hooks"] is True
    assert codex_out["mcp_servers"]["xmsg"]["env_vars"] == ["XDG_RUNTIME_DIR"]
    assert codex_out["mcp_servers"]["xmsg"]["default_tools_approval_mode"] == "approve"

    hook_state = codex_out["hooks"]["state"]
    assert f"{home}/.codex/hooks.json:session_start:0:0" in hook_state
    assert f"{home}/.codex/hooks.json:session_start:1:0" in hook_state
    assert f"{home}/.codex/hooks.json:stop:0:0" in hook_state
    assert f"{home}/.codex/hooks.json:session_end:0:0" in hook_state

    # Verify exact trusted_hash matches Codex canonical JSON format.
    rex_handler = base_hooks["SessionStart"][0]["hooks"][0]
    expected_identity = {
        "event_name": "session_start",
        "hooks": [
            {
                "async": False,
                "command": rex_handler["command"],
                "statusMessage": rex_handler["statusMessage"],
                "timeout": int(rex_handler["timeout"]),
                "type": "command",
            }
        ],
    }
    expected_hash = (
        "sha256:"
        + hashlib.sha256(
            json.dumps(
                expected_identity,
                sort_keys=True,
                ensure_ascii=False,
                separators=(",", ":"),
            ).encode("utf-8")
        ).hexdigest()
    )
    assert hook_state[f"{home}/.codex/hooks.json:session_start:0:0"]["trusted_hash"] == expected_hash

    # Verify disabling xmsg removes managed xmsg entries cleanly while keeping user entries.
    subprocess.run(
        [
            sys.executable,
            str(script),
            "--home",
            str(home),
            "--xmsg-enabled",
            "false",
            "--claude-mcp",
            str(root / "config/claude/mcp.json"),
            "--codex-settings",
            str(root / "config/codex/settings.toml"),
            "--codex-hooks",
            str(root / "config/codex/hooks.json"),
        ],
        check=True,
    )
    claude_off = json.loads((home / ".claude.json").read_text(encoding="utf-8"))
    assert "xmsg" not in claude_off["mcpServers"]
    assert "custom" in claude_off["mcpServers"]
    codex_off = tomllib.loads((home / ".codex/config.toml").read_text(encoding="utf-8"))
    assert "xmsg" not in codex_off["mcp_servers"]
    assert f"{home}/.codex/hooks.json:session_start:0:0" in codex_off["hooks"]["state"]
    assert f"{home}/.codex/hooks.json:session_start:1:0" not in codex_off["hooks"]["state"]

print("harness sync tests: ok")
PY
