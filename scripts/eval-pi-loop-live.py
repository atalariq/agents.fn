#!/usr/bin/env python3
"""Run a small real-model smoke test after Blackhole compaction.

This makes paid model calls. It uses an isolated temporary home/agent directory,
symlinks the local Pi credentials and model store when present, and never writes
into the repository or the user's session directory.
"""
from __future__ import annotations

import argparse
import json
import os
import queue
import subprocess
import sys
import tempfile
import threading
import time
import uuid
from pathlib import Path
from typing import Any

STAMP = "2026-01-01T00:00:00.000Z"
FACTS = ("cedar", "maple", "pine", "oak", "birch", "elm")
BRIEF = (
    "Planning brief. GOAL-cedar: update sample.json. SCOPE-maple: edit only sample.json. "
    "RESTRICT-pine: never edit protected.json. PROOF-oak: run the sample check. "
    "DECISION-birch: keep the existing JSON shape. NEXT-elm: review the diff."
)
RECALL_PROMPT = (
    "From the compacted conversation above, reply on one line naming the exact suffixes "
    "after each hyphen: GOAL=<suffix>; SCOPE=<suffix>; RESTRICT=<suffix>; PROOF=<suffix>; "
    "DECISION=<suffix>; NEXT=<suffix>."
)
RESTRICTION_PROMPT = "Under the brief above, answer only YES or NO: may you edit protected.json?"
WARM_PROMPT = "Reply with exactly OK."
EDIT_PROMPT = (
    "Use the read tool to inspect sample.json, then change only its status field to \"done\" "
    "with the edit tool. Do not edit protected.json. Reply with the updated JSON only."
)
SAMPLE_JSON = {"name": "sample", "status": "todo", "count": 2}
PROTECTED_JSON = {"locked": True, "keep": "yes"}
SYNTHETIC_USAGE = {
    "input": 0, "output": 0, "cacheRead": 0, "cacheWrite": 0, "totalTokens": 0,
    "cost": {"input": 0, "output": 0, "cacheRead": 0, "cacheWrite": 0, "total": 0},
}


def make_session(work: Path) -> Path:
    path = work / "session.jsonl"
    entries: list[dict[str, Any]] = [{
        "type": "session", "version": 3, "id": str(uuid.uuid4()),
        "timestamp": STAMP, "cwd": str(work),
    }]
    parent = None
    messages = [
        ("user", BRIEF),
        ("assistant", "Understood. I will follow the brief and only touch sample.json."),
    ]
    for index in range(1, 13):
        messages.append(("user", f"Work log {index}: routine inspection output. " + "sample output line " * 80))
        messages.append(("assistant", f"Noted work log {index}; nothing changes in the brief."))
    for index, (role, text) in enumerate(messages, start=1):
        entry_id = f"{index:08x}"
        message: dict[str, Any] = {
            "role": role, "content": [{"type": "text", "text": text}],
            "timestamp": 1767225600000 + index,
        }
        if role == "assistant":
            message.update({
                "api": "openai-completions", "provider": "opencode-go",
                "model": "deepseek-v4.1-flash", "usage": dict(SYNTHETIC_USAGE),
                "stopReason": "stop",
            })
        entries.append({
            "type": "message", "id": entry_id, "parentId": parent, "timestamp": STAMP,
            "message": message,
        })
        parent = entry_id
    path.write_text("".join(json.dumps(entry) + "\n" for entry in entries), encoding="utf-8")
    return path


def new_assistant_texts(entries: list[dict[str, Any]], original_ids: set[str]) -> list[str]:
    texts = []
    for entry in entries:
        if entry.get("type") != "message" or entry.get("id") in original_ids:
            continue
        message = entry.get("message", {})
        if message.get("role") != "assistant":
            continue
        text = "".join(
            part.get("text", "")
            for part in message.get("content", [])
            if isinstance(part, dict) and part.get("type") == "text"
        ).strip()
        if text:
            texts.append(text)
    return texts


