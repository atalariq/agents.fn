#!/usr/bin/env python3
"""Measure whether a skill's description fires on the prompts it should.

Runs each query in `evals/description.json` through a headless agent session and
records the trigger rate: how many runs loaded the skill. A positive passes when
the rate is above 0.5 and a negative passes when it is below, which is the
method in `writing-skills/references/description-evals.md`.

Detection is behavioural, not stylistic: a run triggered when the session read a
file inside the skill's own directory. Inferring it from the wording of an
answer is how a test starts lying.

Usage:
  scripts/eval-descriptions.py skills/writing/prose-edit [--runs 3] [--limit N]
                                 [--model openai/gpt-6.2-sol:medium] [--dry-run]
                                 [--skills-dir PATH]

`--skills-dir` is the tree the headless session loads skills from (default: this
repository's skills/), so a skill outside the repository can be measured too.

This spends money on every run. `--dry-run` lists the queries and exits.
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SKILLS = REPO / "skills"
DEFAULT_MODEL = "deepseek/deepseek-flash:high"
THRESHOLD = 0.5


def queries_for(skill):
    path = skill / "evals" / "description.json"
    if not path.is_file():
        raise SystemExit(f"{path}: no query set; see references/description-evals.md")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise SystemExit(f"{path}: {error}") from error
    if not isinstance(data, list) or not data:
        raise SystemExit(f"{path}: expected a non-empty list of queries")
    for entry in data:
        if "query" not in entry or "should_trigger" not in entry:
            raise SystemExit(f"{path}: every entry needs query and should_trigger")
    return data


def triggered(stdout, slug):
    """True when the session read a file inside this skill's directory."""
    marker = f"/{slug}/"
    for line in stdout.splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if event.get("type") != "tool_execution_start":
            continue
        path = (event.get("args") or {}).get("path") or ""
        if marker in path:
            return True
    return False


def display_path(path):
    """Repository-relative when inside the repository, absolute otherwise."""
    try:
        return path.relative_to(REPO)
    except ValueError:
        return path


def run_once(query, model, skills_dir=SKILLS):
    command = [
        "pi",
        "-p",
        query,
        "--mode",
        "json",
        "--no-session",
        "--no-skills",
        "--skill",
        str(skills_dir),
        "--model",
        model,
    ]
    result = subprocess.run(command, capture_output=True, text=True, timeout=900)
    return result.stdout


def main(argv=None):
    parser = argparse.ArgumentParser(description="Measure a skill description's trigger rate.")
    parser.add_argument("skill", type=Path, help="path to one skill directory")
    parser.add_argument("--runs", type=int, default=3)
    parser.add_argument("--limit", type=int, help="only the first N queries")
    parser.add_argument("--only", type=int, help="only the Nth query, 1-based")
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument(
        "--skills-dir",
        type=Path,
        default=SKILLS,
        help="skill tree the session loads (default: the repository's skills/)",
    )
    args = parser.parse_args(argv)

    skill = args.skill.resolve()
    if not (skill / "SKILL.md").is_file():
        raise SystemExit(f"{skill}: not a skill directory")
    slug = skill.name
    skills_dir = args.skills_dir.resolve()
    if not skills_dir.is_dir():
        raise SystemExit(f"{skills_dir}: --skills-dir is not a directory")
    queries = queries_for(skill)
    if args.only:
        if not 1 <= args.only <= len(queries):
            raise SystemExit(f"--only {args.only} is outside 1..{len(queries)}")
        queries = [queries[args.only - 1]]
    elif args.limit:
        queries = queries[: args.limit]

    print(f"{slug}: {len(queries)} queries x {args.runs} runs on {args.model}")
    if args.dry_run:
        for entry in queries:
            want = "should fire" if entry["should_trigger"] else "should not fire"
            print(f"  [{want}] {entry['query'][:90]}")
        return 0

    failures = 0
    results = []
    for index, entry in enumerate(queries, 1):
        hits = 0
        for _ in range(args.runs):
            if triggered(run_once(entry["query"], args.model, skills_dir), slug):
                hits += 1
        rate = hits / args.runs
        wanted = entry["should_trigger"]
        ok = rate > THRESHOLD if wanted else rate < THRESHOLD
        if not ok:
            failures += 1
        results.append(
            {"query": entry["query"], "should_trigger": wanted, "hits": hits, "rate": rate, "pass": ok}
        )
        print(
            f"{'PASS' if ok else 'FAIL'}  {index:2d}/{len(queries)}  rate {rate:.2f}  "
            f"{'fire' if wanted else 'not'}  {entry['query'][:70]}"
        )

    out = skill / "evals" / "description-results.json"
    out.write_text(json.dumps(results, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"\n{len(results) - failures}/{len(results)} queries pass; wrote {display_path(out)}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
