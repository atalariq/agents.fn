#!/usr/bin/env python3
"""Compare, capture and apply agent runtime configuration.

The repository file under `modules/config/` is
both the starter snapshot and the approved copy. Runtime stays writable and
tool-owned; this script is the only thing that moves data between the two.

  status   show whether each file is clean, changed in the repository, changed
           at runtime, or changed in both
  diff     print the repository copy against the runtime copy
  capture  merge the runtime values into the repository snapshot
  push     merge the repository snapshot into the runtime, refusing to
           overwrite a runtime file that changed since the last capture
  merge    resolve a conflict key by key
  inject   write a secret header that must never enter the snapshot

Values are filtered by an allow list per file. MCP server maps are matched by
server name, so a server another tool added (for example `browse`) survives.
Secrets never enter the repository: capture strips them and fails on a
secret-like literal.
"""

from __future__ import annotations

import argparse
import copy
import datetime
from collections.abc import Mapping, MutableMapping
import difflib
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

try:
    import tomlkit  # type: ignore[import-not-found]  # optional: dev shell provides it
except ModuleNotFoundError:  # read-only commands still work with tomllib
    tomlkit = None

HOME = Path.home()
ROOT = Path(__file__).resolve().parents[1]
CONFIG = Path("modules/config")
STATE_DIR = Path(os.environ.get("XDG_STATE_HOME", HOME / ".local/state")) / "agents-snapshot"

# A key is a dotted path. `*` copies the whole document (small, secret-free
# files only). `servers` names the MCP server map and the only server names
# this repository owns; anything else is foreign and survives push.
@dataclass(frozen=True)
class FileSpec:
    client: str
    runtime: Path
    snapshot: Path
    fmt: str
    keys: tuple[str, ...] = ()
    whole: bool = False
    server_map: tuple[str, ...] = ()
    servers: tuple[str, ...] = ()
    strip_server_keys: tuple[str, ...] = ()


SPECS: tuple[FileSpec, ...] = (
    FileSpec(
        client="opencode",
        runtime=HOME / ".config/opencode/opencode.jsonc",
        snapshot=CONFIG / "opencode/opencode.jsonc",
        fmt="json",
        keys=("$schema", "model", "update", "share", "default_agent", "providers"),
        server_map=("mcp", "servers"),
        servers=("context7", "codegraph", "agent-browser"),
    ),
    FileSpec(
        client="codex",
        runtime=HOME / ".codex/config.toml",
        snapshot=CONFIG / "codex/settings.toml",
        fmt="toml",
        keys=("approval_policy", "web_search", "model", "model_provider", "tui.vim_mode_default", "tui.keymap"),
        server_map=("mcp_servers",),
        servers=("context7", "codegraph", "agent-browser"),
    ),
    FileSpec(
        client="claude",
        runtime=HOME / ".claude/settings.json",
        snapshot=CONFIG / "claude/settings.json",
        fmt="json",
        keys=("$schema", "includeCoAuthoredBy", "editorMode"),
    ),
    FileSpec(
        client="pi",
        runtime=HOME / ".pi/agent/settings.json",
        snapshot=CONFIG / "pi/settings.json",
        fmt="json",
        keys=(
            "defaultProvider",
            "defaultModel",
            "defaultProjectTrust",
            "defaultTools",
            "enableAnalytics",
            "enabledModels",
            "theme",
            "quietStartup",
            "terminal",
            "tidy",
            "packages",
        ),
    ),
    FileSpec(
        client="pi",
        runtime=HOME / ".pi/agent/mcp.json",
        snapshot=CONFIG / "pi/mcp.json",
        fmt="json",
        server_map=("mcpServers",),
        servers=("context7", "codegraph"),
    ),
    FileSpec(
        client="pi",
        runtime=HOME / ".pi/agent/web-search.json",
        snapshot=CONFIG / "pi/web-search.json",
        fmt="json",
        whole=True,
    ),
    FileSpec(
        client="pi",
        runtime=HOME / ".pi/agent/keybindings.json",
        snapshot=CONFIG / "pi/keybindings.json",
        fmt="json",
        whole=True,
    ),
    # Plugin preferences that hold a model choice, not a secret. They are
    # whole documents so a new upstream key is carried over on capture.
    FileSpec(
        client="pi",
        runtime=HOME / ".pi/agent/pi-btw.json",
        snapshot=CONFIG / "pi/pi-btw.json",
        fmt="json",
        whole=True,
    ),
    FileSpec(
        client="pi",
        runtime=HOME / ".pi/agent/slye.json",
        snapshot=CONFIG / "pi/slye.json",
        fmt="json",
        whole=True,
    ),
    FileSpec(
        client="pi",
        runtime=HOME / ".pi/agent/model-router.json",
        snapshot=CONFIG / "pi/model-router.json",
        fmt="json",
        whole=True,
    ),
    FileSpec(
        client="pi",
        runtime=HOME / ".pi/agent/open-tui.json",
        snapshot=CONFIG / "pi/open-tui.json",
        fmt="json",
        whole=True,
    ),
    FileSpec(
        client="pi",
        runtime=HOME / ".pi-lens/config.json",
        snapshot=CONFIG / "pi-lens/config.json",
        fmt="json",
        whole=True,
    ),
    FileSpec(
        client="antigravity",
        runtime=HOME / ".gemini/config/mcp_config.json",
        snapshot=CONFIG / "antigravity/mcp_config.json",
        fmt="json",
        server_map=("mcpServers",),
        servers=("context7", "codegraph"),
        strip_server_keys=("headers",),
    ),
)

