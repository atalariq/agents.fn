#!/usr/bin/env python3
"""Resume live, quota-stopped sessions. Requires Python 3.11+ and xmsg for serve."""

import argparse
import hashlib
import json
import os
import re
import sqlite3
import subprocess
import sys
import time
from contextlib import closing
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

HOME = Path.home()
PROMPT = (
    "Resume the quota-stopped task from its checkpoint. Check only changes since then. "
    "Keep scope, model, permissions, budgets and acceptance criteria. Respect pending approvals. "
    "Reuse prior findings, limit logs to relevant lines, and avoid repeating completed work."
)
LIMIT = re.compile(
    r"usage[ _-]limit|rate[ _-]?limit|quota (?:reached|exceeded|exhausted)|"
    r"resource_exhausted|too many requests|hit your (?:[\w-]+ )?limit|"
    r"(?:weekly|daily|monthly|plan|session) limit|chatgpt-limit|\b429\b", re.I
)
DENIED = re.compile(r"insufficient_quota|requires usage credits|credit balance|billing.hard|spending limit", re.I)
BACKOFF = (900, 1800, 3600)


@dataclass(frozen=True)
class Stop:
    event: str
    at: float
    error: str
    cwd: str = ""
    provider: str = ""


def reset_time(error, at):
    match = re.search(r'"(?:resets_at|reset_at|quotaResetTimeStamp)"\s*:\s*"?([\dT:+.Z-]+)', error)
    if match:
        value = match[1]
        if value.isdigit():
            return int(value) / (1000 if len(value) == 13 else 1)
        return datetime.fromisoformat(value).timestamp()
    match = re.search(r'"(?:resets_in_seconds|retry_after)"\s*:\s*"?(\d+)', error)
    if match:
        return at + int(match[1])
    match = re.search(
        r"(?:resets? in|try again in|retry in|retry after)\s*((?:\d+(?:\.\d+)?\s*"
        r"(?:days?|hours?|minutes?|seconds?|[dhms])\s*)+)", error, re.I
    )
    if match:
        units = {"d": 86400, "h": 3600, "m": 60, "s": 1}
        return at + sum(float(n) * units[u] for n, u in re.findall(r"([\d.]+)\s*([dhms])", match[1].lower()))
    match = re.search(
        r"(?:resets?(?: at)?|try again at)\s+(?:(\w{3,9})\s+(\d{1,2}),?\s+)?"
        r"(\d{1,2})(?::(\d{2}))?\s*(am|pm)?\b(?:\s*\(([\w/+_-]+)\))?", error, re.I
    )
    if match:
        month, day, hour, minute, period, zone = match.groups()
        start = datetime.fromtimestamp(at, ZoneInfo(zone) if zone else None)
        hours = int(hour)
        if period:
            hours = hours % 12 + (12 if period.lower() == "pm" else 0)
        target = start.replace(hour=hours, minute=int(minute or 0), second=0, microsecond=0)
        if month:
            target = target.replace(month=datetime.strptime(month[:3], "%b").month, day=int(day))
            if target < start - timedelta(days=1):
                target = target.replace(year=start.year + 1)
        elif target < start - timedelta(minutes=1):
            target += timedelta(days=1)
        return target.timestamp()
    return None


def read_db(path):
    options = "?mode=ro"
    if not os.access(path.parent, os.W_OK) and not Path(str(path) + "-wal").exists():
        options += "&immutable=1"
    return sqlite3.connect(path.as_uri() + options, uri=True, timeout=1)


def agy_stop(sid):
    path = HOME / ".gemini/antigravity-cli/conversations" / (sid + ".db")
    with closing(read_db(path)) as db:
        row = db.execute("SELECT idx,step_type,status,step_payload FROM steps ORDER BY idx DESC LIMIT 1").fetchone()
    if not row or row[1:3] != (17, 3):
        return None
    # AGY's completed error step embeds the fatal flag (field 5) in field 24.
    payload = row[3]
    if not payload.endswith((b"\x28\x01", b"\x28\x01\x30\x01")):
        return None
    wal = Path(str(path) + "-wal")
    modified = max(path.stat().st_mtime, wal.stat().st_mtime if wal.exists() else 0)
    return Stop(str(row[0]), modified, payload.decode(errors="replace"), provider="agy")


