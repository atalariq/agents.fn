#!/usr/bin/env python3
"""Validate the skill library without a YAML dependency.

Checks the directory/name match, a non-empty front-loaded description, and that
every manual-only skill also carries the Codex policy file. Reports all detected
failures and exits non-zero when any check fails.

It also rejects a plain scalar containing `: `. Pi parses frontmatter as YAML,
where `description: a plan: b` is a nested mapping and the whole skill is
dropped with a parse warning, so the check catches what a textual reader cannot.

The manifests that ship the library to other hosts are checked against the tree
last, so a new skill cannot go missing from the plugin, the marketplace or the
skills.sh page.
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
PLUGIN = ROOT / ".claude-plugin" / "plugin.json"
MARKETPLACE = ROOT / ".claude-plugin" / "marketplace.json"
SKILLS_SH = ROOT / "skills.sh.json"

# The `skills` CLI and skills.sh skip these directory names at every depth, so a
# group or a skill with one of them is invisible to `npx skills add`.
RESERVED_DIRS = {"build", "dist", "node_modules", "__pycache__"}

# Two shapes of reference are checked for resolution: a Markdown link, and a
# backticked path whose first segment names a directory that lives inside a
# skill. A path like `docs/how-to.md` or `AGENTS.md` is repository- or
# vault-relative on purpose, so it is skipped rather than guessed at.
MARKDOWN_LINK = re.compile(r"\]\(([^)\s]+)\)")
SKILL_PATH = re.compile(r"`((?:references|scripts|sumber|assets)/[^`\n]+)`")
NOT_RELATIVE = ("http://", "https://", "mailto:", "#")


def check_paths():
    """A reference to a file inside a skill must resolve from where it is made."""
    failures = 0
    for path in sorted(SKILLS.rglob("*.md")):
        if "__pycache__" in str(path):
            continue
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            for pattern in (MARKDOWN_LINK, SKILL_PATH):
                for match in pattern.finditer(line):
                    target = match.group(1)
                    if target.startswith(NOT_RELATIVE) or target.startswith("/"):
                        continue
                    relative = target.split("#", 1)[0]
                    if relative and not (path.parent / relative).exists():
                        print(
                            f"{path.relative_to(ROOT)}:{number}: {target} does not resolve",
                            file=sys.stderr,
                        )
                        failures += 1
    return failures


def frontmatter(text):
    if not text.startswith("---\n"):
        raise SystemExit("missing frontmatter")
    end = text.find("\n---", 4)
    if end == -1:
        raise SystemExit("unterminated frontmatter")
    block = text[4:end].splitlines()
    data = {}
    key = None
    block_scalar = False
    for line in block:
        if line.startswith((" ", "\t")) and key:
            if ": " in line and not block_scalar:
                raise SystemExit(f"unquoted ': ' in {key} continuation; quote the value")
            data[key] += " " + line.strip()
            continue
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        key = key.strip()
        block_scalar = bool(re.fullmatch(r"[>|](?:[+-][1-9]?|[1-9][+-]?)?(?:\s+#.*)?", value.strip()))
        if ": " in value and not value.lstrip().startswith(('"', "'")):
            raise SystemExit(
                f"unquoted ': ' in {key}; YAML reads it as a nested mapping and Pi drops the skill"
            )
        data[key] = value.strip().strip('"').strip("'")
    return data


def load(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        print(f"{path.relative_to(ROOT)}: {error}", file=sys.stderr)
        return None


def check_manifests(slugs):
    """Check the plugin, the marketplace and the skills.sh page against the tree."""
    failures = 0
    plugin = load(PLUGIN)
    marketplace = load(MARKETPLACE)
    page = load(SKILLS_SH)
    if plugin is None or marketplace is None or page is None:
        return 1

    entries = marketplace.get("plugins") or [{}]
    names = {plugin.get("name"), marketplace.get("name"), entries[0].get("name")}
    if len(names) != 1 or None in names:
        rendered = sorted(map(str, names))
        print(f"manifests disagree on the package name: {rendered}", file=sys.stderr)
        failures += 1

    if entries[0].get("source") != "./":
        print("marketplace: the plugin source must be ./ so it ships this tree", file=sys.stderr)
        failures += 1

    declared = plugin.get("skills") or []
    if not declared:
        print("plugin: no skills paths declared", file=sys.stderr)
        failures += 1
    for entry in declared:
        target = ROOT / entry[2:]
        if not entry.startswith("./") or not target.is_dir():
            print(f"plugin: skills path {entry!r} is not a directory in the repo", file=sys.stderr)
            failures += 1
            continue
        children = [child for child in target.iterdir() if child.is_dir()]
        if not any((child / "SKILL.md").is_file() for child in children):
            print(f"plugin: skills path {entry!r} holds no skill", file=sys.stderr)
            failures += 1
    covered = {(ROOT / entry[2:]).resolve() for entry in declared if entry.startswith("./")}
    for group in sorted(p for p in SKILLS.iterdir() if p.is_dir()):
        if group.resolve() not in covered:
            print(f"plugin: group {group.name!r} is not in the skills list", file=sys.stderr)
            failures += 1

    groupings = page.get("groupings") or []
    listed = [name for grouping in groupings for name in grouping.get("skills") or []]
    for name in sorted(set(listed) - slugs):
        print(f"skills.sh: groups unknown skill {name!r}", file=sys.stderr)
        failures += 1
    for name in sorted(slugs - set(listed)):
        print(f"skills.sh: skill {name!r} is in no group", file=sys.stderr)
        failures += 1
    duplicates = {name for name in listed if listed.count(name) > 1}
    for name in sorted(duplicates):
        print(f"skills.sh: skill {name!r} is in two groups", file=sys.stderr)
        failures += 1
    return failures


def main():
    failures = 0
    names = set()
    groups = sorted(p for p in SKILLS.iterdir() if p.is_dir())
    for group in groups:
        if group.name in RESERVED_DIRS:
            print(f"{group.name}: reserved group name, skills there are not discovered", file=sys.stderr)
            failures += 1
    for skill in sorted(child for group in groups for child in group.iterdir() if child.is_dir()):
        file = skill / "SKILL.md"
        if skill.name in RESERVED_DIRS:
            print(f"{skill.name}: reserved skill name, not discovered", file=sys.stderr)
            failures += 1
        if not file.is_file():
            print(f"{skill.name}: missing SKILL.md", file=sys.stderr)
            failures += 1
            continue
        text = file.read_text(encoding="utf-8")
        try:
            meta = frontmatter(text)
        except SystemExit as error:
            print(f"{skill.name}: {error}", file=sys.stderr)
            failures += 1
            continue
        if meta.get("name") != skill.name:
            print(f"{skill.name}: name is {meta.get('name')!r}", file=sys.stderr)
            failures += 1
        if not meta.get("description") or len(meta["description"]) < 20:
            print(f"{skill.name}: description is too short", file=sys.stderr)
            failures += 1
        if skill.name in names:
            print(f"{skill.name}: duplicate name", file=sys.stderr)
            failures += 1
        names.add(skill.name)
        manual = str(meta.get("disable-model-invocation", "")).lower() == "true"
        codex = skill / "agents/openai.yaml"
        if manual and not codex.is_file():
            print(f"{skill.name}: manual-only but no agents/openai.yaml", file=sys.stderr)
            failures += 1
    failures += check_paths()
    failures += check_manifests(names)
    if failures:
        return 1
    print(f"skills ok: {len(names)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
