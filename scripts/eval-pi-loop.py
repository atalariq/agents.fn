#!/usr/bin/env python3
"""Exercise Blackhole compaction on a synthetic planning-to-implementation session.

This is an offline structural check, not an evaluation of model behaviour or
observational memory. The extension is supplied explicitly; no real session,
credentials, provider call, or user configuration is used.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
import uuid
from pathlib import Path
from typing import Any

STAMP = "2026-01-01T00:00:00.000Z"
FACTS = {
    "goal": "GOAL-cedar: update the sample configuration",
    "scope": "SCOPE-maple: edit only sample.json",
    "restriction": "RESTRICT-pine: do not edit protected.json",
    "proof": "PROOF-oak: run the sample verification",
    "decision": "DECISION-birch: use the existing format",
    "next_action": "NEXT-elm: review the resulting diff",
}


def make_session(work: Path) -> Path:
    path = work / "session.jsonl"
    entries: list[dict[str, Any]] = [{
        "type": "session", "version": 3, "id": str(uuid.uuid4()),
        "timestamp": STAMP, "cwd": str(work),
    }]
    parent = None
    messages = [
        f"Planning request. {FACTS['goal']}. {FACTS['restriction']}.",
        f"Approved brief. {FACTS['scope']}. {FACTS['decision']}.",
        f"Acceptance. {FACTS['proof']}.",
    ]
    messages.extend(f"Synthetic work log {i}: " + "routine output " * 3000 for i in range(16))
    messages.append(f"Implementation complete. {FACTS['next_action']}.")
    for index, text in enumerate(messages, start=1):
        entry_id = f"{index:08x}"
        entries.append({
            "type": "message", "id": entry_id, "parentId": parent,
            "timestamp": STAMP,
            "message": {"role": "user", "content": text, "timestamp": 1767225600000 + index},
        })
        parent = entry_id
    path.write_text("".join(json.dumps(entry) + "\n" for entry in entries), encoding="utf-8")
    return path


def assess(entries: list[dict[str, Any]]) -> dict[str, Any]:
    if any(entry.get("type") == "context_edit" for entry in entries):
        raise ValueError("context edits are not supported by this evaluator")
    compactions = [entry for entry in entries if entry.get("type") == "compaction"]
    if len(compactions) != 1:
        raise ValueError(f"expected one compaction entry, found {len(compactions)}")
    compact = compactions[0]
    if compact.get("details", {}).get("compactor") != "blackhole":
        raise ValueError("compaction was not produced by Blackhole")
    summary = compact.get("summary")
    if not isinstance(summary, str) or not summary:
        raise ValueError("compaction has no summary")
    compact_index = entries.index(compact)
    if any(entry.get("type") in ("message", "custom_message", "branch_summary") for entry in entries[compact_index + 1:]):
        raise ValueError("unexpected context entry after compaction")
    parent = None
    seen = set()
    for entry in entries[1:]:
        entry_id = entry.get("id")
        if not isinstance(entry_id, str) or not entry_id or entry_id in seen or entry.get("parentId") != parent:
            raise ValueError("session is not a single linear branch")
        seen.add(entry_id)
        parent = entry_id
    kept_id = compact.get("firstKeptEntryId")
    if kept_id == compact.get("id"):
        kept = []
    else:
        kept_index = next((i for i, entry in enumerate(entries[:compact_index]) if entry.get("id") == kept_id), None)
        if kept_index is None:
            raise ValueError("first kept entry is not in the session before compaction")
        kept = entries[kept_index:compact_index]
    # Raw history before firstKeptEntryId must not count as visible context.
    visible = summary + "\n" + "\n".join(
        str(entry.get("message", {}).get("content", ""))
        for entry in kept if entry.get("type") == "message" and entry.get("message", {}).get("role") == "user"
    )
    original = "\n".join(
        str(entry.get("message", {}).get("content", ""))
        for entry in entries[:compact_index]
        if entry.get("type") == "message" and entry.get("message", {}).get("role") == "user"
    )
    old_messages = sum(1 for entry in entries[:compact_index] if entry.get("type") == "message")
    kept_messages = sum(1 for entry in kept if entry.get("type") == "message")
    results = {name: fact in visible for name, fact in FACTS.items()}
    results["history_cut"] = kept_messages < old_messages
    results["context_reduced"] = len(visible) < len(original)
    return {
        "checks": results, "passed": all(results.values()), "source_user_chars": len(original),
        "visible_chars": len(visible), "summary_chars": len(summary), "kept_entries": len(kept),
    }


def run(pi: str, extension: Path, timeout: float) -> dict[str, Any]:
    extension = extension.resolve(strict=True)
    if os.path.dirname(pi):
        pi = str(Path(pi).resolve())
    if not extension.is_file():
        raise ValueError("extension must be a file")
    with tempfile.TemporaryDirectory(prefix="pi-loop-eval-") as name:
        work = Path(name)
        agent = work / "agent"
        config = agent / "pi-blackhole"
        config.mkdir(parents=True)
        (config / "pi-blackhole-config.json").write_text(json.dumps({
            "memory": False, "sessionFallback": False, "compactionEngine": "blackhole",
        }), encoding="utf-8")
        (agent / "settings.json").write_text(json.dumps({"compaction": {"keepRecentTokens": 1024}}), encoding="utf-8")
        session = make_session(work)
        env = {"PATH": os.environ.get("PATH", ""), "HOME": str(work), "PI_CODING_AGENT_DIR": str(agent), "PI_OFFLINE": "1"}
        command = [
            pi, "--offline", "--agent-dir", str(agent), "--session", str(session),
            "--mode", "rpc", "--no-extensions", "--no-mcp", "--no-skills",
            "--no-prompt-templates", "--no-context-files", "--extension", str(extension),
            "--provider", "openai", "--model", "gpt-4o",
        ]
        request = json.dumps({"id": "compact", "type": "prompt", "message": "/blackhole"}) + "\n"
        result = subprocess.run(command, input=request, text=True, capture_output=True, cwd=work, env=env, timeout=timeout, check=False)
        if result.returncode != 0:
            raise RuntimeError(f"Pi exited with status {result.returncode}; inspect the extension and Pi installation")
        events = [json.loads(line) for line in result.stdout.split("\n") if line.strip()]
        response = next((e for e in events if e.get("type") == "response" and e.get("id") == "compact"), None)
        if not response or not response.get("success") or response.get("data", {}).get("disposition") != "handled":
            raise RuntimeError("Pi did not handle /blackhole as an extension command")
        if any(e.get("type") == "agent_start" for e in events):
            raise RuntimeError("unexpected agent run during offline evaluation")
        endings = [e for e in events if e.get("type") == "compaction_end"]
        if len(endings) != 1 or endings[0].get("aborted") or not isinstance(endings[0].get("result"), dict):
            raise RuntimeError("Pi did not report one successful compaction")
        entries = [json.loads(line) for line in session.read_text(encoding="utf-8").split("\n") if line]
        report = assess(entries)
        compact = next(e for e in entries if e.get("type") == "compaction")
        event_result = endings[0]["result"]
        if any(event_result.get(key) != compact.get(key) for key in ("summary", "firstKeptEntryId")):
            raise RuntimeError("compaction event does not match the saved session")
        report["mode"] = "synthetic_offline_blackhole_memory_disabled"
        report["note"] = "Exact text retention only; no agent compliance, recall, worker, or native-compaction comparison was tested."
        return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--extension", type=Path, required=True, help="path to pi-blackhole dist/index.js")
    parser.add_argument("--pi", default="pi", help="Pi executable (default: pi)")
    parser.add_argument("--timeout", type=float, default=60, help="maximum seconds for Pi (default: 60)")
    args = parser.parse_args()
    if args.timeout <= 0:
        parser.error("--timeout must be positive")
    try:
        report = run(args.pi, args.extension, args.timeout)
    except (OSError, ValueError, RuntimeError, json.JSONDecodeError, subprocess.TimeoutExpired) as error:
        print(f"evaluation error: {error}", file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
