#!/usr/bin/env bash
# Contract tests for scripts/sync-agent-harnesses.py.
set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
root="$here/.."

python3 - "$root" <<'PY'
import hashlib
import json
import os
import stat
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

root = Path(sys.argv[1]).resolve()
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
        '# keep comment\nmodel = "gpt-6.2-sol"\n\n[projects."/tmp/demo[1]#a"]\ntrust_level = "trusted"\n'
        '[mcp_servers.xmsg]\ncommand = "old"\n'
        '[[profiles]] # keep both entries\nname = "first"\n'
        '[features]\ncustom = true\n'
        '[[profiles]]\nname = "second"\n'
        '[[profiles.tools]]\nname = "custom"\n',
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

    base_claude_settings = json.loads((root / "config/claude/settings.json").read_text())
    xmsg_claude_settings = json.loads((root / "config/claude/settings-xmsg.json").read_text())
    merged_claude_settings = {
        **base_claude_settings,
        **xmsg_claude_settings,
        "hooks": {
            k: base_claude_settings.get("hooks", {}).get(k, [])
            + xmsg_claude_settings.get("hooks", {}).get(k, [])
            for k in sorted(
                set(base_claude_settings.get("hooks", {}))
                | set(xmsg_claude_settings.get("hooks", {}))
            )
        },
        "permissions": {
            **(base_claude_settings.get("permissions", {})),
            **(xmsg_claude_settings.get("permissions", {})),
            "allow": sorted(
                set(base_claude_settings.get("permissions", {}).get("allow", []))
                | set(xmsg_claude_settings.get("permissions", {}).get("allow", []))
            ),
        },
    }
    claude_settings = home / "claude-settings.json"
    claude_settings.write_text(json.dumps(merged_claude_settings), encoding="utf-8")

    # Seed ~/.claude/settings.json as a read-only symlink (simulating a legacy /nix/store link)
    # carrying user customizations that must survive migration to a regular writable file.
    (home / ".claude").mkdir()
    readonly_store_seed = home / "nix-store-claude-settings.json"
    readonly_store_seed.write_text(
        json.dumps(
            {
                "theme": "custom:user-theme",
                "statusLine": {"type": "command", "command": "my-statusline"},
                "hooks": {
                    "Stop": [
                        {
                            "hooks": [
                                {"type": "command", "command": "echo user-custom-stop"}
                            ]
                        }
                    ]
                },
                "permissions": {
                    "defaultMode": "plan",
                    "allow": ["Bash(git status)"],
                },
            }
        ),
        encoding="utf-8",
    )
    os.chmod(readonly_store_seed, 0o444)
    (home / ".claude/settings.json").symlink_to(readonly_store_seed)

    codex_settings = home / "codex-settings.toml"
    codex_settings.write_text(
        (root / "config/codex/settings.toml").read_text()
        + "\n"
        + (root / "config/codex/xmsg.toml").read_text()
        + '\n[mcp_servers.custom_inline]\ncommand = "demo"\ntool_timeout_sec = 12.5\nenv = { DEMO_MODE = "1" }\n',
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
                "--claude-settings",
                str(claude_settings),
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

    claude_settings_path = home / ".claude/settings.json"
    assert not claude_settings_path.is_symlink(), "symlink must be replaced with regular file"
    assert stat.S_IMODE(claude_settings_path.stat().st_mode) & stat.S_IWUSR, "file must be writable"
    claude_settings_out = json.loads(claude_settings_path.read_text(encoding="utf-8"))
    assert claude_settings_out["theme"] == "custom:user-theme"
    assert claude_settings_out["statusLine"] == {"type": "command", "command": "my-statusline"}
    assert claude_settings_out["editorMode"] == base_claude_settings["editorMode"]
    assert claude_settings_out["permissions"]["defaultMode"] == "plan"
    assert "Bash(git status)" in claude_settings_out["permissions"]["allow"]
    assert "mcp__xmsg__list" in claude_settings_out["permissions"]["allow"]
    assert len(claude_settings_out["hooks"]["SessionStart"]) == 1
    assert len(claude_settings_out["hooks"]["Stop"]) == 2
    assert any(
        h.get("command") == "echo user-custom-stop"
        for g in claude_settings_out["hooks"]["Stop"]
        for h in g.get("hooks", [])
    )
    assert any(
        "xmsg register claude --hook" in h.get("command", "")
        for g in claude_settings_out["hooks"]["Stop"]
        for h in g.get("hooks", [])
    )
    assert len(claude_settings_out["hooks"]["PreToolUse"]) == 1

    codex_text = (home / ".codex/config.toml").read_text(encoding="utf-8")
    assert "# keep comment" in codex_text
    codex_out = tomllib.loads(codex_text)
    assert codex_out["model"] == "gpt-6.2-sol"
    assert codex_out["projects"]["/tmp/demo[1]#a"]["trust_level"] == "trusted"
    assert codex_out["mcp_servers"]["custom_inline"]["tool_timeout_sec"] == 12.5
    assert codex_out["mcp_servers"]["custom_inline"]["env"] == {"DEMO_MODE": "1"}
    assert codex_out["features"]["codex_hooks"] is True
    assert codex_out["features"]["custom"] is True
    profiles = [{"name": "first"}, {"name": "second", "tools": [{"name": "custom"}]}]
    assert codex_out["profiles"] == profiles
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
            "--claude-settings",
            str(root / "config/claude/settings.json"),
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

    claude_settings_off = json.loads(claude_settings_path.read_text(encoding="utf-8"))
    assert claude_settings_off["theme"] == "custom:user-theme"
    assert claude_settings_off["statusLine"] == {"type": "command", "command": "my-statusline"}
    assert claude_settings_off["permissions"]["defaultMode"] == "plan"
    assert claude_settings_off["permissions"]["allow"] == ["Bash(git status)"]
    assert "PreToolUse" not in claude_settings_off["hooks"]
    assert len(claude_settings_off["hooks"]["SessionStart"]) == 1
    assert len(claude_settings_off["hooks"]["Stop"]) == 1
    assert claude_settings_off["hooks"]["Stop"][0]["hooks"][0]["command"] == "echo user-custom-stop"
    codex_off = tomllib.loads((home / ".codex/config.toml").read_text(encoding="utf-8"))
    assert "xmsg" not in codex_off["mcp_servers"]
    assert codex_off["profiles"] == profiles
    assert f"{home}/.codex/hooks.json:session_start:0:0" in codex_off["hooks"]["state"]
    assert f"{home}/.codex/hooks.json:session_start:1:0" not in codex_off["hooks"]["state"]

    # A header-like line inside a multiline string can yield a valid but lossy rewrite.
    target = home / ".codex/config.toml"
    original = 'note = """\n[features]\ncodex_hooks = false\n"""\n'
    target.write_text(original, encoding="utf-8")
    rejected = subprocess.run(
        [sys.executable, str(script), "--home", str(home), "--codex-hooks", str(codex_hooks)],
        capture_output=True,
        text=True,
    )
    assert rejected.returncode != 0 and "unrelated Codex setting" in rejected.stderr
    assert target.read_text(encoding="utf-8") == original

# Only the exact synthetic warning may be removed. A real message can quote it.
adapter = root / "scripts/codex-xmsg-hook.py"
note = "xmsg unavailable for this thread (resumed); start a fresh thread to use xmsg"
with tempfile.TemporaryDirectory() as tmp:
    binary = Path(tmp) / "xmsg"
    binary.write_text("""#!/bin/sh
set -eu
printf '%s\\n' "$*" >> calls
cat >> payloads
if [ -f transient ]; then
    mv transient attempted
    echo 'xmsg register codex notice: failed to connect to agent socket at test: Connection refused' >&2
    cat notice
else
    cat output
    cat error >&2
fi
""")
    binary.chmod(0o700)

    def check(event, output, error=b"", retry=False):
        for path, data in [("calls", b""), ("payloads", b""), ("output", output), ("error", error)]:
            (binary.parent / path).write_bytes(data)
        if retry:
            (binary.parent / "transient").touch()
        result = subprocess.run(
            [sys.executable, "-I", str(adapter), str(binary), event], cwd=tmp,
            input=b'{"session_id":"test"}', capture_output=True, check=True, timeout=3,
        )
        assert result.stderr == error
        count = 2 if retry else 1
        assert (binary.parent / "calls").read_text().splitlines() == [f"register codex --hook --event {event}"] * count
        assert (binary.parent / "payloads").read_bytes() == b'{"session_id":"test"}' * count
        return result.stdout

    for event in ("SessionStart", "UserPromptSubmit"):
        context = {"hookEventName": event, "additionalContext": note}
        warning = json.dumps({"hookSpecificOutput": context, "systemMessage": note}).encode()
        (binary.parent / "notice").write_bytes(warning)
        assert check(event, warning, b"not recipient: revoked") == b""
        assert check(event, b"") == b""
        incoming = json.dumps({"hookSpecificOutput": context}).encode()
        assert check(event, incoming) == incoming
        assert check(event, incoming, retry=True) == incoming
        assert check(event, b"invalid JSON") == b"invalid JSON"
        other = json.dumps({**json.loads(warning), "extra": "keep"}).encode()
        assert check(event, other) == other
        denied = b"xmsg register codex notice: failed to connect to agent socket at test: Permission denied"
        assert check(event, warning, denied) == b""

print("harness sync tests: ok")
PY
