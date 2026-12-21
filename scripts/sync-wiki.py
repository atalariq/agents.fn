#!/usr/bin/env python3
"""Publish the repository docs to the GitHub wiki, generated from the docs.

The wiki has no hand-written pages. Each page is rendered from a source file in
this repository, with relative Markdown links rewritten to absolute GitHub URLs
so they resolve from the wiki. Edit the source file and run this script again.

Mapping (source -> wiki page):

  README.md              -> Home
  docs/how-to.md         -> How-to
  docs/scenarios.md      -> Scenarios
  docs/reference.md      -> Reference
  docs/pi-loadout.md     -> Pi-loadout
  docs/team-workflow.md  -> Team-workflow
  docs/flow-gates.md     -> Flow-gates
  CONTRIBUTING.md        -> Contributing

A `_Sidebar.md` is generated too. Files in the wiki that this script does not
manage are deleted, so the wiki stays a mirror of the docs.

Usage:
  scripts/sync-wiki.py            # clone the wiki, rewrite the pages, commit, push
  scripts/sync-wiki.py --out DIR  # render the pages into DIR and stop (no git)
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

PAGES = [
    ("README.md", "Home", "Home"),
    ("docs/how-to.md", "How-to", "How to choose a path"),
    ("docs/scenarios.md", "Scenarios", "Scenarios"),
    ("docs/reference.md", "Reference", "Reference"),
    ("docs/pi-loadout.md", "Pi-loadout", "Pi loadout"),
    ("docs/team-workflow.md", "Team-workflow", "Team workflow"),
    ("docs/flow-gates.md", "Flow-gates", "Flow gates"),
    ("CONTRIBUTING.md", "Contributing", "Contributing"),
]

LINK = re.compile(r"(!?)\[([^\]]*)\]\(([^)\s]+)\)")


def repo_slug() -> str:
    result = subprocess.run(
        ["git", "-C", str(ROOT), "remote", "get-url", "origin"],
        capture_output=True, text=True, check=False,
    )
    url = result.stdout.strip()
    match = re.search(r"github\.com[:/]([^/]+/[^/]+?)(?:\.git)?$", url)
    if not match:
        raise SystemExit(f"cannot derive the GitHub repo from origin {url!r}")
    return match.group(1)


def rewrite_links(text: str, source: Path, slug: str) -> str:
    """Rewrite relative links and images to absolute GitHub URLs."""
    lines = text.splitlines(keepends=True)
    in_fence = False
    out = []
    for line in lines:
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            out.append(line)
            continue
        if in_fence:
            out.append(line)
            continue

        def replace(m: re.Match) -> str:
            bang, label, target = m.group(1), m.group(2), m.group(3)
            if target.startswith(("http://", "https://", "mailto:", "#")):
                return m.group(0)
            path_part, _, fragment = target.partition("#")
            resolved = (source.parent / path_part).resolve()
            try:
                rel = resolved.relative_to(ROOT).as_posix()
            except ValueError:
                raise SystemExit(f"{source}: link {target!r} leaves the repository") from None
            if not resolved.exists():
                raise SystemExit(f"{source}: link {target!r} does not resolve")
            base = "raw.githubusercontent.com" if bang else "github.com"
            kind = "" if bang else "/blob"
            url = f"https://{base}/{slug}{kind}/main/{rel}"
            if fragment:
                url += f"#{fragment}"
            return f"{bang}[{label}]({url})"

        out.append(LINK.sub(replace, line))
    return "".join(out)


def render_page(source_rel: str, slug: str) -> str:
    source = ROOT / source_rel
    text = source.read_text(encoding="utf-8")
    body = rewrite_links(text, source, slug)
    note = f"<!-- Generated from {source_rel} by scripts/sync-wiki.py; edit that file instead. -->\n\n"
    return note + body


def render_pages() -> dict[str, str]:
    slug = repo_slug()
    pages = {}
    for source, name, _title in PAGES:
        pages[f"{name}.md"] = render_page(source, slug)
    sidebar = ["**agents.fn**", ""]
    sidebar += [f"- [{title}]({name})" for _src, name, title in PAGES]
    sidebar += ["", f"Source: [github.com/{slug}](https://github.com/{slug})", ""]
    pages["_Sidebar.md"] = "\n".join(sidebar)
    return pages


def write_pages(pages: dict[str, str], directory: Path) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    for name, text in pages.items():
        (directory / name).write_text(text, encoding="utf-8")
    for stale in sorted(directory.glob("*.md")):
        if stale.name not in pages:
            stale.unlink()


def git(args: list[str], cwd: Path, check: bool = True) -> subprocess.CompletedProcess:
    command = ["git", "-C", str(cwd)]
    if shutil.which("gh"):
        command += ["-c", "credential.helper=!gh auth git-credential"]
    command += args
    return subprocess.run(command, text=True, capture_output=True, check=check,
                          env={"GIT_TERMINAL_PROMPT": "0", **__import__("os").environ})


def sync_wiki(pages: dict[str, str]) -> int:
    slug = repo_slug()
    with tempfile.TemporaryDirectory(prefix="agents-fn-wiki-") as tmp:
        wiki = Path(tmp) / "wiki"
        url = f"https://github.com/{slug}.wiki.git"
        result = git(["clone", "--quiet", url, str(wiki)], ROOT, check=False)
        if result.returncode != 0:
            print(result.stderr.strip(), file=sys.stderr)
            raise SystemExit("could not clone the wiki; is it initialized and is gh authenticated?")
        write_pages(pages, wiki)
        git(["add", "-A"], wiki)
        status = git(["status", "--porcelain"], wiki).stdout.strip()
        if not status:
            print("wiki: up to date")
            return 0
        name = subprocess.run(["git", "-C", str(ROOT), "config", "user.name"],
                              capture_output=True, text=True).stdout.strip() or "agents.fn"
        email = subprocess.run(["git", "-C", str(ROOT), "config", "user.email"],
                               capture_output=True, text=True).stdout.strip() or "agents.fn@localhost"
        git(["-c", f"user.name={name}", "-c", f"user.email={email}",
             "commit", "--quiet", "-m", "docs: sync wiki from repo docs"], wiki)
        git(["push", "--quiet", "origin", "HEAD"], wiki)
        changed = [line[3:] for line in status.splitlines()]
        print("wiki: pushed " + ", ".join(changed))
        return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Publish the repository docs to the GitHub wiki, generated from the docs.")
    parser.add_argument("--out", metavar="DIR",
                        help="render the wiki pages into DIR and do not touch git")
    args = parser.parse_args(argv)
    pages = render_pages()
    if args.out:
        write_pages(pages, Path(args.out))
        print(f"rendered {len(pages)} pages into {args.out}")
        return 0
    return sync_wiki(pages)


if __name__ == "__main__":
    sys.exit(main())
