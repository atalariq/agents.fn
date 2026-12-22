#!/usr/bin/env python3
"""Check pinned package recipes against upstream releases and optionally bump them.

The scheduled GitHub workflow runs this with `--write` and opens a pull
request when a version and its per-architecture hashes move. Binary recipes
buy their assets from GitHub releases, the Herdr release server, or the
Antigravity release bucket. Recipes that also build from source (`aven`) or pin
a git revision (`herdr-usage-limits`) are reported for a manual update instead.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERSION_LINE = re.compile(r'^(\s*version = ")([^"$]+)(";.*)$')
URL_LINE = re.compile(r'\burl = "([^"]+)";')
HASH_LINE = re.compile(r'^(\s*hash = ")(sha256-[A-Za-z0-9+/=]+)(";.*)$')
LOCAL_STRING = re.compile(r'^\s*([A-Za-z_][A-Za-z0-9_]*) = "([^"]*)";')
PLACEHOLDER = re.compile(r"\$\{([A-Za-z_][A-Za-z0-9_]*)\}")
TAG_VERSION = re.compile(r"(\d+\.\d+\.\d+(?:[-+][0-9A-Za-z.-]+)?)")


@dataclass
class ParsedRecipe:
    lines: list[str]
    version_index: int
    version: str
    variables: dict[str, str]
    pairs: list[tuple[int, str, int, str]]


@dataclass(frozen=True)
class Recipe:
    name: str
    file: str
    source_kind: str | None = None
    source: str | None = None
    auto: bool = False


RECIPES = [
    Recipe("agent-browser", "agent-browser.nix", "github", "vercel-labs/agent-browser", True),
    Recipe("anymd", "anymd.nix", "github", "SylphxAI/anymd", True),
    Recipe("antigravity-cli", "antigravity-cli.nix", "antigravity", "cli"),
    Recipe("aven", "aven.nix", "github", "raine/aven"),
    Recipe("claude", "claude.nix", "github", "anthropics/claude-code", True),
    Recipe("codegraph", "codegraph.nix", "github", "colbymchenry/codegraph", True),
    Recipe("codex", "codex.nix", "github", "openai/codex", True),
    Recipe("herdr-app", "herdr-app.nix", "herdr", "app", True),
    Recipe("herdr-app-ssh-links", "herdr-app-ssh-links.nix", "github", "ovestokke/herdr-app-ssh-links", True),
    Recipe("herdr-core", "herdr-core.nix", "herdr", "core", True),
    Recipe("herdr-gitview", "herdr-gitview.nix", "github", "ChmaraX/herdr-gitview", True),
    Recipe("herdr-nvim", "herdr-nvim.nix", "github", "ChmaraX/herdr-nvim", True),
    Recipe("herdr-usage-limits", "herdr-usage-limits.nix"),
    Recipe("opencode", "opencode.nix", "github", "anomalyco/opencode", True),
    Recipe("pi-runtime", "pi-runtime.nix", "github", "earendil-works/pi", True),
    Recipe("rtk", "rtk.nix", "github", "rtk-ai/rtk", True),
]


def version_is_newer(latest: str, current: str) -> bool:
    def parts(value: str) -> tuple[int, ...]:
        return tuple(int(item) for item in re.findall(r"\d+", value))

    left, right = parts(latest), parts(current)
    width = max(len(left), len(right))
    return left + (0,) * (width - len(left)) > right + (0,) * (width - len(right))


def http_json(url: str) -> object:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "agents-fn-package-updates",
    }
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token and "api.github.com" in url:
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            return json.loads(response.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, ValueError) as error:
        raise RuntimeError(f"fetch failed for {url}: {error}") from error


def fetch_latest(recipe: Recipe) -> str:
    if recipe.source_kind == "herdr":
        data = http_json(f"https://releases.herdr.dev/{recipe.source}/latest.json")
        version = data.get("version") if isinstance(data, dict) else None
        if not isinstance(version, str) or not version:
            raise ValueError(f"no version in Herdr {recipe.source} manifest")
        return version
    if recipe.source_kind == "antigravity":
        url = f"https://storage.googleapis.com/antigravity-public/antigravity-{recipe.source}/latest"
        try:
            with urllib.request.urlopen(url, timeout=20) as response:
                version = response.read().decode("utf-8").strip()
        except (urllib.error.URLError, TimeoutError, ValueError) as error:
            raise RuntimeError(f"fetch failed for {url}: {error}") from error
        if not re.fullmatch(r"\d+(?:\.\d+)+", version):
            raise ValueError(f"no version in Antigravity {recipe.source} manifest")
        return version
    if recipe.source_kind == "github":
        data = http_json(f"https://api.github.com/repos/{recipe.source}/releases/latest")
        tag = data.get("tag_name") if isinstance(data, dict) else None
        if not isinstance(tag, str):
            raise ValueError(f"no tag_name in GitHub release for {recipe.source}")
        match = TAG_VERSION.search(tag)
        if match is None:
            raise ValueError(f"unsupported release tag {tag!r} for {recipe.source}")
        return match.group(1)
    raise ValueError(f"{recipe.name} has no upstream feed")


def prefetch_hash(url: str) -> str:
    result = subprocess.run(
        ["nix", "store", "prefetch-file", "--json", "--hash-type", "sha256", url],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError(f"prefetch failed for {url}: {result.stderr.strip()[:200]}")
    try:
        data = json.loads(result.stdout)
    except json.JSONDecodeError as error:
        raise RuntimeError(f"prefetch returned invalid json for {url}: {error}") from error
    hash_value = data.get("hash") if isinstance(data, dict) else None
    if not isinstance(hash_value, str) or not hash_value.startswith("sha256-"):
        raise RuntimeError(f"prefetch returned no sha256 hash for {url}")
    return hash_value


def parse_recipe(path: Path) -> ParsedRecipe:
    lines = path.read_text(encoding="utf-8").splitlines()
    version_index = -1
    version = ""
    variables: dict[str, str] = {}
    for index, line in enumerate(lines):
        local = LOCAL_STRING.match(line)
        if local:
            variables.setdefault(local.group(1), local.group(2))
        match = VERSION_LINE.match(line)
        if match and version_index < 0:
            version_index = index
            version = match.group(2)
    if version_index < 0:
        raise ValueError(f"{path}: no literal version line")
    pairs: list[tuple[int, str, int, str]] = []
    for index, line in enumerate(lines):
        url_match = URL_LINE.search(line)
        if url_match is None:
            continue
        for hash_index in range(index + 1, min(index + 4, len(lines))):
            hash_match = HASH_LINE.match(lines[hash_index])
            if hash_match is not None:
                pairs.append((index, url_match.group(1), hash_index, hash_match.group(2)))
                break
    return ParsedRecipe(lines, version_index, version, variables, pairs)


def resolve_url(template: str, variables: dict[str, str], new_version: str) -> str:
    text = template
    for _ in range(10):
        if "${" not in text:
            return text

        def replace(match: re.Match[str]) -> str:
            name = match.group(1)
            if name == "version":
                return new_version
            if name in variables:
                return variables[name].replace("${version}", new_version)
            return match.group(0)

        updated = PLACEHOLDER.sub(replace, text)
        if updated == text:
            break
        text = updated
    raise ValueError(f"unresolved placeholder in {template!r}")


def render_bump(parsed: ParsedRecipe, new_version: str, new_hashes: list[str]) -> str:
    lines = list(parsed.lines)
    version_match = VERSION_LINE.match(lines[parsed.version_index])
    if version_match is None:
        raise ValueError("version line disappeared")
    lines[parsed.version_index] = f"{version_match.group(1)}{new_version}{version_match.group(3)}"
    for (_, _, hash_index, _), new_hash in zip(parsed.pairs, new_hashes, strict=True):
        hash_match = HASH_LINE.match(lines[hash_index])
        if hash_match is None:
            raise ValueError("hash line disappeared")
        lines[hash_index] = f"{hash_match.group(1)}{new_hash}{hash_match.group(3)}"
    return "\n".join(lines) + "\n"


def check_updates(
    root: Path,
    fetch_latest_fn=fetch_latest,
    prefetch_fn=prefetch_hash,
    write: bool = False,
) -> tuple[int, list[str]]:
    exit_code = 0
    summary = [
        "Package release check:",
        "",
        "| Package | Current | Latest | Result |",
        "| --- | --- | --- | --- |",
    ]
    packages_dir = root / "packages"
    for recipe in RECIPES:
        path = packages_dir / recipe.file
        if not path.is_file():
            continue
        try:
            parsed = parse_recipe(path)
        except (OSError, ValueError) as error:
            print(f"{recipe.name}: unreadable recipe: {error}", file=sys.stderr)
            summary.append(f"| {recipe.name} | ? | ? | unreadable recipe |")
            exit_code = 1
            continue
        current = parsed.version
        if recipe.source_kind is None or recipe.source is None:
            print(f"{recipe.name}: {current} (rev-pinned, manual)")
            continue
        try:
            latest = fetch_latest_fn(recipe)
        except Exception as error:
            print(f"{recipe.name}: {current} (check failed: {error})", file=sys.stderr)
            summary.append(f"| {recipe.name} | {current} | ? | check failed: {error} |")
            exit_code = 1
            continue
        if not version_is_newer(latest, current):
            print(f"{recipe.name}: {current} (current)")
            continue
        if not recipe.auto:
            print(f"{recipe.name}: {current} -> {latest} (manual update needed)")
            summary.append(f"| {recipe.name} | {current} | {latest} | manual update |")
            continue
        if not parsed.pairs:
            print(f"{recipe.name}: {current} -> {latest} (no url/hash pairs)", file=sys.stderr)
            summary.append(f"| {recipe.name} | {current} | {latest} | no url/hash pairs |")
            exit_code = 1
            continue
        if write:
            try:
                new_hashes = [
                    prefetch_fn(resolve_url(url, parsed.variables, latest))
                    for _, url, _, _ in parsed.pairs
                ]
                path.write_text(render_bump(parsed, latest, new_hashes), encoding="utf-8")
            except Exception as error:
                print(f"{recipe.name}: {current} -> {latest} (update failed: {error})", file=sys.stderr)
                summary.append(f"| {recipe.name} | {current} | {latest} | update failed: {error} |")
                exit_code = 1
                continue
            status = "updated"
        else:
            status = "update available"
        print(f"{recipe.name}: {current} -> {latest} ({status})")
        summary.append(f"| {recipe.name} | {current} | {latest} | {status} |")
    return exit_code, summary


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Check package recipes for upstream releases")
    parser.add_argument("--root", type=Path, default=ROOT, help="repository root")
    parser.add_argument("--write", action="store_true", help="rewrite package recipes")
    parser.add_argument("--summary-file", type=Path, help="write a Markdown report")
    args = parser.parse_args(argv)
    exit_code, summary = check_updates(args.root, write=args.write)
    if args.summary_file:
        args.summary_file.write_text("\n".join(summary) + "\n", encoding="utf-8")
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