def transcript_stop(harness, sid):
    if harness == "agy":
        return agy_stop(sid)
    if harness == "claude":
        files = (HOME / ".claude/projects").glob(f"*/{sid}.jsonl")
    else:
        files = (HOME / ".codex/sessions").glob(f"*/*/*/*-{sid}.jsonl")
    (path,) = files
    with path.open("rb") as stream:
        header = json.loads(stream.readline()) if harness == "codex" else {}
        stream.seek(max(0, path.stat().st_size - 256 * 1024))
        if stream.tell():
            stream.readline()
        lines = stream.readlines()
    for line in reversed(lines):
        record = json.loads(line)
        kind = record.get("type")
        if harness == "claude":
            if kind == "user" and (record.get("origin") or {}).get("kind") == "task-notification":
                continue
            if kind in ("user", "api-request", "permission-mode", "mode"):
                return None
            if kind != "assistant":
                continue
            if not record.get("isApiErrorMessage") or record.get("isSidechain"):
                return None
            error = json.dumps(record["message"]["content"], ensure_ascii=False)
            info = (record.get("apiErrorParams") or {}).get("rate_limit_info") or {}
            if info.get("status") == "rejected" and info.get("resetsAt"):
                error = json.dumps({"resets_at": info["resetsAt"]}) + " rate_limit " + error
            return Stop(record["uuid"], datetime.fromisoformat(record["timestamp"]).timestamp(),
                        error, record.get("cwd", ""), "anthropic")
        if kind != "event_msg":
            continue
        payload = record["payload"]
        event = payload["type"]
        if event in ("turn_aborted", "task_started", "user_message"):
            return None
        if event == "task_complete":
            if not payload.get("error"):
                return None
            meta = header["payload"]
            return Stop(payload["turn_id"], datetime.fromisoformat(record["timestamp"]).timestamp(),
                        json.dumps(payload["error"], ensure_ascii=False), meta.get("cwd", ""),
                        meta.get("model_provider", "openai"))
    return None


def opencode_stop(sid):
    root = Path(os.getenv("XDG_DATA_HOME", HOME / ".local/share"))
    with closing(read_db(root / "opencode/opencode.db")) as db:
        row = db.execute("""
            SELECT m.id, m.type, m.data, s.directory, s.model FROM session_message m
            JOIN session_v2 s ON m.session_id=s.id WHERE s.id=? AND s.parent_id IS NULL
            AND s.time_archived IS NULL AND s.time_busy IS NULL AND s.time_suspended IS NULL
            ORDER BY m.seq DESC LIMIT 1
        """, (sid,)).fetchone()
    if not row or row[1] != "idle":
        return None
    data = json.loads(row[2])
    if data.get("outcome") != "failed":
        return None
    error = data["error"]
    body = error.get("response", {}).get("body", "")
    model = json.loads(row[4]) if row[4] and row[4].startswith("{") else {}
    return Stop(row[0], data["time"]["created"] / 1000,
                error.get("message", "") + " " + str(body), row[3], model.get("providerID", ""))


def connect():
    root = Path(os.getenv("XDG_STATE_HOME", HOME / ".local/state")) / "agent-retry"
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    db = sqlite3.connect(root / "queue.sqlite", timeout=5)
    db.row_factory = sqlite3.Row
    db.executescript("""
        CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT);
        CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY, harness TEXT, sid TEXT, owner TEXT, event TEXT,
            cwd TEXT, provider TEXT, due REAL, attempt INTEGER, state TEXT, updated REAL,
            UNIQUE(harness,sid,event)
        );
    """)
    return db


