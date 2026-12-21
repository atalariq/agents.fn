#!/usr/bin/env python3
"""Pack each skill into the archive the web chat apps accept.

Claude, ChatGPT and Gemini take one skill at a time and want the skill folder at
the top of the ZIP, so the archive holds `<slug>/SKILL.md` rather than a bare
`SKILL.md`. The file name is the slug, which is what every host keys on.

Refuses a skill that a host would reject: a file type Gemini blocks, more than
the file count it allows, or a size over the limit. It also refuses a skill whose
text points at another skill's directory, because the archive is uploaded on its
own and that path will not exist. Run it after editing a skill; the archives
are build output and are not committed.
"""

import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
OUT = ROOT / "dist" / "skills"

# Gemini Apps rejects an upload that contains one of these, so a host-neutral
# bundle cannot carry them.
BLOCKED_SUFFIXES = {
    ".cs",
    ".jsx",
    ".kt",
    ".kts",
    ".php",
    ".r",
    ".rb",
    ".scala",
    ".sql",
    ".swift",
    ".ts",
    ".tsx",
}
# Junk a scanner or an editor leaves behind.
SKIP_NAMES = {".DS_Store", "__pycache__"}
MAX_FILES = 100
MAX_BYTES = 100 * 1024 * 1024


def skill_dirs():
    for group in sorted(p for p in SKILLS.iterdir() if p.is_dir()):
        for skill in sorted(p for p in group.iterdir() if p.is_dir()):
            if (skill / "SKILL.md").is_file():
                yield skill


# A backticked path whose first segment is a skill slug, e.g.
# `placement/references/workspace.md`. A path starting with `references/`,
# `scripts/` or `skills/` is internal and does not match, because those are not
# slugs.
FOREIGN_PATH = re.compile(r"`([a-z0-9][a-z0-9-]*)/[^`\n]+`")


def cross_references(slugs):
    """Backticked paths in one skill's text that point at another skill."""
    problems = []
    for skill in skill_dirs():
        for path in sorted(skill.rglob("*.md")):
            for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                for match in FOREIGN_PATH.finditer(line):
                    slug = match.group(1)
                    if slug in slugs and slug != skill.name:
                        problems.append((skill.name, path.relative_to(skill), number, slug))
    return problems


def packed_files(skill):
    files = []
    for path in sorted(skill.rglob("*")):
        if not path.is_file() or path.is_symlink():
            continue
        if any(part in SKIP_NAMES for part in path.relative_to(skill).parts):
            continue
        if path.suffix in BLOCKED_SUFFIXES:
            raise SystemExit(
                f"{skill.name}: {path.relative_to(skill)} is a file type Gemini rejects"
            )
        files.append(path)
    return files


def write_archive(skill, files):
    OUT.mkdir(parents=True, exist_ok=True)
    target = OUT / f"{skill.name}.zip"
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in files:
            info = zipfile.ZipInfo(f"{skill.name}/{path.relative_to(skill).as_posix()}")
            info.date_time = (1980, 1, 1, 0, 0, 0)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, path.read_bytes())
    return target


def main():
    slugs = {skill.name for skill in skill_dirs()}
    problems = cross_references(slugs)
    if problems:
        for name, path, number, slug in problems:
            print(
                f"{name}: {path}:{number} reads `{slug}/` — a bundle is uploaded on "
                f"its own, so a path into another skill will not resolve. Reference "
                f"the other skill by name, or move the file into this skill.",
                file=sys.stderr,
            )
        return 1

    if OUT.exists():
        for stale in OUT.glob("*.zip"):
            stale.unlink()
    count = 0
    total = 0
    for skill in skill_dirs():
        files = packed_files(skill)
        size = sum(path.stat().st_size for path in files)
        if len(files) > MAX_FILES:
            raise SystemExit(f"{skill.name}: {len(files)} files, Gemini allows {MAX_FILES}")
        if size > MAX_BYTES:
            raise SystemExit(f"{skill.name}: {size} bytes, Gemini allows {MAX_BYTES}")
        write_archive(skill, files)
        count += 1
        total += size
    print(f"bundles ok: {count} skills, {total} bytes into {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