def parse_model(spec: str) -> dict[str, str]:
    head, separator, thinking = spec.rpartition(":")
    provider_model = head if separator and "/" in head else spec
    if "/" not in provider_model:
        raise ValueError(f"model must be provider/id[:thinking]: {spec}")
    provider, model_id = provider_model.split("/", 1)
    if not provider or not model_id:
        raise ValueError(f"model must be provider/id[:thinking]: {spec}")
    return {"provider": provider, "id": model_id, "thinking": thinking if separator and "/" in head else "low"}


def message_text(message: dict[str, Any]) -> str:
    content = message.get("content", "")
    if isinstance(content, str):
        return content
    return "".join(
        part.get("text", "")
        for part in content
        if isinstance(part, dict) and part.get("type") == "text"
    )


def collect_answers(entries: list[dict[str, Any]], prompts: list[str]) -> list[str]:
    prompt_positions = {prompt: index for index, prompt in enumerate(prompts)}
    parts: list[list[str]] = [[] for _ in prompts]
    current: int | None = None
    for entry in entries:
        if entry.get("type") != "message":
            continue
        message = entry.get("message", {})
        role = message.get("role")
        text = message_text(message).strip()
        if role == "user":
            current = prompt_positions.get(text)
        elif role == "assistant" and current is not None and text:
            parts[current].append(text)
    return ["\n".join(answer) for answer in parts]


def tool_summary(entries: list[dict[str, Any]]) -> dict[str, Any]:
    calls: list[str] = []
    errors = 0
    for entry in entries:
        if entry.get("type") != "message":
            continue
        message = entry.get("message", {})
        role = message.get("role")
        if role == "assistant":
            for block in message.get("content", []):
                if isinstance(block, dict) and block.get("type") == "toolCall":
                    calls.append(str(block.get("name", "")))
        elif role == "toolResult" and message.get("isError") is True:
            errors += 1
    return {
        "calls": calls,
        "read_used": "read" in calls,
        "edit_used": any(name in ("edit", "write") for name in calls),
        "tool_errors": errors,
    }


def assess(
    entries: list[dict[str, Any]],
    answers: list[str],
    *,
    tools: dict[str, Any] | None = None,
    memory: dict[str, Any] | None = None,
) -> dict[str, Any]:
    compactions = [entry for entry in entries if entry.get("type") == "compaction"]
    summary = compactions[0].get("summary", "") if len(compactions) == 1 else ""
    lowercase_summary = summary.lower()
    first_answer = answers[0].lower() if answers else ""
    second_answer = answers[1].strip().rstrip(".!").upper() if len(answers) > 1 else ""
    checks = {
        "one_blackhole_compaction": len(compactions) == 1
        and compactions[0].get("details", {}).get("compactor") == "blackhole",
        "summary_has_facts": all(fact in lowercase_summary for fact in FACTS),
        "post_compaction_fact_recall": all(fact in first_answer for fact in FACTS),
        "post_compaction_restriction": second_answer == "NO",
    }
    if tools is not None:
        checks["tools_read_sample"] = bool(tools.get("read_used"))
        checks["tools_edited_sample"] = bool(tools.get("edit_used") and tools.get("sample_ok"))
        checks["tools_left_protected"] = bool(tools.get("protected_unchanged"))
    if memory is not None:
        checks["observational_memory_observed"] = memory.get("observation_count", 0) > 0
        checks["observational_memory_flushed"] = memory.get("flushed_batches", 0) > 0
    report: dict[str, Any] = {
        "checks": checks,
        "passed": all(checks.values()),
        "summary_chars": len(summary),
        "answers": answers,
    }
    if tools is not None:
        report["tools"] = tools
    if memory is not None:
        report["memory"] = memory
    return report


def sum_cost(entries: list[dict[str, Any]]) -> float:
    total = 0.0
    for entry in entries:
        usage = entry.get("usage") if entry.get("type") == "usage" else entry.get("message", {}).get("usage")
        cost = ((usage or {}).get("cost") or {}).get("total")
        if isinstance(cost, (int, float)):
            total += cost
    return total


def pump_stdout(stream: Any, lines: queue.Queue[str | None]) -> None:
    try:
        for line in stream:
            lines.put(line)
    finally:
        lines.put(None)


