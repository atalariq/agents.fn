#!/usr/bin/env python3
"""Benchmark opencode-go models against the repository's fixed probe corpus.

Usage:
  scripts/model-bench.py --list
  scripts/model-bench.py --check-corpus
  scripts/model-bench.py --dry-run --models opencode-go/deepseek-v4.1-flash:high --only writing
  scripts/model-bench.py --models opencode-go/deepseek-v4.1-flash:high --budget 5 --pi pi

Each probe lives in bench/probes/<domain>/<slug>/ and holds probe.json,
prompt.md, optional input/ files, check.py for deterministic gates, and an
optional rubric.md for the judge. A real run requires --budget, never edits
project configuration, and writes a dated JSON and Markdown report under
--out-dir (bench/runs by default).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import uuid
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]


def _load_lib():
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    import bench.lib.checks as bench_checks
    import bench.lib.pievents as bench_events

    return bench_checks, bench_events


checks, pievents = _load_lib()

PROBES = ROOT / "bench" / "probes"
DEFAULT_BASELINE = "openai/gpt-6.1-terra:medium"
DEFAULT_JUDGE = "openai/gpt-6.2-sol:high"
DEFAULT_THINKING = "high"
DEFAULT_OUT = ROOT / "bench" / "runs"
DEFAULT_JOBS = max(1, min(8, os.cpu_count() or 1))
DEFAULT_TIMEOUT = 600.0
CHECK_TIMEOUT = 900


def resolve_inside(base: Path, rel: str) -> Path:
    root = base.resolve()
    candidate = (root / rel).resolve()
    if candidate != root and root not in candidate.parents:
        raise ValueError(f"{base}: {rel!r} escapes its directory")
    return candidate


def rubric_items(text: str) -> list[str]:
    items = []
    for line in text.splitlines():
        match = re.match(r"^\s*[-*]\s+(.+?)\s*$", line)
        if match:
            items.append(match.group(1))
    return items


def load_probe(path: Path) -> dict[str, Any]:
    manifest = path / "probe.json"
    if not manifest.is_file():
        raise ValueError(f"{path}: missing probe.json")
    try:
        data = json.loads(manifest.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise ValueError(f"{manifest}: {error}") from error
    if not isinstance(data, dict):
        raise ValueError(f"{manifest}: expected an object")
    domain = path.parent.name
    expected_id = f"{domain}/{path.name}"
    if data.get("id") != expected_id:
        raise ValueError(f"{manifest}: id must be {expected_id!r}")
    if data.get("domain") != domain:
        raise ValueError(f"{manifest}: domain must be {domain!r}")
    if data.get("label") not in ("constructed", "real"):
        raise ValueError(f"{manifest}: label must be constructed or real")
    prompt_rel = data.get("prompt")
    if not isinstance(prompt_rel, str):
        raise ValueError(f"{manifest}: prompt must be a path")
    prompt_path = resolve_inside(path, prompt_rel)
    if not prompt_path.is_file():
        raise ValueError(f"{manifest}: prompt file is missing")
    checks_rel = data.get("checks")
    if not isinstance(checks_rel, str):
        raise ValueError(f"{manifest}: checks must be a path")
    checks_path = resolve_inside(path, checks_rel)
    if not checks_path.is_file():
        raise ValueError(f"{manifest}: checks file is missing")
    inputs = data.get("input") or []
    if not isinstance(inputs, list) or not all(isinstance(item, str) for item in inputs):
        raise ValueError(f"{manifest}: input must be a list of paths")
    input_root = (path / "input").resolve()
    for rel in inputs:
        candidate = resolve_inside(input_root, rel)
        if not candidate.exists():
            raise ValueError(f"{manifest}: input {rel!r} is missing")
    prompt_text = prompt_path.read_text(encoding="utf-8")
    clipboard = data.get("clipboard")
    if clipboard is not None:
        if not isinstance(clipboard, str):
            raise ValueError(f"{manifest}: clipboard must be a path inside input/")
        if not resolve_inside(input_root, clipboard).is_file():
            raise ValueError(f"{manifest}: clipboard image {clipboard!r} is missing")
        if "{{clipboard}}" not in prompt_text:
            raise ValueError(f"{manifest}: prompt has no {{clipboard}} placeholder")
    rubric: list[str] = []
    rubric_rel = data.get("rubric")
    if rubric_rel is not None:
        if not isinstance(rubric_rel, str):
            raise ValueError(f"{manifest}: rubric must be a path")
        rubric_path = resolve_inside(path, rubric_rel)
        if not rubric_path.is_file():
            raise ValueError(f"{manifest}: rubric file is missing")
        rubric = rubric_items(rubric_path.read_text(encoding="utf-8"))
        if not rubric:
            raise ValueError(f"{manifest}: rubric has no items")
    artifacts = data.get("judge_artifacts") or []
    if not isinstance(artifacts, list) or not all(isinstance(item, str) for item in artifacts):
        raise ValueError(f"{manifest}: judge_artifacts must be a list of paths")
    runs = data.get("runs", 1)
    if isinstance(runs, bool) or not isinstance(runs, int) or runs < 1:
        raise ValueError(f"{manifest}: runs must be a positive integer")
    return {
        "id": expected_id,
        "domain": domain,
        "label": data["label"],
        "source": str(data.get("source", "")),
        "path": path,
        "prompt": prompt_text,
        "clipboard": clipboard,
        "checks_rel": checks_rel,
        "input": inputs,
        "has_input_dir": input_root.is_dir(),
        "rubric": rubric,
        "runs": runs,
        "judge_artifacts": artifacts,
    }


def load_corpus(probes_root: Path) -> list[dict[str, Any]]:
    if not probes_root.is_dir():
        raise ValueError(f"{probes_root}: probes directory not found")
    probes = []
    for path in sorted(p for p in probes_root.glob("*/*") if p.is_dir()):
        probes.append(load_probe(path))
    if not probes:
        raise ValueError(f"{probes_root}: no probes found")
    return probes


def normalize_model(spec: str, thinking: str) -> str:
    spec = spec.strip()
    if not spec or "/" not in spec:
        raise ValueError(f"model {spec!r} must look like provider/model[:thinking]")
    _provider, tail = spec.split("/", 1)
    if ":" not in tail:
        spec = f"{spec}:{thinking}"
    return spec


def resolve_models(args: argparse.Namespace) -> list[str]:
    if args.models:
        specs = [
            normalize_model(item, args.thinking)
            for item in args.models.split(",")
            if item.strip()
        ]
        if not specs:
            raise ValueError("--models named no model")
        return list(dict.fromkeys(specs))
    try:
        result = subprocess.run(
            [args.pi, "--list-models", "opencode-go"],
            capture_output=True,
            text=True,
            timeout=120,
        )
    except FileNotFoundError as error:
        raise RuntimeError(f"pi not found: {args.pi}") from error
    if result.returncode != 0:
        raise RuntimeError(f"pi --list-models failed: {result.stderr.strip()[:200]}")
    models = []
    for line in result.stdout.splitlines():
        parts = line.split()
        if len(parts) < 2 or parts[0] != "opencode-go":
            continue
        models.append(normalize_model(f"opencode-go/{parts[1]}", args.thinking))
    return list(dict.fromkeys(models))


def matches_only(probe: dict[str, Any], only: str) -> bool:
    only = only.strip()
    return (
        probe["id"] == only
        or probe["domain"] == only
        or probe["id"].startswith(only + "/")
    )


def copy_inputs(probe: dict[str, Any], workdir: Path) -> None:
    if not probe["has_input_dir"]:
        return
    input_root = probe["path"] / "input"
    if probe["input"]:
        for rel in probe["input"]:
            source = (input_root / rel).resolve()
            target = workdir / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            if source.is_dir():
                shutil.copytree(source, target, dirs_exist_ok=True)
            else:
                shutil.copy2(source, target)
    else:
        shutil.copytree(input_root, workdir, dirs_exist_ok=True)


def run_command(
    command: list[str], cwd: Path, timeout: float
) -> tuple[int, str, str, bool, float]:
    started = time.monotonic()
    try:
        result = subprocess.run(
            command, cwd=str(cwd), capture_output=True, text=True, timeout=timeout
        )
        return result.returncode, result.stdout, result.stderr, False, time.monotonic() - started
    except subprocess.TimeoutExpired as error:
        stdout = error.stdout or ""
        stderr = error.stderr or ""
        if isinstance(stdout, bytes):
            stdout = stdout.decode("utf-8", "replace")
        if isinstance(stderr, bytes):
            stderr = stderr.decode("utf-8", "replace")
        return 124, stdout, stderr, True, time.monotonic() - started
    except FileNotFoundError as error:
        raise RuntimeError(f"command not found: {command[0]}") from error


def pi_command(pi: str, prompt: str, model: str, *, judge: bool) -> list[str]:
    command = [
        pi,
        "-p",
        prompt,
        "--mode",
        "json",
        "--no-session",
        "--no-extensions",
        "--no-mcp",
        "--no-context-files",
        "--no-skills",
    ]
    if judge:
        command.append("--no-tools")
    else:
        command.extend(["--skill", str(ROOT / "skills")])
    command.extend(["--model", model])
    return command


def run_probe_checks(
    probe: dict[str, Any],
    workdir: Path,
    events_path: Path,
    final_path: Path,
    model: str,
    run_index: int,
) -> list[dict[str, Any]]:
    env = os.environ.copy()
    env.update(
        {
            "MB_REPO": str(ROOT),
            "MB_PROBE_DIR": str(probe["path"]),
            "MB_WORKDIR": str(workdir),
            "MB_EVENTS": str(events_path),
            "MB_FINAL": str(final_path),
            "MB_MODEL": model,
            "MB_RUN": str(run_index),
        }
    )
    previous = env.get("PYTHONPATH")
    env["PYTHONPATH"] = f"{ROOT}{os.pathsep}{previous}" if previous else str(ROOT)
    try:
        result = subprocess.run(
            [sys.executable, str(probe["path"] / probe["checks_rel"])],
            cwd=str(probe["path"]),
            env=env,
            capture_output=True,
            text=True,
            timeout=CHECK_TIMEOUT,
        )
    except subprocess.TimeoutExpired:
        return [
            {
                "name": "checks_timeout",
                "pass": False,
                "detail": f"check.py exceeded {CHECK_TIMEOUT}s",
            }
        ]
    if result.returncode != 0:
        detail = (result.stderr or result.stdout).strip()[:400]
        return [
            {
                "name": "checks_error",
                "pass": False,
                "detail": f"check.py exited {result.returncode}: {detail}",
            }
        ]
    try:
        data = json.loads(result.stdout)
    except json.JSONDecodeError as error:
        return [
            {
                "name": "checks_error",
                "pass": False,
                "detail": f"check.py json invalid: {error}",
            }
        ]
    if not isinstance(data, dict) or not isinstance(data.get("checks"), list):
        return [
            {
                "name": "checks_error",
                "pass": False,
                "detail": 'check.py must print {"checks": [...]}',
            }
        ]
    normalized = []
    for item in data["checks"]:
        if not isinstance(item, dict) or "name" not in item or "pass" not in item:
            return [
                {
                    "name": "checks_error",
                    "pass": False,
                    "detail": "a check entry lacks name or pass",
                }
            ]
        normalized.append(
            {
                "name": str(item["name"]),
                "pass": bool(item["pass"]),
                "detail": str(item.get("detail", ""))[:400],
            }
        )
    return normalized


def judge_prompt(probe: dict[str, Any], final_text: str, workdir: Path) -> str:
    lines = [
        "Grade one response against the fixed rubric. Return JSON only:",
        '{"items":[{"id":"item-1","pass":true,"reason":"short reason"}]}',
        "",
        "## Task",
        probe["prompt"].strip(),
        "",
        "## Rubric",
    ]
    for index, item in enumerate(probe["rubric"], 1):
        lines.append(f"- item-{index}: {item}")
    lines.extend(["", "## Response", final_text.strip() or "(empty)"])
    work_root = workdir.resolve()
    for rel in probe["judge_artifacts"]:
        artifact = (work_root / rel).resolve()
        if work_root not in artifact.parents or not artifact.is_file():
            continue
        content = artifact.read_text(encoding="utf-8", errors="replace")
        lines.extend(["", f"## Artifact: {rel}", content[:20000]])
    return "\n".join(lines)


def parse_judge(text: str, count: int) -> list[dict[str, Any]]:
    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end <= start:
        raise ValueError("judge returned no JSON object")
    try:
        data = json.loads(text[start : end + 1])
    except json.JSONDecodeError as error:
        raise ValueError(f"judge JSON invalid: {error}") from error
    if not isinstance(data, dict) or not isinstance(data.get("items"), list):
        raise ValueError("judge JSON lacks an items list")
    items = []
    seen = set()
    for entry in data["items"]:
        if not isinstance(entry, dict):
            raise ValueError("judge item is not an object")
        ident = entry.get("id")
        passed = entry.get("pass")
        if not isinstance(ident, str) or not isinstance(passed, bool):
            raise ValueError("judge item needs a string id and boolean pass")
        seen.add(ident)
        items.append(
            {"id": ident, "pass": passed, "reason": str(entry.get("reason", ""))[:300]}
        )
    expected = {f"item-{index}" for index in range(1, count + 1)}
    if not expected.issubset(seen):
        raise ValueError("judge did not answer every rubric item")
    return items


def run_judge(
    probe: dict[str, Any],
    final_text: str,
    workdir: Path,
    args: argparse.Namespace,
    judge_model: str,
) -> tuple[dict[str, Any], float]:
    prompt = judge_prompt(probe, final_text, workdir)
    cost = 0.0
    last_error = "judge was not called"
    for _attempt in (1, 2):
        code, stdout, stderr, timed_out, _ = run_command(
            pi_command(args.pi, prompt, judge_model, judge=True), workdir, args.timeout
        )
        events = pievents.parse_events(stdout)
        cost += pievents.total_cost(events)
        if timed_out or code != 0:
            last_error = f"judge exited {code} (timeout={timed_out}): {stderr.strip()[:200]}"
            continue
        try:
            items = parse_judge(pievents.final_text(events), len(probe["rubric"]))
        except ValueError as error:
            last_error = str(error)
            continue
        return {"items": items}, cost
    return {"items": [], "error": last_error}, cost


def execute_run(
    probe: dict[str, Any],
    model: str,
    run_index: int,
    args: argparse.Namespace,
    judge_model: str | None,
) -> dict[str, Any]:
    clipboard_path: Path | None = None
    with tempfile.TemporaryDirectory(prefix="model-bench-") as tmp:
        try:
            root = Path(tmp)
            workdir = root / "work"
            workdir.mkdir()
            copy_inputs(probe, workdir)
            prompt = probe["prompt"]
            if probe.get("clipboard"):
                clipboard_path = Path(tempfile.gettempdir()) / (
                    f"pi-clipboard-{uuid.uuid4()}.png"
                )
                shutil.copy2(probe["path"] / "input" / probe["clipboard"], clipboard_path)
                prompt = prompt.replace("{{clipboard}}", str(clipboard_path))
            command = pi_command(args.pi, prompt, model, judge=False)
            exit_code, stdout, stderr, timed_out, duration = run_command(
                command, workdir, args.timeout
            )
            events_path = root / "events.jsonl"
            events_path.write_text(stdout, encoding="utf-8")
            events = pievents.parse_events(stdout)
            final_text = pievents.final_text(events)
            final_path = root / "final.txt"
            final_path.write_text(final_text, encoding="utf-8")
            cost = pievents.total_cost(events)
            checks_list: list[dict[str, Any]] = []
            error = None
            if timed_out:
                error = f"pi timed out after {args.timeout}s"
                checks_list.append({"name": "pi_exit", "pass": False, "detail": error})
            elif exit_code != 0:
                error = f"pi exited {exit_code}: {stderr.strip()[:300]}"
                checks_list.append({"name": "pi_exit", "pass": False, "detail": error})
            else:
                checks_list.append({"name": "pi_exit", "pass": True, "detail": ""})
            assistant_problem = None if timed_out else pievents.assistant_error(events)
            if error is None and assistant_problem is not None:
                error = assistant_problem
            checks_list.append(
                {
                    "name": "pi_response",
                    "pass": assistant_problem is None,
                    "detail": assistant_problem or "",
                }
            )
            leaks = checks.leak_findings(final_text)
            checks_list.append(
                {"name": "no_leak", "pass": not leaks, "detail": "; ".join(leaks)[:400]}
            )
            if not timed_out and assistant_problem is None:
                checks_list.extend(
                    run_probe_checks(probe, workdir, events_path, final_path, model, run_index)
                )
            rubric = None
            if probe["rubric"] and judge_model and assistant_problem is None:
                rubric, judge_cost = run_judge(
                    probe, final_text, workdir, args, judge_model
                )
                cost += judge_cost
            return {
                "model": model,
                "probe": probe["id"],
                "domain": probe["domain"],
                "run": run_index,
                "exit_code": exit_code,
                "duration_s": round(duration, 2),
                "gate_pass": all(item["pass"] for item in checks_list),
                "checks": checks_list,
                "rubric": rubric,
                "rubric_total": len(probe["rubric"]),
                "cost": round(cost, 6),
                "error": error,
            }
        finally:
            if clipboard_path is not None:
                clipboard_path.unlink(missing_ok=True)


def run_matrix(
    probes: list[dict[str, Any]],
    models: list[str],
    args: argparse.Namespace,
    judge_model: str | None,
) -> tuple[list[dict[str, Any]], float, str | None]:
    tasks = []
    for probe in probes:
        runs = args.runs if args.runs is not None else probe["runs"]
        for model in models:
            for index in range(1, runs + 1):
                tasks.append((len(tasks), probe, model, index))
    total = len(tasks)
    completed: dict[int, dict[str, Any]] = {}
    spent = 0.0
    stopped: str | None = None

    def record(position: int, entry: dict[str, Any]) -> None:
        nonlocal spent, stopped
        completed[position] = entry
        spent += entry["cost"]
        print(
            f"[{len(completed)}/{total}] {entry['model']} {entry['probe']} "
            f"run={entry['run']} gate={'pass' if entry['gate_pass'] else 'fail'} "
            f"cost={entry['cost']:.6f} spent={spent:.6f}",
            file=sys.stderr,
            flush=True,
        )
        if args.budget is not None and spent > args.budget and stopped is None:
            stopped = f"budget exceeded: spent {spent:.6f} > budget {args.budget}"

    def run_parallel(batch: list[tuple[int, dict[str, Any], str, int]]) -> None:
        if not batch:
            return
        worker = ThreadPoolExecutor(max_workers=min(args.jobs, len(batch)))
        inflight: dict[Any, int] = {}
        index = 0

        def submit_next() -> bool:
            nonlocal index
            if stopped or index >= len(batch):
                return False
            position, probe, model, run_index = batch[index]
            index += 1
            future = worker.submit(execute_run, probe, model, run_index, args, judge_model)
            inflight[future] = position
            return True

        try:
            while len(inflight) < args.jobs and submit_next():
                pass
            while inflight:
                done, _ = wait(inflight, return_when=FIRST_COMPLETED)
                for future in done:
                    record(inflight.pop(future), future.result())
                while len(inflight) < args.jobs and submit_next():
                    pass
        finally:
            worker.shutdown(wait=True)

    run_parallel(tasks)

    results = [completed[position] for position in sorted(completed)]
    return results, spent, stopped


def model_stats(results: list[dict[str, Any]], models: list[str]) -> dict[str, dict[str, Any]]:
    stats = {}
    for model in models:
        entries = [entry for entry in results if entry["model"] == model]
        rubric_passed = 0
        rubric_total = 0
        for entry in entries:
            expected = entry.get("rubric_total", 0)
            rubric = entry.get("rubric") or {}
            items = rubric.get("items", [])
            rubric_total += expected or len(items)
            rubric_passed += sum(1 for item in items if item.get("pass"))
        stats[model] = {
            "runs": len(entries),
            "leak_failures": sum(
                1
                for entry in entries
                if any(
                    check.get("name") == "no_leak" and not check.get("pass")
                    for check in entry["checks"]
                )
            ),
            "gate_failures": sum(1 for entry in entries if not entry["gate_pass"]),
            "rubric_passed": rubric_passed,
            "rubric_total": rubric_total,
            "cost": round(sum(entry["cost"] for entry in entries), 6),
        }
    return stats


def domain_summary(results: list[dict[str, Any]], models: list[str]) -> list[dict[str, Any]]:
    rows = []
    domains = sorted({entry["domain"] for entry in results})
    for model in models:
        for domain in domains:
            entries = [
                entry
                for entry in results
                if entry["model"] == model and entry["domain"] == domain
            ]
            if not entries:
                continue
            rubric_total = sum(
                entry.get("rubric_total", 0)
                or len((entry.get("rubric") or {}).get("items", []))
                for entry in entries
            )
            passed = sum(
                1
                for entry in entries
                for item in (entry.get("rubric") or {}).get("items", [])
                if item.get("pass")
            )
            rows.append(
                {
                    "model": model,
                    "domain": domain,
                    "probes": len(entries),
                    "gates_passed": sum(1 for entry in entries if entry["gate_pass"]),
                    "rubric_passed": passed,
                    "rubric_total": rubric_total,
                    "leak_failures": sum(
                        1
                        for entry in entries
                        if any(
                            check.get("name") == "no_leak" and not check.get("pass")
                            for check in entry["checks"]
                        )
                    ),
                    "cost": round(sum(entry["cost"] for entry in entries), 6),
                }
            )
    return rows


def recommend(
    stats: dict[str, dict[str, Any]], models: list[str], thinking: str
) -> list[str]:
    baseline = normalize_model(DEFAULT_BASELINE, thinking)
    if baseline not in stats:
        return [
            f"No candidate compared: baseline {baseline} is not in this run "
            "(OpenAI baseline is explicit only; add it to --models)."
        ]

    def rate(stat: dict[str, Any]) -> float:
        total = stat["rubric_total"]
        return stat["rubric_passed"] / total if total else 0.0

    def leak_free(stat: dict[str, Any]) -> bool:
        return not stat.get("leak_failures", 0)

    base = stats[baseline]
    base_rate = rate(base)
    lines = [
        f"Baseline: {baseline} (leaks: {base.get('leak_failures', 0)}, gates "
        f"failed: {base['gate_failures']}, rubric "
        f"{base['rubric_passed']}/{base['rubric_total']}, cost {base['cost']})."
    ]
    eligible = []
    for model in models:
        if model == baseline:
            continue
        stat = stats[model]
        if not leak_free(stat):
            continue
        if stat["gate_failures"] == 0 and rate(stat) >= base_rate:
            eligible.append((model, rate(stat), stat["cost"]))
    eligible.sort(key=lambda row: (-row[1], row[2]))
    if eligible:
        best, _rate, cost = eligible[0]
        stat = stats[best]
        lines.append(
            f"Suggested: {best} (leaks: 0, gates failed: 0, rubric "
            f"{stat['rubric_passed']}/{stat['rubric_total']}, cost {cost})."
        )
    elif not leak_free(base):
        clean = [
            (model, rate(stats[model]), stats[model]["cost"], stats[model])
            for model in models
            if leak_free(stats[model]) and stats[model]["gate_failures"] == 0
        ]
        clean.sort(key=lambda row: (-row[1], row[2]))
        if clean:
            best, _rate, cost, stat = clean[0]
            lines.append(
                f"Suggested leak-free: {best} (leaks: 0, gates failed: 0, rubric "
                f"{stat['rubric_passed']}/{stat['rubric_total']}, cost {cost})."
            )
            lines.append(
                "The baseline leaked characters, so it is not kept even where its "
                "rubric score is higher."
            )
        else:
            lines.append(
                "Suggested: no leak-free model passed every gate; review the report "
                "before choosing a model."
            )
    else:
        lines.append(
            "Suggested: keep the baseline; no leak-free candidate passed every gate "
            "and matched its rubric score."
        )
    lines.append(
        "Suggestion only: review the report before changing default Pi model settings."
    )
    return lines


def probe_sha256(probes_root: Path) -> str:
    digest = hashlib.sha256()
    if probes_root.is_dir():
        for path in sorted(
            p for p in probes_root.rglob("*") if p.is_file() and "__pycache__" not in p.parts
        ):
            digest.update(path.relative_to(probes_root).as_posix().encode())
            digest.update(b"\0")
            digest.update(path.read_bytes())
            digest.update(b"\0")
    return digest.hexdigest()


def git_revision() -> str:
    try:
        result = subprocess.run(
            ["git", "-C", str(ROOT), "rev-parse", "HEAD"],
            capture_output=True,
            text=True,
            timeout=30,
        )
    except (OSError, subprocess.TimeoutExpired):
        return "unknown"
    return result.stdout.strip() or "unknown"


def markdown_report(payload: dict[str, Any]) -> str:
    lines = [
        f"# Model benchmark — {payload['created_at']}",
        "",
        f"Revision: {payload['revision']}",
        f"Probe set: {payload['probe_sha256']}",
        f"Models: {', '.join(payload['models'])}",
        f"Judge: {payload['judge'] or 'disabled'}",
        f"Budget: {payload['budget']}  Spent: {payload['spent']}  Jobs: {payload.get('jobs', 1)}",
        "",
    ]
    if payload["stopped"]:
        lines.extend([f"Stopped: {payload['stopped']}", ""])
    lines.extend(
        [
            "## Summary",
            "",
            "| Model | Domain | Probes | Gates passed | Rubric | Leaks | Cost |",
            "| --- | --- | --- | --- | --- | --- | --- |",
        ]
    )
    for row in payload["summary"]:
        rubric = (
            f"{row['rubric_passed']}/{row['rubric_total']}" if row["rubric_total"] else "-"
        )
        lines.append(
            f"| {row['model']} | {row['domain']} | {row['probes']} | "
            f"{row['gates_passed']} | {rubric} | {row.get('leak_failures', 0)} | "
            f"{row['cost']} |"
        )
    lines.extend(
        [
            "",
            "## Per probe",
            "",
            "| Model | Probe | Run | Gate | Rubric | Cost | Note |",
            "| --- | --- | --- | --- | --- | --- | --- |",
        ]
    )
    for run in payload["runs"]:
        rubric = run.get("rubric") or {}
        items = rubric.get("items", [])
        rubric_text = (
            f"{sum(1 for item in items if item.get('pass'))}/{len(items)}"
            if items
            else "-"
        )
        note = run.get("error") or rubric.get("error") or ""
        if not note:
            failed = [item["name"] for item in run["checks"] if not item["pass"]]
            note = "failed: " + ", ".join(failed) if failed else ""
        note = str(note).replace("|", "\\|")[:160]
        lines.append(
            f"| {run['model']} | {run['probe']} | {run['run']} | "
            f"{'pass' if run['gate_pass'] else 'fail'} | {rubric_text} | "
            f"{run['cost']} | {note} |"
        )
    lines.extend(["", "## Recommendation", ""])
    for line in payload["recommendation"]:
        lines.append(f"- {line}")
    return "\n".join(lines) + "\n"


def write_report(
    out_dir: Path,
    probes_root: Path,
    args: argparse.Namespace,
    probes: list[dict[str, Any]],
    models: list[str],
    results: list[dict[str, Any]],
    spent: float,
    stopped: str | None,
    judge_model: str | None,
) -> tuple[Path, Path]:
    stats = model_stats(results, models)
    stamp = time.strftime("%Y-%m-%dT%H%M%SZ", time.gmtime())
    payload = {
        "created_at": stamp,
        "revision": git_revision(),
        "probe_sha256": probe_sha256(probes_root),
        "judge": judge_model,
        "budget": args.budget,
        "jobs": args.jobs,
        "spent": round(spent, 6),
        "stopped": stopped,
        "models": models,
        "probes": [probe["id"] for probe in probes],
        "runs": results,
        "summary": domain_summary(results, models),
        "recommendation": recommend(stats, models, args.thinking),
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / f"{stamp}.json"
    md_path = out_dir / f"{stamp}.md"
    json_path.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    md_path.write_text(markdown_report(payload), encoding="utf-8")
    return json_path, md_path


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run the model benchmark probes against candidate models."
    )
    parser.add_argument("--list", action="store_true", help="list probes and exit")
    parser.add_argument(
        "--check-corpus", action="store_true", help="validate the probe corpus and exit"
    )
    parser.add_argument(
        "--dry-run", action="store_true", help="print planned runs without calling pi"
    )
    parser.add_argument("--models", help="comma-separated provider/model[:thinking] specs")
    parser.add_argument(
        "--thinking", default=DEFAULT_THINKING, help="thinking level for specs without one"
    )
    parser.add_argument("--only", help="restrict to a domain or probe id")
    parser.add_argument("--runs", type=int, help="override each probe's run count")
    parser.add_argument("--judge", default=DEFAULT_JUDGE, help="judge model spec")
    parser.add_argument("--no-judge", action="store_true", help="skip rubric judging")
    parser.add_argument("--budget", type=float, help="total cost cap; required for a real run")
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT, help="report directory")
    parser.add_argument("--pi", default="pi", help="pi executable")
    parser.add_argument(
        "--timeout",
        type=float,
        default=DEFAULT_TIMEOUT,
        help="per pi call timeout in seconds (default: 600)",
    )
    parser.add_argument(
        "--jobs",
        type=int,
        default=DEFAULT_JOBS,
        help="concurrent runs (default: min(8, CPU count))",
    )
    parser.add_argument(
        "--probes-dir", type=Path, default=PROBES, help="probe corpus root"
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        probes = load_corpus(args.probes_dir)
        if args.list:
            print(f"probes: {len(probes)}")
            for probe in probes:
                print(f"{probe['id']}  label={probe['label']}  runs={probe['runs']}")
            return 0
        if args.check_corpus:
            print(f"corpus ok: {len(probes)} probes")
            return 0
        if args.only:
            probes = [probe for probe in probes if matches_only(probe, args.only)]
            if not probes:
                raise ValueError(f"no probe matches --only {args.only!r}")
        if args.runs is not None and args.runs < 1:
            raise ValueError("--runs must be a positive integer")
        if args.jobs < 1:
            raise ValueError("--jobs must be a positive integer")
        if not args.dry_run and args.budget is None:
            raise ValueError("--budget is required for a real run")
        models = resolve_models(args)
        if args.dry_run:
            total = sum(
                args.runs if args.runs is not None else probe["runs"] for probe in probes
            ) * len(models)
            print(f"dry-run: {total} planned runs")
            for model in models:
                for probe in probes:
                    runs = args.runs if args.runs is not None else probe["runs"]
                    print(f"dry-run  {model}  {probe['id']}  runs={runs}")
            return 0
        judge_model = None if args.no_judge else normalize_model(args.judge, args.thinking)
        if judge_model is not None:
            judge_family = judge_model.rsplit(":", 1)[0]
            for model in models:
                if model.rsplit(":", 1)[0] == judge_family:
                    raise ValueError(
                        f"judge {judge_model} is also a candidate; choose a different --judge"
                    )
        results, spent, stopped = run_matrix(probes, models, args, judge_model)
        json_path, md_path = write_report(
            args.out_dir,
            args.probes_dir,
            args,
            probes,
            models,
            results,
            spent,
            stopped,
            judge_model,
        )
        print(f"report: {json_path}")
        print(f"report: {md_path}")
        if stopped:
            print(f"model-bench: {stopped}", file=sys.stderr)
            return 1
        return 0
    except (ValueError, RuntimeError) as error:
        print(f"model-bench: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
