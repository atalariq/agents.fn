#!/usr/bin/env python3
"""Validate the skill library without a YAML dependency.

Checks the directory/name match, a non-empty front-loaded description, and that
every manual-only skill also carries the Codex policy file. Exits non-zero on
the first broken skill so CI can fail fast.

It also rejects a plain scalar containing `: `. Pi parses frontmatter as YAML,
where `description: a plan: b` is a nested mapping and the whole skill is
dropped with a parse warning, so the check catches what a textual reader cannot.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "modules/skills"


def frontmatter(text):
    if not text.startswith("---\n"):
        raise SystemExit("missing frontmatter")
    end = text.find("\n---", 4)
    if end == -1:
        raise SystemExit("unterminated frontmatter")
    block = text[4:end].splitlines()
    data = {}
    key = None
    for line in block:
        if line.startswith((" ", "\t")) and key:
            if ": " in line:
                raise SystemExit(f"unquoted ': ' in {key} continuation; quote the value")
            data[key] += " " + line.strip()
            continue
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        key = key.strip()
        if ": " in value and not value.lstrip().startswith(('"', "'")):
            raise SystemExit(
                f"unquoted ': ' in {key}; YAML reads it as a nested mapping and Pi drops the skill"
            )
        data[key] = value.strip().strip('"').strip("'")
    return data


def main():
    failures = 0
    names = set()
    groups = sorted(p for p in SKILLS.iterdir() if p.is_dir())
    for skill in sorted(child for group in groups for child in group.iterdir() if child.is_dir()):
        file = skill / "SKILL.md"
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
    if failures:
        return 1
    print(f"skills ok: {len(names)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
