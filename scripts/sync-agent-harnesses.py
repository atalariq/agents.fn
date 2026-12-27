#!/usr/bin/env python3
"""Sync managed MCP, hook, and permission entries into mutable Claude and Codex configs.

Requires: python3 (stdlib only).

Claude Code reads user-scoped MCP servers from ~/.claude.json and user settings
(hooks, permissions, theme, statusLine, plugins) from ~/.claude/settings.json.
Codex reads settings, features, MCP servers, and hook trust hashes from
~/.codex/config.toml. All three files carry user/runtime state, so activation
updates only the declared entries and leaves user preferences and state intact.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import stat
import tempfile
import tomllib
from pathlib import Path

CODEX_EVENTS = {
    "PreModelRequest": "pre_model_request",
    "PostModelRequest": "post_model_request",
    "PreToolUse": "pre_tool_use",
    "PermissionRequest": "permission_request",
    "PostToolUse": "post_tool_use",
    "PreCompact": "pre_compact",
    "PostCompact": "post_compact",
    "SessionStart": "session_start",
    "SessionEnd": "session_end",
    "UserPromptSubmit": "user_prompt_submit",
    "SubagentStart": "subagent_start",
    "SubagentStop": "subagent_stop",
    "Stop": "stop",
    "Interrupt": "interrupt",
}
CODEX_MATCHED = {
    "PreToolUse",
    "PermissionRequest",
    "PostToolUse",
    "PreCompact",
    "PostCompact",
    "SessionStart",
    "SessionEnd",
    "SubagentStart",
    "SubagentStop",
}
CODEX_ADDITIONAL = {
    "PreToolUse",
    "PostToolUse",
    "SessionStart",
    "UserPromptSubmit",
    "SubagentStart",
}
SECTION_HEADER = re.compile(
    r"""^\s*(\[\[(?:[^\]"']|"(?:\\.|[^"\\])*"|'[^']*')+\]\]|\[(?:[^\]"']|"(?:\\.|[^"\\])*"|'[^']*')+\])\s*(?:#.*)?$"""
)
BARE_KEY = re.compile(r"^[A-Za-z0-9_-]+$")


def atomic_write(path: Path, content: str, default_mode: int = 0o600) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() and not path.is_symlink():
        mode = stat.S_IMODE(path.stat().st_mode) | 0o200
    else:
        mode = default_mode
    fd, tmp_name = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(content)
        os.chmod(tmp_name, mode)
        os.replace(tmp_name, path)
    except Exception:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


def toml_key(part: str) -> str:
    return part if BARE_KEY.match(part) else json.dumps(part)


def toml_value(value: object) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, int):
        return str(value)
    if isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError(f"non-finite TOML float is unsupported: {value!r}")
        return repr(value)
    if isinstance(value, str):
        return json.dumps(value)
    if isinstance(value, list):
        return "[" + ", ".join(toml_value(item) for item in value) + "]"
    if isinstance(value, dict):
        if not value:
            return "{}"
        inner = ", ".join(f"{toml_key(str(k))} = {toml_value(v)}" for k, v in value.items())
        return "{ " + inner + " }"
    raise TypeError(f"unsupported TOML value: {value!r}")


def parse_header_parts(header: str) -> tuple[str, ...]:
    parts: list[str] = []
    i = 0
    n = len(header)
    while i < n:
        while i < n and header[i] in " \t.":
            i += 1
        if i >= n:
            break
        if header[i] == '"':
            j = i + 1
            while j < n:
                if header[j] == "\\" and j + 1 < n:
                    j += 2
                    continue
                if header[j] == '"':
                    break
                j += 1
            parts.append(json.loads(header[i : j + 1]))
            i = j + 1
        elif header[i] == "'":
            j = header.index("'", i + 1)
            parts.append(header[i + 1 : j])
            i = j + 1
        else:
            j = i
            while j < n and header[j] not in " \t.":
                j += 1
            parts.append(header[i:j])
            i = j
    return tuple(parts)


