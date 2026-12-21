"""Deterministic checks shared by the benchmark runner and probe checks.

Every function here is pure or reads a repository file, so a check result is
reproducible without a model call.
"""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
import tempfile
from collections.abc import Iterable
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PERIKSA = ROOT / "skills" / "write" / "prose-id" / "scripts" / "periksa.py"

_MOJIBAKE = re.compile(r"Ã.|Â.|â€")
_SPECIAL = re.compile(r"<\|[^|>]*\|>|</?s>|\[/?INST\]")
_ZERO_WIDTH = re.compile(r"[\u200b-\u200d\ufeff]")
_BAD_CHAR = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f\ufffd]")
_LEAKED_PATH = re.compile(r"pi-clipboard-[0-9a-fA-F-]{8,}(?:\.[A-Za-z0-9]+)?")
_LEAKED_SCRIPT = re.compile(
    r"[\u0370-\u03ff\u0400-\u052f\u0530-\u058f\u0590-\u05ff"
    r"\u0600-\u06ff\u0700-\u074f\u0750-\u077f\u0780-\u07bf\u08a0-\u08ff"
    r"\u0900-\u0dff\u0e00-\u0fff\u1000-\u109f\u10a0-\u10ff"
    r"\u1100-\u11ff\u1200-\u137f\u13a0-\u13ff\u1400-\u16ff"
    r"\u1780-\u17ff\u1800-\u18af\u2de0-\u2dff\u2e80-\u2eff"
    r"\u3000-\u30ff\u3100-\u31ff\u3400-\u4dbf\u4e00-\u9fff"
    r"\ua640-\ua69f\uac00-\ud7af\uf900-\ufaff\ufb50-\ufdff"
    r"\ufe70-\ufefc\uff00-\uffef\U00020000-\U0002fa1f]"
)
_HIDDEN_FORMAT = re.compile(
    r"[\u061c\u180e\u200e\u200f\u202a-\u202e\u2060-\u206f\U000e0000-\U000e007f]"
)
_NUMBER = re.compile(r"\d+(?:[.,]\d+)*")
_CODE_SPAN = re.compile(r"`([^`\n]+)`")


def leak_findings(text: str) -> list[str]:
    """Report machine-looking artifacts a clean model response never carries."""
    findings = []
    for name, pattern in (
        ("mojibake", _MOJIBAKE),
        ("special_token", _SPECIAL),
        ("zero_width", _ZERO_WIDTH),
        ("hidden_format", _HIDDEN_FORMAT),
        ("bad_character", _BAD_CHAR),
        ("leaked_path", _LEAKED_PATH),
        ("leaked_script", _LEAKED_SCRIPT),
    ):
        matches = sorted({match.group(0) for match in pattern.finditer(text)})
        if matches:
            shown = ", ".join(repr(match) for match in matches[:5])
            findings.append(f"{name}: {shown}")
    if text.count("```") % 2:
        findings.append("unbalanced_code_fence")
    return findings


def run_periksa(text: str) -> dict[str, int]:
    """Run prose-id's checker and return its KERAS and TINJAU finding counts."""
    with tempfile.NamedTemporaryFile(
        "w", encoding="utf-8", suffix=".md", delete=False
    ) as handle:
        handle.write(text)
        path = Path(handle.name)
    try:
        result = subprocess.run(
            [sys.executable, str(PERIKSA), "--json", "--ketat", str(path)],
            capture_output=True,
            text=True,
            timeout=120,
        )
    finally:
        path.unlink(missing_ok=True)
    if not result.stdout.strip():
        raise RuntimeError(f"periksa produced no json: {result.stderr.strip()[:200]}")
    try:
        data = json.loads(result.stdout)
    except json.JSONDecodeError as error:
        raise RuntimeError(f"periksa returned invalid json: {error}") from error
    if not isinstance(data, list):
        raise RuntimeError("periksa json is not a list")
    keras = 0
    tinjau = 0
    for item in data:
        if not isinstance(item, dict):
            continue
        stats = item.get("statistik")
        if not isinstance(stats, dict):
            continue
        keras += int(stats.get("keras") or 0)
        tinjau += int(stats.get("tinjau") or 0)
    return {"keras": keras, "tinjau": tinjau}


_NUMBER_WORDS = {
    "nol": 0,
    "satu": 1,
    "dua": 2,
    "tiga": 3,
    "empat": 4,
    "lima": 5,
    "enam": 6,
    "tujuh": 7,
    "delapan": 8,
    "sembilan": 9,
    "sepuluh": 10,
    "sebelas": 11,
    "seratus": 100,
    "seribu": 1000,
    "sejuta": 1000000,
}


def number_tokens(text: str) -> set[str]:
    return {match.group(0) for match in _NUMBER.finditer(text)}


def number_word_tokens(text: str) -> set[str]:
    """Return digits for Indonesian number words present in the text."""
    return {
        str(value)
        for word, value in _NUMBER_WORDS.items()
        if re.search(rf"\b{word}\b", text, re.IGNORECASE)
    }


def inline_code(text: str) -> list[str]:
    return [match.group(1) for match in _CODE_SPAN.finditer(text)]


def missing_tokens(required: Iterable[str], text: str) -> list[str]:
    lowered = text.lower()
    missing = []
    for token in required:
        if token.lower() not in lowered:
            missing.append(token)
    return missing


def has_question(text: str) -> bool:
    return "?" in text


def has_heading(text: str, heading: str) -> bool:
    """Return whether an exact Markdown heading line exists (case-insensitive)."""
    level = len(heading) - len(heading.lstrip("#"))
    title = heading[level:].strip()
    if level < 1 or not title:
        raise ValueError(f"invalid heading: {heading!r}")
    pattern = re.compile(rf"^{'#' * level}\s+{re.escape(title)}\s*$", re.IGNORECASE)
    return any(pattern.match(line.strip()) for line in text.splitlines())


def file_digest(path: Path) -> str:
    """Hash one file, or return an empty string when it does not exist."""
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else ""


def tree_unchanged(reference: Path, workdir: Path) -> bool:
    """Return whether every file under the reference tree is unchanged in workdir."""
    if not reference.is_dir():
        return True
    for source in reference.rglob("*"):
        if not source.is_file():
            continue
        target = workdir / source.relative_to(reference)
        if not target.is_file() or file_digest(target) != file_digest(source):
            return False
    return True