def schedule(db, harness, sid, owner, stop, initial=None):
    if not stop or not LIMIT.search(stop.error) or DENIED.search(stop.error):
        return None
    try:
        reset = reset_time(stop.error, stop.at)
    except (ValueError, KeyError, OverflowError):
        reset = None
    if not reset and initial and 0 < initial - stop.at < 86400:
        reset = initial
    with db:
        db.execute("BEGIN IMMEDIATE")
        previous = db.execute("SELECT * FROM jobs WHERE sid=? AND harness=? ORDER BY id DESC LIMIT 1",
                              (sid, harness)).fetchone()
        if previous and previous["event"] == stop.event:
            return previous
        attempt = 0
        if not reset and previous and previous["state"] in ("submitted", "advanced", "claimed", "released"):
            if 0 <= stop.at - previous["updated"] < 300:
                attempt = previous["attempt"]
        state = "waiting"
        if reset:
            due = max(stop.at, reset) + 30
        elif attempt < len(BACKOFF):
            due = stop.at + BACKOFF[attempt]
            attempt += 1
        else:
            due = stop.at
            state = "exhausted"
        db.execute("UPDATE jobs SET state='superseded' WHERE sid=? AND harness=? AND state='waiting'",
                   (sid, harness))
        db.execute("""INSERT OR IGNORE INTO jobs
                    (harness,sid,owner,event,cwd,provider,due,attempt,state,updated)
                    VALUES(?,?,?,?,?,?,?,?,?,?)""",
                   (harness, sid, owner, stop.event, stop.cwd, stop.provider, due, attempt, state, time.time()))
        return db.execute("SELECT * FROM jobs WHERE harness=? AND sid=? AND event=?",
                          (harness, sid, stop.event)).fetchone()


def finish(db, job, state):
    # Backoff compares the next failure with the claim time, even after a later scan.
    updated = job["updated"] if state == "advanced" else time.time()
    with db:
        db.execute("UPDATE jobs SET state=?,updated=? WHERE id=? AND state=?",
                   (state, updated, job["id"], job["state"]))


def claim(db, job):
    with db:
        return db.execute("""UPDATE jobs SET state='claimed',updated=? WHERE id=? AND state='waiting'
            AND due<=? AND NOT EXISTS (SELECT 1 FROM settings WHERE key='paused')""",
                          (time.time(), job["id"], time.time())).rowcount == 1


def xmsg(*args):
    result = subprocess.run(["xmsg", *args, "--json"], capture_output=True, check=True, timeout=15)
    return json.loads(result.stdout)


def live():
    # xmsg lists the daemon first, then peers. "local" can be a peer name.
    listing = xmsg("list", "--kind", "instance", "--limit", "500")
    nodes = listing["nodes"]
    if not nodes or nodes[0].get("status") != "ok" or listing.get("truncated") is not False:
        raise ValueError("incomplete roster")
    if listing.get("total") != len(listing["recipients"]):
        raise ValueError("incomplete roster")
    local = nodes[0]["node"]
    if not local:
        raise ValueError("missing local node")
    sessions = {}
    for row in listing["recipients"]:
        sid, _, node = row["address"].partition("@")
        if node != local or row["node"] != local or row.get("status") != "live":
            continue
        if not re.fullmatch(r"[\da-f-]{36}", sid):
            continue
        if row.get("harness") in ("agy", "claude", "codex"):
            sessions[(row["harness"], sid)] = str(row["registered_at"])
    return local, sessions


def process_alive(owner):
    try:
        pid = int(owner)
        if pid <= 0:
            return False
        os.kill(pid, 0)
    except (ProcessLookupError, ValueError, OverflowError):
        return False
    except PermissionError:
        return True
    return True


ERRORS = (OSError, ValueError, KeyError, TypeError, sqlite3.Error, subprocess.SubprocessError)