def split_toml_sections(text: str) -> list[tuple[tuple[str, ...] | None, list[str]]]:
    sections: list[tuple[tuple[str, ...] | None, list[str]]] = [(None, [])]
    for line in text.splitlines():
        match = SECTION_HEADER.match(line)
        if match:
            # An array starts a new section but is never a managed singleton.
            header = match.group(1)
            path = None if header.startswith("[[") else parse_header_parts(header[1:-1])
            sections.append((path, [line]))
        else:
            sections[-1][1].append(line)
    return sections


def render_table(path: tuple[str, ...], mapping: dict[str, object]) -> list[str]:
    header = "[" + ".".join(toml_key(part) for part in path) + "]"
    lines = [header]
    for key, value in mapping.items():
        lines.append(f"{toml_key(key)} = {toml_value(value)}")
    return lines


def codex_trusted_hash(event: str, group: dict, handler: dict) -> str:
    end = event in ("SessionEnd", "Interrupt")
    timeout = handler.get("timeout")
    timeout = (1 if end else 600) if timeout is None else int(timeout)
    timeout = max(1, timeout)
    if end:
        timeout = min(3, timeout)
    normalized = {
        "type": "command",
        "command": handler["command"],
        "timeout": timeout,
        "async": bool(handler.get("async", False)),
    }
    status = handler.get("statusMessage")
    if status is not None:
        normalized["statusMessage"] = status
    limit = handler.get("additionalContextLimit")
    if limit is not None and event in CODEX_ADDITIONAL and limit != 2500:
        normalized["additionalContextLimit"] = int(limit)
    identity: dict[str, object] = {"event_name": CODEX_EVENTS[event], "hooks": [normalized]}
    matcher = group.get("matcher")
    if matcher is not None and event in CODEX_MATCHED:
        identity["matcher"] = matcher
    canonical = json.dumps(
        identity,
        sort_keys=True,
        ensure_ascii=False,
        separators=(",", ":"),
        allow_nan=False,
    ).encode("utf-8")
    return "sha256:" + hashlib.sha256(canonical).hexdigest()


