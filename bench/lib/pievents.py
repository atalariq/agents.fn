"""Read `pi --mode json` event streams for benchmark probes.

Only the fields the benchmark relies on live here: the final assistant text,
mutating tool calls, and cost. Event shapes are documented in Pi's `json.md`
and `message-types.md`.
"""
from __future__ import annotations

import json
from collections.abc import Iterable
from pathlib import Path
from typing import Any

MUTATING_TOOLS = {"edit", "write"}


def parse_events(text: str) -> list[dict[str, Any]]:
    events: list[dict[str, Any]] = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(event, dict):
            events.append(event)
    return events


def read_events(path: Path) -> list[dict[str, Any]]:
    return parse_events(path.read_text(encoding="utf-8", errors="replace"))


def assistant_messages(events: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    messages = []
    for event in events:
        if event.get("type") != "message_end":
            continue
        message = event.get("message")
        if isinstance(message, dict) and message.get("role") == "assistant":
            messages.append(message)
    return messages


def final_text(events: Iterable[dict[str, Any]]) -> str:
    text = ""
    for message in assistant_messages(events):
        content = message.get("content")
        if isinstance(content, str):
            text = content
            continue
        parts = []
        if isinstance(content, list):
            for block in content:
                if (
                    isinstance(block, dict)
                    and block.get("type") == "text"
                    and isinstance(block.get("text"), str)
                ):
                    parts.append(block["text"])
        if parts:
            text = "\n".join(parts)
    return text


def mutating_calls(events: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    calls = []
    for event in events:
        if event.get("type") != "tool_execution_start":
            continue
        name = event.get("toolName")
        if name in MUTATING_TOOLS:
            calls.append({"toolName": name, "args": event.get("args") or {}})
    return calls


def assistant_error(events: Iterable[dict[str, Any]]) -> str | None:
    """Return the error Pi reported in its last assistant message, if any."""
    messages = assistant_messages(events)
    if not messages:
        return "pi returned no assistant message"
    message = messages[-1]
    stop = message.get("stopReason")
    detail = message.get("errorMessage")
    if stop in ("error", "aborted"):
        return str(detail or f"pi stopReason={stop}")
    if detail:
        return str(detail)
    return None


def total_cost(events: Iterable[dict[str, Any]]) -> float:
    total = 0.0
    for message in assistant_messages(events):
        usage = message.get("usage")
        if not isinstance(usage, dict):
            continue
        cost = usage.get("cost")
        if not isinstance(cost, dict):
            continue
        value = cost.get("total")
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            total += float(value)
    return total
