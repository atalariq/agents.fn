#!/usr/bin/env python3
"""Run a durable task loop over rex-control-bridge.py using Pi workers."""

import argparse
import fcntl
import importlib.util
import json
import os
import re
import sqlite3
import sys
import time
from contextlib import closing, contextmanager
from pathlib import Path

ID = r"[A-Za-z0-9_-]{1,64}"
UUID = r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}"
MESSAGE = r"[0-9A-HJKMNP-TV-Z]{26}"


class CoordinatorError(Exception):
    pass


def checked(pattern, value, label):
    if not isinstance(value, str) or not re.fullmatch(pattern, value):
        raise CoordinatorError(f"Invalid {label}")
    return value


def load_bridge_module():
    path = Path(__file__).with_name("rex-control-bridge.py")
    spec = importlib.util.spec_from_file_location("rex_control_bridge", path)
    if spec is None or spec.loader is None:
        raise CoordinatorError("Cannot load rex-control-bridge.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def public_task(row):
    return {
        key: row[key]
        for key in (
            "id",
            "cwd",
            "state",
            "worker_id",
            "message_id",
            "summary",
            "error",
            "created_at",
            "updated_at",
        )
    }


class Coordinator:
    def __init__(
        self,
        db_path,
        bridge,
        *,
        profile=None,
        extension=None,
        model=None,
        max_workers=1,
        poll_interval=1.0,
        sleep=time.sleep,
    ):
        if not 1 <= max_workers <= 10:
            raise CoordinatorError("max_workers must be between 1 and 10")
        if poll_interval <= 0:
            raise CoordinatorError("poll_interval must be positive")
        self.db_path = Path(db_path)
        self.bridge = bridge
        self.profile = profile
        self.extension = extension
        self.model = model
        self.max_workers = max_workers
        self.poll_interval = poll_interval
        self.sleep = sleep
        self.db_path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        self._init_db()

    def _connect(self):
        db = sqlite3.connect(self.db_path, timeout=30, isolation_level=None)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA busy_timeout = 30000")
        db.execute("PRAGMA foreign_keys = ON")
        return db

    @contextmanager
    def _transaction(self):
        db = self._connect()
        try:
            db.execute("BEGIN IMMEDIATE")
            yield db
            db.execute("COMMIT")
        except BaseException:
            db.execute("ROLLBACK")
            raise
        finally:
            db.close()

    @contextmanager
    def _read(self):
        with closing(self._connect()) as db:
            yield db

    def _init_db(self):
        with closing(self._connect()) as db:
            db.execute("PRAGMA journal_mode = WAL")
            db.execute(
                """
                CREATE TABLE IF NOT EXISTS tasks (
                    id TEXT PRIMARY KEY,
                    cwd TEXT NOT NULL,
                    prompt TEXT NOT NULL,
                    state TEXT NOT NULL CHECK (state IN ('queued', 'dispatching', 'running', 'done', 'failed')),
                    worker_id TEXT,
                    message_id TEXT,
                    summary TEXT,
                    error TEXT,
                    created_at REAL NOT NULL,
                    updated_at REAL NOT NULL
                )
                """
            )
            db.execute(
                """
                CREATE TABLE IF NOT EXISTS workers (
                    cwd TEXT PRIMARY KEY,
                    worker_id TEXT NOT NULL,
                    updated_at REAL NOT NULL
                )
                """
            )
            db.execute("PRAGMA user_version = 1")

    def submit(self, task_id, cwd, prompt):
        checked(ID, task_id, "task ID")
        cwd = str(Path(cwd).resolve())
        if not Path(cwd).is_dir():
            raise CoordinatorError("Task cwd must be an existing directory")
        if (
            not isinstance(prompt, str)
            or not prompt.strip()
            or len(prompt.encode()) > 12_000
        ):
            raise CoordinatorError("Task prompt must contain 1–12000 UTF-8 bytes")
        now = time.time()
        with self._transaction() as db:
            row = db.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
            if row is not None:
                if row["cwd"] == cwd and row["prompt"] == prompt:
                    return public_task(row)
                raise CoordinatorError(
                    "Task ID already exists with a different cwd or prompt"
                )
            db.execute(
                "INSERT INTO tasks (id, cwd, prompt, state, created_at, updated_at) VALUES (?, ?, ?, 'queued', ?, ?)",
                (task_id, cwd, prompt, now, now),
            )
            return public_task(
                db.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
            )

    def list_tasks(self):
        with self._read() as db:
            rows = db.execute("SELECT * FROM tasks ORDER BY created_at, id").fetchall()
        return [public_task(row) for row in rows]

    def _counts(self):
        with self._read() as db:
            rows = db.execute(
                "SELECT state, COUNT(*) AS n FROM tasks GROUP BY state"
            ).fetchall()
        return {row["state"]: row["n"] for row in rows}

    def _reset_dispatching(self):
        with self._transaction() as db:
            db.execute(
                "UPDATE tasks SET state = 'queued', updated_at = ? WHERE state = 'dispatching'",
                (time.time(),),
            )

    def _claim_next(self):
        now = time.time()
        with self._transaction() as db:
            active = db.execute(
                "SELECT cwd FROM tasks WHERE state IN ('dispatching', 'running')"
            ).fetchall()
            if len(active) >= self.max_workers:
                return None
            active_cwds = {row["cwd"] for row in active}
            queued = db.execute(
                "SELECT id, cwd, prompt FROM tasks WHERE state = 'queued' ORDER BY created_at, id"
            ).fetchall()
            for row in queued:
                if row["cwd"] in active_cwds:
                    continue
                changed = db.execute(
                    "UPDATE tasks SET state = 'dispatching', updated_at = ? WHERE id = ? AND state = 'queued'",
                    (now, row["id"]),
                ).rowcount
                if changed == 1:
                    return {"id": row["id"], "cwd": row["cwd"], "prompt": row["prompt"]}
            return None

    def _live_workers(self):
        try:
            payload = self.bridge.list()
        except Exception as exc:
            raise CoordinatorError(f"Cannot list bridge workers: {exc}") from exc
        rows = payload.get("workers") if isinstance(payload, dict) else None
        if not isinstance(rows, list):
            raise CoordinatorError("Bridge returned an invalid worker list")
        return {
            row.get("worker_id"): row
            for row in rows
            if isinstance(row, dict) and row.get("state") == "live"
        }

    def _worker_for_cwd(self, cwd, live):
        with self._read() as db:
            row = db.execute(
                "SELECT worker_id FROM workers WHERE cwd = ?", (cwd,)
            ).fetchone()
        if row is not None and row["worker_id"] in live:
            return row["worker_id"]
        if self.profile is None or self.extension is None:
            raise CoordinatorError(
                "Coordinator run needs profile and xmsg extension to dispatch workers"
            )
        try:
            worker = self.bridge.dispatch(
                Path(cwd), Path(self.profile), Path(self.extension), self.model
            )
        except Exception as exc:
            raise CoordinatorError(f"Worker dispatch failed: {exc}") from exc
        worker_id = checked(
            UUID,
            worker.get("worker_id") if isinstance(worker, dict) else None,
            "worker ID",
        )
        with self._transaction() as db:
            db.execute(
                """
                INSERT INTO workers (cwd, worker_id, updated_at) VALUES (?, ?, ?)
                ON CONFLICT(cwd) DO UPDATE SET worker_id = excluded.worker_id, updated_at = excluded.updated_at
                """,
                (cwd, worker_id, time.time()),
            )
        return worker_id

    def _finish(self, task_id, state, *, summary=None, error=None):
        with self._transaction() as db:
            db.execute(
                "UPDATE tasks SET state = ?, summary = ?, error = ?, updated_at = ? WHERE id = ?",
                (state, summary, error, time.time(), task_id),
            )

    def _fail(self, task_id, error):
        self._finish(task_id, "failed", error=error)

    def _reconcile(self):
        with self._read() as db:
            rows = db.execute(
                "SELECT id, worker_id, message_id FROM tasks WHERE state = 'running'"
            ).fetchall()
        for row in rows:
            try:
                result = self.bridge.summary(row["worker_id"], row["message_id"])
                state = result.get("state") if isinstance(result, dict) else None
            except Exception as exc:  # noqa: BLE001
                self._fail(
                    row["id"], f"Cannot verify worker result; not re-dispatched: {exc}"
                )
                continue
            if state == "done":
                self._finish(row["id"], "done", summary=result.get("summary", ""))
            elif state in ("failed", "aborted"):
                self._finish(row["id"], "failed", error=f"Worker {state}")
            elif state not in ("queued", "acknowledged", "running"):
                self._finish(
                    row["id"], "failed", error=f"Unknown worker state: {state}"
                )

    def _start_one(self):
        task = self._claim_next()
        if task is None:
            return False
        try:
            live = self._live_workers()
            worker_id = self._worker_for_cwd(task["cwd"], live)
            result = self.bridge.send(worker_id, "task-" + task["id"], task["prompt"])
            if not isinstance(result, dict):
                raise CoordinatorError("Bridge send returned an invalid response")
            message_id = checked(MESSAGE, result.get("message_id"), "message ID")
            with self._transaction() as db:
                db.execute(
                    "UPDATE tasks SET state = 'running', worker_id = ?, message_id = ?, updated_at = ? WHERE id = ?",
                    (worker_id, message_id, time.time(), task["id"]),
                )
        except Exception as exc:  # noqa: BLE001
            self._fail(task["id"], f"Task dispatch failed; not retried: {exc}")
        return True

    def run(self):
        lock_path = self.db_path.with_suffix(".lock")
        with lock_path.open("a", encoding="utf-8") as lock:
            try:
                fcntl.flock(lock.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError as exc:
                raise CoordinatorError("Another coordinator loop is running") from exc
            try:
                self._reset_dispatching()
                while True:
                    self._reconcile()
                    started = 0
                    while self._start_one():
                        started += 1
                    counts = self._counts()
                    if not any(
                        counts.get(state, 0)
                        for state in ("queued", "dispatching", "running")
                    ):
                        break
                    if counts.get("running", 0) == 0 and started == 0:
                        raise CoordinatorError(
                            "Coordinator made no progress while tasks remain"
                        )
                    self.sleep(self.poll_interval)
            finally:
                fcntl.flock(lock.fileno(), fcntl.LOCK_UN)
        return {"tasks": self.list_tasks()}


def ensure_private_directory(path):
    path.mkdir(mode=0o700, parents=True, exist_ok=True)
    if (
        path.is_symlink()
        or path.stat().st_uid != os.getuid()
        or path.stat().st_mode & 0o077
    ):
        raise CoordinatorError(
            f"Directory must be private and owned by the current user: {path}"
        )


def main():
    runtime = Path(os.environ.get("XDG_RUNTIME_DIR", f"/run/user/{os.getuid()}"))
    state_home = Path(os.environ.get("XDG_STATE_HOME", Path.home() / ".local/state"))
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--db", type=Path, default=state_home / "rex-coordinator/coordinator.db"
    )
    parser.add_argument(
        "--bridge-state-dir", type=Path, default=runtime / "rex-control-bridge"
    )
    parser.add_argument("--server", default=f"unix://{runtime}/rex/server.sock")
    operations = parser.add_subparsers(dest="operation", required=True)
    submit = operations.add_parser(
        "submit", help="enqueue a task from a prompt file or stdin (-)"
    )
    submit.add_argument("--id", required=True)
    submit.add_argument("--cwd", type=Path, required=True)
    submit.add_argument("--prompt-file", type=Path, required=True)
    operations.add_parser("list", help="list tasks without prompts")
    run = operations.add_parser(
        "run", help="dispatch queued tasks and poll until they finish"
    )
    run.add_argument("--profile", type=Path, required=True)
    run.add_argument("--xmsg-extension", type=Path, required=True)
    run.add_argument("--model")
    run.add_argument("--max-workers", type=int, default=1)
    run.add_argument("--poll", type=float, default=1.0)
    args = parser.parse_args()

    try:
        ensure_private_directory(args.db.parent)
        if args.operation == "submit":
            if str(args.prompt_file) == "-":
                prompt = sys.stdin.read(12_001)
            else:
                prompt = args.prompt_file.read_text(encoding="utf-8")
            result = Coordinator(args.db, None).submit(args.id, args.cwd, prompt)
        elif args.operation == "list":
            result = {"tasks": Coordinator(args.db, None).list_tasks()}
        else:
            ensure_private_directory(args.bridge_state_dir)
            bridge_module = load_bridge_module()
            bridge = bridge_module.Bridge(args.bridge_state_dir, args.server)
            coordinator = Coordinator(
                args.db,
                bridge,
                profile=args.profile.resolve(),
                extension=args.xmsg_extension.resolve(),
                model=args.model,
                max_workers=args.max_workers,
                poll_interval=args.poll,
            )
            result = coordinator.run()
        print(json.dumps(result))
        tasks = result.get("tasks", []) if isinstance(result, dict) else []
        return 1 if any(task.get("state") == "failed" for task in tasks) else 0
    except (
        CoordinatorError,
        OSError,
        sqlite3.Error,
        ValueError,
        KeyError,
        TypeError,
    ) as exc:
        message = (
            str(exc)
            if isinstance(exc, CoordinatorError)
            else "Invalid coordinator state or service response"
        )
        print(json.dumps({"error": message}), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
