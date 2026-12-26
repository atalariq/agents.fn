#!/usr/bin/env python3
"""Sync managed MCP and hook entries into mutable Claude Code and Codex configs.

Requires: python3 (stdlib only).

Claude Code reads user-scoped MCP servers from ~/.claude.json, and Codex reads
settings, features, MCP servers, and hook trust hashes from ~/.codex/config.toml.
Both files also carry runtime state (auth metadata, project trust, TUI prefs),
so activation updates only the declared entries and leaves all user state intact.
"""
from __future__ import annotations

import argparse
import hashlib
import json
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
SECTION_HEADER = re.compile(r"^\s*\[([^\[\]]+)\]\s*(?:#.*)?$")
BARE_KEY = re.compile(r"^[A-Za-z0-9_-]+$")


def atomic_write(path: Path, content: str, default_mode: int = 0o600) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    mode = stat.S_IMODE(path.stat().st_mode) if path.exists() else default_mode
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
    if isinstance(value, str):
        return json.dumps(value)
    if isinstance(value, list):
        return "[" + ", ".join(toml_value(item) for item in value) + "]"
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
        if match and not line.lstrip().startswith("[["):
            sections.append((parse_header_parts(match.group(1)), [line]))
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
    if not target.exists() or target.read_text(encoding="utf-8") != rendered:
        atomic_write(target, rendered)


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
    parsed_before = tomllib.loads(before) if before else {}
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

    tomllib.loads(rendered)
    if rendered != before:
        atomic_write(target, rendered)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--home", type=Path, default=Path.home())
    parser.add_argument("--claude-mcp", type=Path)
    parser.add_argument("--codex-settings", type=Path)
    parser.add_argument("--codex-hooks", type=Path)
    parser.add_argument("--xmsg-enabled", choices=("true", "false"), default="true")
    args = parser.parse_args(argv)

    xmsg_enabled = args.xmsg_enabled == "true"
    if args.claude_mcp is not None:
        sync_claude_json(args.home, args.claude_mcp, xmsg_enabled)
    if args.codex_settings is not None or args.codex_hooks is not None:
        sync_codex_config(args.home, args.codex_settings, args.codex_hooks, xmsg_enabled)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