def scan(db, initial):
    local, sessions = live()
    for job in db.execute("SELECT * FROM jobs WHERE state IN ('waiting','submitted','claimed')").fetchall():
        key = job["harness"], job["sid"]
        if key[0] in ("pi", "opencode"):
            if job["state"] == "waiting" and not process_alive(job["owner"]):
                finish(db, job, "closed")
        elif sessions.get(key) != job["owner"]:
            finish(db, job, "closed")
    for (harness, sid), owner in sessions.items():
        try:
            stop = transcript_stop(harness, sid)
            old = db.execute("SELECT * FROM jobs WHERE sid=? AND harness=? ORDER BY id DESC LIMIT 1",
                             (sid, harness)).fetchone()
            if old and (not stop or old["event"] != stop.event):
                if old["state"] == "waiting":
                    finish(db, old, "superseded")
                elif old["state"] in ("claimed", "submitted"):
                    finish(db, old, "advanced")
            if not stop or stop.at < float(owner) - 1:
                continue
            job = schedule(db, harness, sid, owner, stop, initial.get(harness))
            if not job or job["state"] != "waiting" or job["owner"] != owner or time.time() < job["due"]:
                continue
            node, current = live()
            if node != local or current.get((harness, sid)) != owner or transcript_stop(harness, sid) != stop:
                continue
            if claim(db, job):
                key = hashlib.sha256(f"{harness}:{sid}:{stop.event}".encode()).hexdigest()
                try:
                    xmsg("send", f"{sid}@{local}", PROMPT, "--idempotency-key", key)
                except ERRORS:
                    state = "unconfirmed"
                else:
                    state = "submitted"
                with db:
                    db.execute("UPDATE jobs SET state=? WHERE id=?", (state, job["id"]))
        except ERRORS as error:
            print(harness, sid, type(error).__name__, file=sys.stderr)


def wait_native(db, harness, sid):
    parent = os.getppid()
    if harness == "pi":
        data = json.load(sys.stdin)
        stop = Stop(str(data["at"]), data["at"] / 1000, data["error"], os.getcwd(), data["provider"])
    else:
        stop = opencode_stop(sid)
    job = schedule(db, harness, sid, str(os.getpid()), stop)
    if not job or job["owner"] != str(os.getpid()):
        return
    while job["state"] == "waiting":
        if os.getppid() != parent or (harness == "opencode" and opencode_stop(sid) != stop):
            finish(db, job, "superseded")
            return
        if time.time() >= job["due"] and claim(db, job):
            print(PROMPT, flush=True)
            with db:
                db.execute("UPDATE jobs SET state='released' WHERE id=?", (job["id"],))
            return
        time.sleep(5)
        job = db.execute("SELECT * FROM jobs WHERE id=?", (job["id"],)).fetchone()


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for cmd in ("status", "pause", "resume"):
        commands.add_parser(cmd)
    commands.add_parser("cancel").add_argument("sid")
    serve = commands.add_parser("serve")
    serve.add_argument("--initial", action="append", default=[], metavar="HARNESS=ISO_TIME")
    native = commands.add_parser("wait")
    native.add_argument("harness", choices=("pi", "opencode"))
    native.add_argument("sid")
    args = parser.parse_args()
    with closing(connect()) as db:
        if args.command == "serve":
            initial = {}
            for item in args.initial:
                name, stamp = item.split("=", 1)
                initial[name] = datetime.fromisoformat(stamp).timestamp()
            while True:
                try:
                    scan(db, initial)
                except ERRORS as error:
                    print("retry scan failed:", type(error).__name__, file=sys.stderr)
                time.sleep(15)
        elif args.command == "wait":
            wait_native(db, args.harness, args.sid)
        elif args.command == "status":
            print("paused" if db.execute("SELECT 1 FROM settings WHERE key='paused'").fetchone() else "enabled")
            for row in db.execute("SELECT * FROM jobs ORDER BY state='waiting' DESC, id DESC LIMIT 100"):
                print(row["harness"], row["sid"], row["state"], datetime.fromtimestamp(row["due"]).astimezone())
        else:
            with db:
                if args.command == "pause":
                    db.execute("INSERT OR IGNORE INTO settings VALUES('paused','1')")
                elif args.command == "resume":
                    db.execute("DELETE FROM settings WHERE key='paused'")
                elif not db.execute("UPDATE jobs SET state='cancelled' WHERE sid=? AND state='waiting'",
                                    (args.sid,)).rowcount:
                    parser.error("no waiting retry for that session")


if __name__ == "__main__":
    main()