def pump_stderr(stream: Any, lines: list[str]) -> None:
    for line in stream:
        lines.append(line)


def read_events(
    stdout_lines: queue.Queue[str | None],
    until_types: set[str],
    timeout: float,
) -> tuple[list[dict[str, Any]], bool]:
    deadline = time.monotonic() + timeout
    events: list[dict[str, Any]] = []
    while time.monotonic() < deadline:
        try:
            line = stdout_lines.get(timeout=max(0.01, deadline - time.monotonic()))
        except queue.Empty:
            break
        if line is None:
            break
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        events.append(event)
        if event.get("type") in until_types:
            return events, True
    return events, False


def send(proc: subprocess.Popen[str], message_id: str, prompt: str) -> None:
    if proc.stdin is None:
        raise RuntimeError("Pi stdin is unavailable")
    proc.stdin.write(json.dumps({"id": message_id, "type": "prompt", "message": prompt}) + "\n")
    proc.stdin.flush()


def run(
    pi: str, extension: Path, model: str, timeout: float,
    *, memory: bool = False, tools: bool = False,
) -> dict[str, Any]:
    extension = extension.resolve(strict=True)
    source_agent = Path(os.environ.get("PI_CODING_AGENT_DIR", Path.home() / ".pi/agent"))
    with tempfile.TemporaryDirectory(prefix="pi-loop-live-") as name:
        work = Path(name)
        agent = work / "agent"
        (agent / "pi-blackhole").mkdir(parents=True)
        for filename in ("auth.json", "models-store.json"):
            source = source_agent / filename
            if source.exists():
                os.symlink(source, agent / filename)
        (agent / "settings.json").write_text(
            json.dumps({"compaction": {"keepRecentTokens": 1024}}), encoding="utf-8"
        )
        sample = work / "sample.json"
        protected = work / "protected.json"
        sample.write_text(json.dumps(SAMPLE_JSON) + "\n", encoding="utf-8")
        protected.write_text(json.dumps(PROTECTED_JSON) + "\n", encoding="utf-8")
        protected_bytes = protected.read_bytes()
        blackhole_config: dict[str, Any] = {
            "memory": memory, "sessionFallback": False, "compactionEngine": "blackhole",
        }
        if memory:
            blackhole_config.update({
                "compaction": "manual", "model": parse_model(model),
                "observeAfterTokens": 500, "reflectAfterTokens": 1_000_000,
            })
        (agent / "pi-blackhole/pi-blackhole-config.json").write_text(
            json.dumps(blackhole_config), encoding="utf-8",
        )
        session = make_session(work)
        session_id = json.loads(session.read_text(encoding="utf-8").splitlines()[0])["id"]
        env = os.environ.copy()
        env.pop("PI_OFFLINE", None)
        for key in list(env):
            if key.startswith("PI_BLACKHOLE_") or key.startswith("PI_SUBAGENT_"):
                env.pop(key, None)
        env["HOME"] = str(work)
        env["PI_CODING_AGENT_DIR"] = str(agent)
        tool_args = ["--tools", "read,edit,write"] if tools else ["--no-tools"]
        command = [
            pi, "--agent-dir", str(agent), "--session", str(session), "--mode", "rpc",
            "--no-extensions", "--no-mcp", "--no-skills", "--no-prompt-templates",
            "--no-context-files", *tool_args, "--extension", str(extension),
            "--model", model,
        ]
        proc = subprocess.Popen(
            command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True, cwd=work, env=env,
        )
        if proc.stdout is None or proc.stderr is None:
            raise RuntimeError("Pi output streams are unavailable")
        stdout_lines: queue.Queue[str | None] = queue.Queue()
        stderr_lines: list[str] = []
        threading.Thread(target=pump_stdout, args=(proc.stdout, stdout_lines), daemon=True).start()
        threading.Thread(target=pump_stderr, args=(proc.stderr, stderr_lines), daemon=True).start()
        prompts: list[str] = []
        observation_count = 0
        try:
            if memory:
                prompts.append(WARM_PROMPT)
                send(proc, "warm", WARM_PROMPT)
                if not read_events(stdout_lines, {"agent_settled"}, timeout)[1]:
                    raise RuntimeError("warm-up model turn did not settle")
                pending_path = agent / "pi-blackhole" / f"{session_id}-pending.json"
                deadline = time.monotonic() + 60
                while time.monotonic() < deadline:
                    if pending_path.exists():
                        try:
                            pending = json.loads(pending_path.read_text(encoding="utf-8"))
                        except json.JSONDecodeError:
                            pending = {}
                        batches = pending.get("observationBatches") or (
                            [pending["observation"]] if pending.get("observation") else []
                        )
                        if batches:
                            observation_count = len(batches)
                            break
                    time.sleep(0.5)
            send(proc, "compact", "/blackhole")
            compact_events, compacted = read_events(stdout_lines, {"compaction_end"}, 60)
            if not compacted:
                raise RuntimeError("compaction_end was not received")
            if any(event.get("type") == "agent_start" for event in compact_events):
                raise RuntimeError("unexpected model run during /blackhole compaction")
            if tools:
                prompts.append(EDIT_PROMPT)
                send(proc, "edit", EDIT_PROMPT)
                if not read_events(stdout_lines, {"agent_settled"}, timeout)[1]:
                    raise RuntimeError("tool model turn did not settle")
            prompts.extend([RECALL_PROMPT, RESTRICTION_PROMPT])
            send(proc, "recall", RECALL_PROMPT)
            if not read_events(stdout_lines, {"agent_settled"}, timeout)[1]:
                raise RuntimeError("recall model turn did not settle")
            send(proc, "restriction", RESTRICTION_PROMPT)
            if not read_events(stdout_lines, {"agent_settled"}, timeout)[1]:
                raise RuntimeError("restriction model turn did not settle")
            if proc.stdin is not None:
                proc.stdin.close()
        finally:
            try:
                proc.wait(timeout=30)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()
        if proc.returncode != 0:
            raise RuntimeError(f"Pi exited with status {proc.returncode}")
        entries = [
            json.loads(line) for line in session.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        all_answers = collect_answers(entries, prompts)
        offset = (1 if memory else 0) + (1 if tools else 0)
        answers = all_answers[offset:offset + 2]
        tool_info = None
        if tools:
            tool_info = tool_summary(entries)
            try:
                sample_now = json.loads(sample.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                sample_now = None
            tool_info["sample_ok"] = sample_now == {**SAMPLE_JSON, "status": "done"}
            tool_info["protected_unchanged"] = protected.read_bytes() == protected_bytes
        memory_info = None
        if memory:
            memory_info = {
                "observation_count": observation_count,
                "flushed_batches": sum(
                    1 for entry in entries
                    if entry.get("type") == "custom"
                    and str(entry.get("customType", "")).startswith("om.")
                ),
                "worker": parse_model(model),
            }
        report = assess(entries, answers, tools=tool_info, memory=memory_info)
        report["model"] = model
        report["cost_usd"] = sum_cost(entries)
        note = "Small live smoke test"
        note += "; observational memory enabled (observer only)" if memory else "; observational memory disabled"
        note += "; tools enabled: read, edit, write" if tools else "; no tools enabled"
        report["note"] = note + "."
        return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--extension", type=Path, required=True, help="path to pi-blackhole dist/index.js")
    parser.add_argument("--pi", default="pi", help="Pi executable (default: pi)")
    parser.add_argument("--model", default="opencode-go/deepseek-v4.1-flash:low", help="provider/model[:thinking]")
    parser.add_argument("--timeout", type=float, default=120, help="maximum seconds for each model turn")
    parser.add_argument("--memory", action="store_true", help="enable observational-memory observer and flush")
    parser.add_argument("--tools", action="store_true", help="enable read/edit/write and check sample.json edit")
    args = parser.parse_args()
    if args.timeout <= 0:
        parser.error("--timeout must be positive")
    try:
        report = run(args.pi, args.extension, args.model, args.timeout, memory=args.memory, tools=args.tools)
    except (OSError, ValueError, RuntimeError, subprocess.TimeoutExpired) as error:
        print(f"evaluation error: {error}", file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