SECRET_PATTERNS = (
    re.compile(r"\bctx7sk[0-9A-Za-z]{10,}"),
    re.compile(r"\bsk-[0-9A-Za-z]{20,}"),
    re.compile(r"\bghp_[0-9A-Za-z]{20,}"),
    re.compile(r"\bgithub_pat_[0-9A-Za-z_]{20,}"),
    re.compile(r"(?i)\bbearer\s+(?!\$\{|{env:|<)[0-9A-Za-z._~+/=-]{20,}"),
)
SECRET_KEYS = re.compile(r"(?i)^(authorization|api[_-]?key|token|secret|password|credential)$")


def log(message: str) -> None:
    print(message, file=sys.stderr)


# --------------------------------------------------------------------------
# documents


def sha(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def read_text(path: Path) -> str | None:
    if not path.is_file():
        return None
    return path.read_text(encoding="utf-8")


def parse(text: str, fmt: str) -> Mapping:
    if fmt == "json":
        return json.loads(text)
    if tomlkit is not None:
        return tomlkit.parse(text)
    return tomllib.loads(text)


def dump(doc, fmt: str) -> str:
    if fmt == "json":
        return json.dumps(doc, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
    if tomlkit is None:
        raise SystemExit("writing TOML needs tomlkit; run inside `nix develop` or use agents-snapshot")
    return tomlkit.dumps(doc)


def get_path(doc: Mapping, path: str):
    current = doc
    for part in path.split("."):
        if not isinstance(current, Mapping) or part not in current:
            return None
        current = current[part]
    return current


def set_path(doc, path: str, value, fmt: str = "json") -> None:
    parts = path.split(".")
    current = doc
    for part in parts[:-1]:
        child = current.get(part)
        if not isinstance(child, MutableMapping):
            child = tomlkit.table() if (fmt == "toml" and tomlkit is not None) else {}
            current[part] = child
        current = child
    current[parts[-1]] = copy.deepcopy(value)


def delete_path(doc, path: str) -> None:
    parts = path.split(".")
    current = doc
    for part in parts[:-1]:
        current = current.get(part)
        if not isinstance(current, MutableMapping):
            return
    current.pop(parts[-1], None)


# --------------------------------------------------------------------------
# capture / push


def normalize_capture(spec: FileSpec, doc: dict) -> dict:
    if spec.client == "pi" and "packages" in doc:
        doc["packages"] = [
            p for p in doc["packages"]
            if isinstance(p, str)
            and not p.startswith(("/", "~", "."))
            and p != "npm:@narumitw/pi-stamp"
            and not p.startswith("npm:@narumitw/pi-stamp@")
        ]
    return doc


def snapshot_view(runtime, spec: FileSpec):
    result: dict = {}
    if spec.whole:
        return copy.deepcopy(runtime)
    for key in spec.keys:
        value = get_path(runtime, key)
        if value is not None:
            set_path(result, key, value, spec.fmt)
    if spec.server_map:
        servers = get_path(runtime, ".".join(spec.server_map)) or {}
        kept = {}
        for name in spec.servers:
            if name in servers:
                value = copy.deepcopy(servers[name])
                for strip in spec.strip_server_keys:
                    value.pop(strip, None)
                kept[name] = value
        if kept:
            set_path(result, ".".join(spec.server_map), kept, spec.fmt)
    return normalize_capture(spec, result)


def plain(value):
    if isinstance(value, Mapping):
        return {key: plain(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [plain(item) for item in value]
    return value


def canonical_view(spec: FileSpec, doc) -> str:
    """Hash what the repository owns, not foreign keys another tool added."""
    return json.dumps(
        plain(snapshot_view(doc, spec)),
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    )


def merge_server_map(runtime, snapshot, spec: FileSpec) -> None:
    incoming = get_path(snapshot, ".".join(spec.server_map)) or {}
    if not incoming:
        return
    existing = get_path(runtime, ".".join(spec.server_map))
    if not isinstance(existing, MutableMapping):
        set_path(runtime, ".".join(spec.server_map), {}, spec.fmt)
        existing = get_path(runtime, ".".join(spec.server_map))
    if not isinstance(existing, MutableMapping):
        return
    for name, value in incoming.items():
        if name not in spec.servers:
            continue
        target = existing.get(name)
        if not isinstance(target, MutableMapping):
            target = tomlkit.table() if (spec.fmt == "toml" and tomlkit is not None) else {}
            existing[name] = target
        for key, item in value.items():
            target[key] = copy.deepcopy(item)


def inject(spec: FileSpec, doc, args: argparse.Namespace) -> None:
    if spec.client == "opencode" and args.skills_path:
        skills = doc.get("skills")
        if not isinstance(skills, MutableMapping):
            skills = {}
            doc["skills"] = skills
        skills["paths"] = [args.skills_path]
    if spec.client == "pi" and args.pi_package and "packages" in doc:
        packages = [p for p in doc.get("packages", []) if isinstance(p, str)]
        if args.pi_package not in packages:
            packages.append(args.pi_package)
        doc["packages"] = packages


def scan(text: str, where: str) -> None:
    for line_number, line in enumerate(text.splitlines(), 1):
        for pattern in SECRET_PATTERNS:
            if pattern.search(line):
                raise SystemExit(f"secret-like value in {where}:{line_number}: {line.strip()[:80]}")


def capture(spec: FileSpec, args: argparse.Namespace) -> bool:
    runtime_text = read_text(spec.runtime)
    if runtime_text is None:
        log(f"skip {spec.client}: no runtime file {spec.runtime}")
        return False
    runtime = parse(runtime_text, spec.fmt)
    runtime_view = snapshot_view(runtime, spec)

    snapshot_path = args.root / spec.snapshot
    snapshot_text = read_text(snapshot_path)
    snapshot = parse(snapshot_text, spec.fmt) if snapshot_text else {}

    merged = copy.deepcopy(snapshot)
    for key in (() if spec.whole else spec.keys):
        value = get_path(runtime_view, key)
        # An empty runtime value is usually "the only entry was the injected
        # local package"; keep the repository list instead of erasing it.
        if value is not None and value != [] and value != {}:
            set_path(merged, key, value, spec.fmt)
    if spec.whole:
        merged = runtime_view
    if spec.server_map:
        incoming = get_path(runtime_view, ".".join(spec.server_map)) or {}
        if incoming:
            target = get_path(merged, ".".join(spec.server_map))
            if not isinstance(target, MutableMapping):
                target = {}
            target.update(incoming)
            set_path(merged, ".".join(spec.server_map), target, spec.fmt)

    text = dump(merged, spec.fmt)
    scan(text, str(snapshot_path))
    if not args.write:
        log(f"would write: {snapshot_path}")
        return False
    snapshot_path.parent.mkdir(parents=True, exist_ok=True)
    write_atomic(snapshot_path, text, backup=False)
    record_state(spec, args, runtime_text, text)
    log(f"captured: {snapshot_path}")
    return True


def push(spec: FileSpec, args: argparse.Namespace) -> bool:
    snapshot_path = args.root / spec.snapshot
    snapshot_text = read_text(snapshot_path)
    if snapshot_text is None:
        log(f"skip {spec.client}: no snapshot {spec.snapshot}")
        return False
    snapshot = parse(snapshot_text, spec.fmt)
    scan(snapshot_text, str(snapshot_path))

    runtime_text = read_text(spec.runtime)
    runtime = parse(runtime_text, spec.fmt) if runtime_text is not None else {}
    runtime_sha = sha(canonical_view(spec, runtime)) if runtime_text is not None else None
    snapshot_sha = sha(canonical_view(spec, snapshot))
    state = load_state(args.state)
    entry = state["files"].get(state_key(spec))

    if runtime_text is not None and not args.force:
        if entry is None and runtime_sha != snapshot_sha:
            log(f"drift {spec.client}: runtime {spec.runtime} is not captured; run capture first")
            return False
        if entry is not None:
            if entry.get("hash_version") != 2:
                # The first release stored raw hashes. Compare that format once,
                # then record the canonical hash after this push.
                changed = sha(runtime_text) != entry.get("runtime_hash")
            else:
                changed = runtime_sha not in (entry["runtime_hash"], snapshot_sha)
            if changed:
                log(
                    f"drift {spec.client}: runtime {spec.runtime} changed since the last capture; "
                    "run merge or capture"
                )
                return False
    if runtime_text is not None and args.force:
        log(f"force {spec.client}: replacing managed keys in {spec.runtime}")

    if spec.whole:
        merged = copy.deepcopy(snapshot)
    else:
        merged = runtime
        for key in spec.keys:
            value = get_path(snapshot, key)
            if value is not None:
                set_path(merged, key, value, spec.fmt)
    if spec.server_map:
        merge_server_map(merged, snapshot, spec)
    inject(spec, merged, args)

    text = dump(merged, spec.fmt)
    scan(text, str(spec.runtime))
    if runtime_text == text and entry is not None and entry["snapshot_hash"] == snapshot_sha:
        return False
    write_atomic(spec.runtime, text, backup=True)
    record_state(spec, args, text, snapshot_text)
    log(f"pushed: {spec.runtime}")
    return True


# --------------------------------------------------------------------------
# state


def state_key(spec: FileSpec) -> str:
    return f"{spec.client}:{spec.runtime}"


def load_state(directory: Path | None = None) -> dict:
    path = (directory or STATE_DIR) / "state.json"
    if not path.is_file():
        return {"version": 1, "files": {}}
    return json.loads(path.read_text(encoding="utf-8"))


def record_state(spec: FileSpec, args: argparse.Namespace, runtime_text: str, snapshot_text: str) -> None:
    state = load_state(args.state)
    runtime_view = canonical_view(spec, parse(runtime_text, spec.fmt))
    snapshot_view = canonical_view(spec, parse(snapshot_text, spec.fmt))
    state["files"][state_key(spec)] = {
        "runtime_hash": sha(runtime_view),
        "snapshot_hash": sha(snapshot_view),
        "hash_version": 2,
        "updated": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    }
    state_dir = args.state
    state_dir.mkdir(parents=True, exist_ok=True)
    write_atomic(state_dir / "state.json", json.dumps(state, indent=2, sort_keys=True) + "\n", backup=False)


def state_status(spec: FileSpec, args: argparse.Namespace, runtime_text: str | None, snapshot_text: str | None) -> str:
    if runtime_text is None:
        return "missing-runtime"
    if snapshot_text is None:
        return "missing-snapshot"
    entry = load_state(args.state)["files"].get(state_key(spec))
    if entry is not None and entry.get("hash_version") != 2:
        runtime_sha = sha(runtime_text)
        snapshot_sha = sha(snapshot_text)
    else:
        runtime_sha = sha(canonical_view(spec, parse(runtime_text, spec.fmt)))
        snapshot_sha = sha(canonical_view(spec, parse(snapshot_text, spec.fmt)))
    if runtime_sha == snapshot_sha:
        return "clean"
    if entry is None:
        return "conflict"
    if runtime_sha == entry["runtime_hash"]:
        return "repo-changed"
    if snapshot_sha == entry["snapshot_hash"]:
        return "runtime-changed"
    return "conflict"


# --------------------------------------------------------------------------
# files


def write_atomic(path: Path, text: str, backup: bool) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if backup and path.is_file():
        backup_path = path.with_name(path.name + ".dotfiles-backup")
        if not backup_path.exists():
            shutil.copy2(path, backup_path)
            os.chmod(backup_path, 0o600)
    fd, tmp = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(text)
        os.chmod(tmp, 0o600)
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


# --------------------------------------------------------------------------
# commands


def selected(args: argparse.Namespace, client: str | None) -> list[FileSpec]:
    specs = list(SPECS)
    if client and client != "all":
        specs = [spec for spec in specs if spec.client == client]
    if not specs:
        raise SystemExit(f"unknown client: {client}")
    return specs


def cmd_status(args: argparse.Namespace) -> int:
    bad = 0
    for spec in selected(args, args.client):
        runtime_text = read_text(spec.runtime)
        snapshot_text = read_text(args.root / spec.snapshot)
        status = state_status(spec, args, runtime_text, snapshot_text)
        if status in ("conflict", "missing-snapshot"):
            bad += 1
        print(f"{spec.client:12} {status:16} {spec.snapshot}")
    return 1 if bad and args.check else 0


def render(doc, spec: FileSpec) -> list[str]:
    if spec.fmt == "toml" and tomlkit is None:
        text = json.dumps(plain(doc), indent=2, sort_keys=True, ensure_ascii=False) + "\n"
        return text.splitlines(keepends=True)
    return dump(doc, spec.fmt).splitlines(keepends=True)


def cmd_diff(args: argparse.Namespace) -> int:
    changed = 0
    lines: list[str] = []
    for spec in selected(args, args.client):
        runtime_text = read_text(spec.runtime)
        snapshot_text = read_text(args.root / spec.snapshot)
        if runtime_text is None or snapshot_text is None:
            print(f"{spec.client}: missing file", file=sys.stderr)
            changed += 1
            continue
        runtime = parse(runtime_text, spec.fmt)
        snapshot = parse(snapshot_text, spec.fmt)
        runtime_view = snapshot_view(runtime, spec)
        inject(spec, runtime_view, args)
        spec_lines = list(
            difflib.unified_diff(
                render(snapshot, spec),
                render(runtime_view, spec),
                fromfile=str(spec.snapshot),
                tofile=str(spec.runtime),
            )
        )
        if spec_lines:
            changed += 1
            lines.extend(spec_lines)
    if lines:
        text = "".join(lines)
        pager = None if args.no_pager or not sys.stdout.isatty() else shutil.which("delta")
        if pager:
            subprocess.run([pager], input=text, text=True, check=False)
        else:
            sys.stdout.write(text)
    return 1 if changed else 0


def cmd_capture(args: argparse.Namespace) -> int:
    if getattr(args, "deprecated_capture", False):
        log("capture is deprecated; use pull")
    for spec in selected(args, args.client):
        capture(spec, args)
    return 0


def cmd_check(args: argparse.Namespace) -> int:
    bad = 0
    for spec in SPECS:
        path = args.root / spec.snapshot
        text = read_text(path)
        if text is None:
            print(f"missing snapshot: {path}")
            bad += 1
            continue
        try:
            parse(text, spec.fmt)
        except Exception as error:  # noqa: BLE001 - report the parser message
            print(f"invalid {path}: {error}")
            bad += 1
            continue
        try:
            scan(text, str(path))
        except SystemExit as error:
            print(error)
            bad += 1
    return 1 if bad else 0


def cmd_push(args: argparse.Namespace) -> int:
    changed = 0
    failures = 0
    for spec in selected(args, args.client):
        try:
            changed += int(push(spec, args))
        except SystemExit as error:
            log(str(error))
            failures += 1
    if failures:
        return 2
    return 0


def flatten(doc, prefix: str = "") -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in doc.items():
        path = f"{prefix}.{key}" if prefix else key
        if isinstance(value, Mapping):
            result.update(flatten(value, path))
        else:
            result[path] = value
    return result


def inspect_pair(spec: FileSpec, snapshot, runtime_view) -> None:
    editor = os.environ.get("VISUAL") or os.environ.get("EDITOR") or "vi"
    name = Path(editor).name
    if name not in { "nvim", "vim", "vi", "hx" }:
        log(f"inspect: {editor} has no diff mode; continuing without it")
        return
    suffix = { "json": ".json", "toml": ".toml" }.get(spec.fmt, ".txt")
    with tempfile.TemporaryDirectory() as tmp:
        repo_file = Path(tmp) / f"repo{suffix}"
        local_file = Path(tmp) / f"local{suffix}"
        repo_file.write_text(dump(snapshot, spec.fmt), encoding="utf-8")
        local_file.write_text(dump(runtime_view, spec.fmt), encoding="utf-8")
        command = [editor, "-d", str(repo_file), str(local_file)] if name != "hx" else [editor, str(repo_file), str(local_file)]
        subprocess.run(command, check=False)


def cmd_merge(args: argparse.Namespace) -> int:
    if not sys.stdin.isatty():
        raise SystemExit("merge needs a terminal")
    for spec in selected(args, args.client):
        runtime_path = spec.runtime
        snapshot_path = args.root / spec.snapshot
        runtime_text = read_text(runtime_path) or "{}"
        snapshot_text = read_text(snapshot_path)
        if snapshot_text is None:
            raise SystemExit(f"missing snapshot: {snapshot_path}")
        runtime = parse(runtime_text, spec.fmt)
        snapshot = parse(snapshot_text, spec.fmt)
        runtime_view = snapshot_view(runtime, spec)
        repo = flatten(snapshot)
        local = flatten(runtime_view)
        if args.inspect:
            inspect_pair(spec, snapshot, runtime_view)
        merged = copy.deepcopy(runtime)
        for key in sorted(set(repo) | set(local)):
            if repo.get(key) == local.get(key):
                continue
            print(f"\n{spec.client}: {key}")
            print(f"  repo:  {repo.get(key)!r}")
            print(f"  local: {local.get(key)!r}")
            while True:
                choice = input("  [r]epo [l]ocal [s]kip [e]dit: ").strip().lower()
                if choice in ("r", "l", "s"):
                    break
                if choice == "e":
                    break
            if choice == "r":
                if key in repo:
                    set_path(merged, key, repo[key], spec.fmt)
                else:
                    delete_path(merged, key)
            elif choice == "l":
                if key in local:
                    set_path(merged, key, local[key], spec.fmt)
                else:
                    delete_path(merged, key)
            elif choice == "e":
                editor = os.environ.get("EDITOR", "vi")
                with tempfile.NamedTemporaryFile("w+", suffix=".txt", delete=False) as handle:
                    handle.write(str(repo.get(key)))
                    tmp_path = handle.name
                os.system(f"{editor} {tmp_path}")
                set_path(merged, key, Path(tmp_path).read_text(encoding="utf-8").rstrip("\n"), spec.fmt)
                os.unlink(tmp_path)
        if spec.server_map:
            merge_server_map(merged, snapshot, spec)
        inject(spec, merged, args)
        write_atomic(runtime_path, dump(merged, spec.fmt), backup=True)
        record_state(spec, args, dump(merged, spec.fmt), snapshot_text)
        log(f"merged: {runtime_path}")
    return 0


def cmd_inject(args: argparse.Namespace) -> int:
    if args.client != "antigravity":
        raise SystemExit("only antigravity needs secret injection")
    key = os.environ.get("CONTEXT7_API_KEY")
    if not key:
        raise SystemExit("CONTEXT7_API_KEY is not set; run agents-unlock first")
    spec = next(spec for spec in SPECS if spec.client == "antigravity")
    text = read_text(spec.runtime) or "{}"
    doc = parse(text, spec.fmt)
    servers = doc.get("mcpServers")
    if not isinstance(servers, dict) or "context7" not in servers:
        raise SystemExit("context7 is not declared in the antigravity snapshot")
    servers["context7"]["headers"] = {"Authorization": f"Bearer {key}"}
    write_atomic(spec.runtime, dump(doc, spec.fmt), backup=False)
    return 0


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--state", type=Path, default=STATE_DIR)
    parser.add_argument("--skills-path", default=os.environ.get("AGENTS_SKILLS_PATH"))
    parser.add_argument(
        "--pi-package",
        default=os.environ.get("AGENTS_PI_PACKAGE", str(HOME / ".pi/packages/dotfiles")),
    )
    sub = parser.add_subparsers(dest="command", required=True)

    status = sub.add_parser("status")
    status.add_argument("client", nargs="?", default="all")
    status.add_argument("--check", action="store_true")
    status.set_defaults(func=cmd_status)

    diff = sub.add_parser("diff")
    diff.add_argument("client", nargs="?", default="all")
    diff.add_argument("--no-pager", action="store_true", help="print the unified diff without delta")
    diff.set_defaults(func=cmd_diff)

    check = sub.add_parser("check")
    check.set_defaults(func=cmd_check)

    pull_cmd = sub.add_parser("pull", help="copy the runtime profile into the repository")
    pull_cmd.add_argument("client", nargs="?", default="all")
    pull_cmd.add_argument("--write", action="store_true")
    pull_cmd.set_defaults(func=cmd_capture, deprecated_capture=False)

    capture_cmd = sub.add_parser("capture", help=argparse.SUPPRESS)
    capture_cmd.add_argument("client", nargs="?", default="all")
    capture_cmd.add_argument("--write", action="store_true")
    capture_cmd.set_defaults(func=cmd_capture, deprecated_capture=True)

    push_cmd = sub.add_parser("push")
    push_cmd.add_argument("client", nargs="?", default="all")
    push_cmd.add_argument(
        "--force",
        action="store_true",
        help="replace managed keys even if the runtime changed since the last capture",
    )
    push_cmd.set_defaults(func=cmd_push)

    merge = sub.add_parser("merge")
    merge.add_argument("client")
    merge.add_argument(
        "--inspect",
        action="store_true",
        help="open both documents in the editor's diff view before the prompts",
    )
    merge.set_defaults(func=cmd_merge)

    inject_cmd = sub.add_parser("inject")
    inject_cmd.add_argument("client")
    inject_cmd.add_argument("--secret", action="store_true")
    inject_cmd.set_defaults(func=cmd_inject)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