def sync_claude_json(home: Path, mcp_path: Path, xmsg_enabled: bool) -> None:
    managed = json.loads(mcp_path.read_text(encoding="utf-8")).get("mcpServers", {})
    target = home / ".claude.json"
    if target.exists():
        data = json.loads(target.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            return
    else:
        data = {}

    servers = data.setdefault("mcpServers", {})
    if not isinstance(servers, dict):
        return

    for name, spec in managed.items():
        servers[name] = spec
    if not xmsg_enabled and "xmsg" in servers and "xmsg" not in managed:
        del servers["xmsg"]

    rendered = json.dumps(data, indent=2) + "\n"
    if target.is_symlink() or not target.exists() or target.read_text(encoding="utf-8") != rendered:
        atomic_write(target, rendered)


def is_xmsg_claude_hook(handler: object) -> bool:
    return (
        isinstance(handler, dict)
        and handler.get("type") == "command"
        and isinstance(handler.get("command"), str)
        and "xmsg register claude --hook" in handler["command"]
    )


def managed_claude_hook_signature(group: object) -> tuple[str, object] | None:
    if not isinstance(group, dict):
        return None
    handlers = group.get("hooks")
    if not isinstance(handlers, list) or len(handlers) != 1:
        return None
    handler = handlers[0]
    if not isinstance(handler, dict) or handler.get("type") != "command":
        return None
    cmd = handler.get("command")
    if not isinstance(cmd, str):
        return None
    if "xmsg register claude --hook" in cmd:
        return ("xmsg", group.get("matcher"))
    if "rex __internal session-start --agent claude" in cmd:
        return ("rex", group.get("matcher"))
    return None


def sync_claude_settings(home: Path, settings_path: Path, xmsg_enabled: bool) -> None:
    managed = json.loads(settings_path.read_text(encoding="utf-8"))
    if not isinstance(managed, dict):
        return

    target = home / ".claude" / "settings.json"
    if target.exists():
        data = json.loads(target.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            return
    else:
        data = {}

    # Seed missing top-level defaults without overwriting local user edits.
    for key, value in managed.items():
        if key in ("hooks", "permissions"):
            continue
        if key not in data:
            data[key] = value

    # Merge managed hooks while preserving user hooks and cleanly dropping xmsg hooks when disabled.
    hooks = data.get("hooks")
    if hooks is None:
        hooks = {}
        data["hooks"] = hooks
    if isinstance(hooks, dict):
        if not xmsg_enabled:
            for event in list(hooks):
                groups = hooks[event]
                if not isinstance(groups, list):
                    continue
                kept_groups: list[object] = []
                for group in groups:
                    if isinstance(group, dict) and isinstance(group.get("hooks"), list):
                        kept_handlers = [
                            h for h in group["hooks"] if not is_xmsg_claude_hook(h)
                        ]
                        if kept_handlers:
                            updated_group = dict(group)
                            updated_group["hooks"] = kept_handlers
                            kept_groups.append(updated_group)
                    else:
                        kept_groups.append(group)
                if kept_groups:
                    hooks[event] = kept_groups
                else:
                    del hooks[event]

        managed_hooks = managed.get("hooks", {})
        if isinstance(managed_hooks, dict):
            for event, managed_groups in managed_hooks.items():
                if not isinstance(managed_groups, list):
                    continue
                existing_groups = hooks.setdefault(event, [])
                if not isinstance(existing_groups, list):
                    continue
                for mgroup in managed_groups:
                    if mgroup in existing_groups:
                        continue
                    sig = managed_claude_hook_signature(mgroup)
                    replaced = False
                    if sig is not None:
                        for idx, egroup in enumerate(existing_groups):
                            if managed_claude_hook_signature(egroup) == sig:
                                existing_groups[idx] = mgroup
                                replaced = True
                                break
                    if not replaced:
                        existing_groups.append(mgroup)

    # Merge permissions.allow (adding managed entries; removing mcp__xmsg__* when xmsg is disabled).
    managed_perms = managed.get("permissions", {})
    managed_allow = (
        managed_perms.get("allow", [])
        if isinstance(managed_perms, dict) and isinstance(managed_perms.get("allow"), list)
        else []
    )
    if managed_allow or (not xmsg_enabled and isinstance(data.get("permissions"), dict)):
        perms = data.get("permissions")
        if perms is None and managed_allow:
            perms = {}
            data["permissions"] = perms
        if isinstance(perms, dict):
            allow = perms.get("allow")
            if allow is None and managed_allow:
                allow = []
                perms["allow"] = allow
            if isinstance(allow, list):
                if not xmsg_enabled:
                    allow[:] = [
                        entry
                        for entry in allow
                        if not (
                            isinstance(entry, str)
                            and entry.startswith("mcp__xmsg__")
                            and entry not in managed_allow
                        )
                    ]
                for entry in managed_allow:
                    if entry not in allow:
                        allow.append(entry)
                if not xmsg_enabled and not allow:
                    del perms["allow"]
                    if not perms:
                        del data["permissions"]

    rendered = json.dumps(data, indent=2) + "\n"
    if target.is_symlink() or not target.exists() or target.read_text(encoding="utf-8") != rendered:
        atomic_write(target, rendered, default_mode=0o644)


def set_key_in_section(lines: list[str], key: str, value: object) -> list[str]:
    pattern = re.compile(rf"^\s*{re.escape(key)}\s*=")
    replacement = f"{toml_key(key)} = {toml_value(value)}"
    for idx in range(1, len(lines)):
        if pattern.match(lines[idx]):
            lines[idx] = replacement
            return lines
    insert_at = len(lines)
    while insert_at > 1 and lines[insert_at - 1].strip() == "":
        insert_at -= 1
    lines.insert(insert_at, replacement)
    return lines


def sync_codex_config(
    home: Path,
    settings_path: Path | None,
    hooks_path: Path | None,
    xmsg_enabled: bool,
) -> None:
    target = home / ".codex" / "config.toml"
    before = target.read_text(encoding="utf-8") if target.exists() else ""
    parsed_before = tomllib.loads(before)
    sections = split_toml_sections(before) if before else [(None, [])]

    desired_tables: dict[tuple[str, ...], dict[str, object]] = {}
    remove_exact: set[tuple[str, ...]] = set()
    remove_hook_prefix: str | None = None

    if settings_path is not None:
        managed_servers = tomllib.loads(settings_path.read_text(encoding="utf-8")).get(
            "mcp_servers", {}
        )
        for name, spec in managed_servers.items():
            desired_tables[("mcp_servers", name)] = dict(spec)
        if not xmsg_enabled and "xmsg" not in managed_servers:
            remove_exact.add(("mcp_servers", "xmsg"))

    if hooks_path is not None:
        hooks_obj = json.loads(hooks_path.read_text(encoding="utf-8")).get("hooks", {})
        deployed_hooks_path = str(home / ".codex" / "hooks.json")
        remove_hook_prefix = f"{deployed_hooks_path}:"
        existing_state = parsed_before.get("hooks", {}).get("state", {})
        if not isinstance(existing_state, dict):
            existing_state = {}

        for event, groups in hooks_obj.items():
            if event not in CODEX_EVENTS:
                continue
            for group_idx, group in enumerate(groups):
                for handler_idx, handler in enumerate(group.get("hooks", [])):
                    if handler.get("type") != "command":
                        continue
                    key = f"{remove_hook_prefix}{CODEX_EVENTS[event]}:{group_idx}:{handler_idx}"
                    digest = codex_trusted_hash(event, group, handler)
                    existing = existing_state.get(key)
                    enabled = True
                    if (
                        isinstance(existing, dict)
                        and existing.get("trusted_hash") == digest
                        and isinstance(existing.get("enabled"), bool)
                    ):
                        enabled = existing["enabled"]
                    desired_tables[("hooks", "state", key)] = {
                        "trusted_hash": digest,
                        "enabled": enabled,
                    }

    updated: list[tuple[tuple[str, ...] | None, list[str]]] = []
    seen: set[tuple[str, ...]] = set()
    has_features = False

    for path, lines in sections:
        if path == ("features",) and hooks_path is not None:
            has_features = True
            updated.append((path, set_key_in_section(list(lines), "codex_hooks", True)))
            continue
        if path in remove_exact:
            continue
        if (
            remove_hook_prefix is not None
            and path is not None
            and len(path) == 3
            and path[:2] == ("hooks", "state")
            and path[2].startswith(remove_hook_prefix)
            and path not in desired_tables
        ):
            continue
        if path in desired_tables:
            seen.add(path)
            updated.append((path, render_table(path, desired_tables[path]) + [""]))
            continue
        updated.append((path, lines))

    if hooks_path is not None and not has_features:
        updated.append((("features",), render_table(("features",), {"codex_hooks": True}) + [""]))

    for path, mapping in desired_tables.items():
        if path not in seen:
            updated.append((path, render_table(path, mapping) + [""]))

    chunks: list[str] = []
    for _, lines in updated:
        block = "\n".join(lines).strip("\n")
        if block:
            chunks.append(block)
    rendered = ("\n\n".join(chunks) + "\n") if chunks else ""

    parsed_after = tomllib.loads(rendered)
    managed_roots = {path[0] for path in desired_tables.keys() | remove_exact}
    if hooks_path is not None:
        managed_roots.update(("features", "hooks"))
    for key, original in parsed_before.items():
        if key not in managed_roots and parsed_after.get(key) != original:
            raise ValueError(f"refusing to overwrite unrelated Codex setting {key!r}")
    if rendered != before:
        atomic_write(target, rendered)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--home", type=Path, default=Path.home())
    parser.add_argument("--claude-mcp", type=Path)
    parser.add_argument("--claude-settings", type=Path)
    parser.add_argument("--codex-settings", type=Path)
    parser.add_argument("--codex-hooks", type=Path)
    parser.add_argument("--xmsg-enabled", choices=("true", "false"), default="true")
    args = parser.parse_args(argv)

    xmsg_enabled = args.xmsg_enabled == "true"
    if args.claude_mcp is not None:
        sync_claude_json(args.home, args.claude_mcp, xmsg_enabled)
    if args.claude_settings is not None:
        sync_claude_settings(args.home, args.claude_settings, xmsg_enabled)
    if args.codex_settings is not None or args.codex_hooks is not None:
        sync_codex_config(args.home, args.codex_settings, args.codex_hooks, xmsg_enabled)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
