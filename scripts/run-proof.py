#!/usr/bin/env python3
"""Run the proof table of a plan and report an exit code per row.

`writing-plans` asks every plan for a Proof table: where to run it, the
procedure, and the result that separates a correct outcome from a plausible
wrong one. This script runs the procedures.

A row passes when its command exits zero. The pass-condition column is prose, so
it is printed for the reader but never graded here: claiming to judge it would
turn a check into a guess. A row whose procedure is empty, or says manual, is
reported as MANUAL and never counted as a pass.

Usage: scripts/run-proof.py <plan.md> [--only N] [--dry-run]

Refuses a table it cannot read rather than running half of it.
"""

import argparse
import os
import re
import subprocess
import time
from pathlib import Path

HEADING = re.compile(r"^#{1,6}\s*(?:.*\bproof\b.*)$", re.IGNORECASE)
ANY_HEADING = re.compile(r"^#{1,6}\s")
RUN_FROM = "run from"
# The command column answers to more than one name, because a single-repository
# plan usually writes "Check" and leaves the directory implicit.
COMMAND_COLUMNS = ("procedure", "check", "command")


def cells(line):
    stripped = line.strip()
    if not stripped.startswith("|"):
        return None
    # `\|` is a literal pipe inside a Markdown table cell, so split on pipes
    # that are not escaped and put the escaped ones back.
    parts = re.split(r"(?<!\\)\|", stripped.strip("|"))
    return [part.strip().replace("\\|", "|") for part in parts]


def git_root(start):
    """The nearest directory at or above start that holds a .git entry."""
    for path in [start, *start.parents]:
        if (path / ".git").exists():
            return path
    return None


def unquote(value):
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] == "`":
        value = value[1:-1]
    return value.strip()


def find_table(lines, default_cwd):
    """The first table under the first heading that mentions proof."""
    start = None
    for index, line in enumerate(lines):
        if HEADING.match(line):
            start = index + 1
            break
    if start is None:
        raise SystemExit("no heading mentions 'proof'")

    for index in range(start, len(lines)):
        if ANY_HEADING.match(lines[index]):
            break
        row = cells(lines[index])
        if row is None:
            continue
        header = [cell.lower() for cell in row]
        command_index = next(
            (header.index(name) for name in COMMAND_COLUMNS if name in header), None
        )
        if command_index is None:
            raise SystemExit(
                "the proof table needs a command column, one of: "
                + ", ".join(COMMAND_COLUMNS)
                + "; found: "
                + ", ".join(row)
            )
        cwd_index = header.index(RUN_FROM) if RUN_FROM in header else None
        rows = []
        for body in lines[index + 2 :]:
            row = cells(body)
            if row is None:
                break
            if all(set(cell) <= set("-: ") and cell for cell in row):
                continue
            rows.append(row)
        print(f"proof table for {default_cwd}; directory column: " + ("yes" if cwd_index is not None else "no, using the repository root above"))
        return cwd_index, command_index, rows
    raise SystemExit("the proof heading holds no table")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Run a plan's proof table.")
    parser.add_argument("plan", type=Path)
    parser.add_argument("--only", type=int, help="run one row by its 1-based number")
    parser.add_argument("--dry-run", action="store_true", help="print without running")
    args = parser.parse_args(argv)

    if not args.plan.is_file():
        raise SystemExit(f"{args.plan}: not a file")

    lines = args.plan.read_text(encoding="utf-8").splitlines()
    # A plan that names no directory is read from the nearest repository root,
    # which is printed so the choice is visible rather than guessed at.
    default_cwd = str(git_root(args.plan.parent.resolve()) or args.plan.parent.resolve())
    cwd_index, cmd_index, rows = find_table(lines, default_cwd)
    if not rows:
        raise SystemExit("the proof table has no rows")

    failed = 0
    manual = 0
    ran = 0

    for number, row in enumerate(rows, 1):
        if args.only and number != args.only:
            continue
        where = unquote(row[cwd_index]) if cwd_index is not None and cwd_index < len(row) else ""
        command = unquote(row[cmd_index]) if cmd_index < len(row) else ""
        label = f"[{number}] {where or '(no directory)'} :: {command or '(empty)'}"

        if not command or "manual" in command.lower():
            print(f"MANUAL  {label}")
            manual += 1
            continue
        if args.dry_run:
            print(f"WOULD   {label}")
            continue

        cwd = os.path.expanduser(where) if where else default_cwd
        if not os.path.isdir(cwd):
            print(f"FAIL    {label}\n        {cwd} is not a directory")
            failed += 1
            continue

        started = time.monotonic()
        result = subprocess.run(["bash", "-c", command], cwd=cwd)
        took = time.monotonic() - started
        ran += 1
        if result.returncode == 0:
            print(f"PASS    {label}  ({took:.1f}s)")
        else:
            print(f"FAIL    {label}  (exit {result.returncode}, {took:.1f}s)")
            failed += 1

    print(f"\n{ran} run, {failed} failed, {manual} manual")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
