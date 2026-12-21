#!/usr/bin/env python3
"""Report what each skill is made of, so a refactor starts from data.

Not a linter: `check-skills.py` already enforces the rules that can fail a
build. This prints the shape of the library — size, description length, and
which of the parts that make a skill maintainable are present.

Exit code is 0 unless a hard expectation is violated, so it can sit in CI
later without blocking on taste.

Usage: scripts/audit-skills.py [--json]
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"

GOTCHAS = re.compile(r"^#+.*\b(gotcha|jebakan|pitfall)", re.IGNORECASE | re.MULTILINE)
DESCRIPTION = re.compile(r"^description:\s*(.*?)(?=^\w|\Z)", re.S | re.MULTILINE)

# A manual-only skill is chosen by the owner, so its description does not carry
# the selection burden and a short one is fine.
MIN_DESCRIPTION = 120
MAX_LINES = 200


def frontmatter(text):
    """The YAML block only; a skill may mention a field in its prose."""
    if not text.startswith("---\n"):
        return ""
    end = text.find("\n---", 4)
    return text[4:end] if end != -1 else ""


def audit(skill):
    text = (skill / "SKILL.md").read_text(encoding="utf-8")
    match = DESCRIPTION.search(text)
    description = " ".join(match.group(1).replace(">-", "").split()) if match else ""
    manual = re.search(
        r"^disable-model-invocation:\s*true", frontmatter(text), re.MULTILINE
    ) is not None
    lines = len(text.splitlines())
    return {
        "group": skill.parent.name,
        "slug": skill.name,
        "lines": lines,
        "description": len(description),
        "manual": manual,
        "references": (skill / "references").is_dir(),
        "scripts": (skill / "scripts").is_dir(),
        "evals": (skill / "evals").is_dir(),
        "gotchas": bool(GOTCHAS.search(text)),
        "long": lines > MAX_LINES,
        "thin_description": not manual and len(description) < MIN_DESCRIPTION,
    }


def main(argv):
    rows = [
        audit(path.parent)
        for path in sorted(SKILLS.rglob("SKILL.md"))
        if "__pycache__" not in str(path)
    ]

    if "--json" in argv:
        print(json.dumps(rows, indent=2))
        return 0

    print(f"{'group':8s} {'skill':22s} {'lines':>5s} {'desc':>5s}  ref scr evl got  flags")
    for row in rows:
        flags = " ".join(
            name
            for name, on in (
                ("LONG", row["long"]),
                ("THIN", row["thin_description"]),
                ("MANUAL", row["manual"]),
            )
            if on
        )
        print(
            f"{row['group']:8s} {row['slug']:22s} {row['lines']:5d} {row['description']:5d}"
            f"  {'y' if row['references'] else '-'}   {'y' if row['scripts'] else '-'}   "
            f"{'y' if row['evals'] else '-'}   {'y' if row['gotchas'] else '-'}   {flags}"
        )

    total = len(rows)
    print(f"\n{total} skills")
    for label, key in (
        ("with references", "references"),
        ("with scripts", "scripts"),
        ("with evals", "evals"),
        ("with gotchas", "gotchas"),
    ):
        count = sum(1 for row in rows if row[key])
        print(f"  {label:16s} {count:2d}/{total}")
    thin = [row["slug"] for row in rows if row["thin_description"]]
    long = [row["slug"] for row in rows if row["long"]]
    if thin:
        print(f"  thin description  {', '.join(thin)}")
    if long:
        print(f"  over {MAX_LINES} lines    {', '.join(long)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
