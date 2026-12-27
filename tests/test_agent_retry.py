#!/usr/bin/env python3
"""Offline tests for agent-retry. Requires Python 3.11+."""

import json
import os
import runpy
import sqlite3
import tempfile
import time
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import Mock, patch

retry = runpy.run_path(str(Path(__file__).resolve().parents[1] / "scripts/agent-retry.py"))
runtime = retry["scan"].__globals__
Stop = retry["Stop"]
SID = "11111111-2222-3333-4444-555555555555"


class RetryTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.enterContext(patch.dict(os.environ, XDG_STATE_HOME=tmp.name, XDG_DATA_HOME=tmp.name))
        self.enterContext(patch.dict(runtime, HOME=self.home))
        self.db = retry["connect"]()
        self.addCleanup(self.db.close)

    def test_reset(self):
        stamp = datetime.fromisoformat("2026-01-02T23:00:00").timestamp()
        for error, seconds in [
            ("You've hit your limit · resets 5:10am", 22200),
            ("You’ve hit your usage limit. Try again at 5:14 AM.", 22440),
            ("RESOURCE_EXHAUSTED Resets in 3h56m15s", 14175),
            ("try again in 20 minutes", 1200),
            ('{"resets_in_seconds": 180}', 180),
        ]:
            self.assertEqual(retry["reset_time"](error, stamp), stamp + seconds)
        self.assertEqual(retry["reset_time"]('{"resets_at": 2000000000}', stamp), 2000000000)

    def test_agy_fatal_step_and_new_input(self):
        folder = self.home / ".gemini/antigravity-cli/conversations"
        folder.mkdir(parents=True)
        with sqlite3.connect(folder / (SID + ".db")) as db:
            db.execute("CREATE TABLE steps (idx,step_type,status,step_payload)")
            payload = b'Individual quota reached. "quotaResetTimeStamp": "2026-01-01T12:00:00Z"\x28\x01\x30\x01'
            db.execute("INSERT INTO steps VALUES (1,17,3,?)", (payload,))
        stop = retry["agy_stop"](SID)
        self.assertEqual(retry["reset_time"](stop.error, stop.at), 1767268800)
        with db:
            db.execute("INSERT INTO steps VALUES (2,14,3,?)", (payload,))
        self.assertIsNone(retry["agy_stop"](SID))
        db.close()

    def test_trusted_failures_only(self):
        folder = self.home / ".claude/projects/test"
        folder.mkdir(parents=True)
        path = folder / (SID + ".jsonl")
        msg = dict(type="assistant", uuid="error-id", timestamp="2026-01-01T12:00:00Z",
                   message={"content": [{"text": "You've hit your limit"}]})
        path.write_text(json.dumps(msg))
        self.assertIsNone(retry["transcript_stop"]("claude", SID))
        msg["isApiErrorMessage"] = True
        path.write_text(json.dumps(msg))
        self.assertEqual(retry["transcript_stop"]("claude", SID).event, "error-id")
        msg["message"]["content"] = [{"text": "You've hit your 5-hour limit"}]
        msg["apiErrorParams"] = {"rate_limit_info": {"status": "rejected", "resetsAt": 2000000000}}
        path.write_text(json.dumps(msg) + '\n{"type":"user","origin":{"kind":"task-notification"}}')
        stop = retry["transcript_stop"]("claude", SID)
        self.assertEqual(retry["schedule"](self.db, "claude", SID, "1", stop)["due"], 2000000030)
        path.write_text(json.dumps(msg) + '\n{"type":"user"}')
        self.assertIsNone(retry["transcript_stop"]("claude", SID))
        folder = self.home / ".codex/sessions/2026/01/01"
        folder.mkdir(parents=True)
        path = folder / ("rollout-" + SID + ".jsonl")
        path.write_text('{"type":"session_meta","payload":{}}\n' + json.dumps({
            "type": "event_msg", "timestamp": msg["timestamp"],
            "payload": {"type": "task_complete", "turn_id": "t", "error": {"message": "usage limit"}}
        }))
        self.assertEqual(retry["transcript_stop"]("codex", SID).event, "t")
        with path.open("a") as stream:
            stream.write('\n{"type":"event_msg","payload":{"type":"turn_aborted"}}')
        self.assertIsNone(retry["transcript_stop"]("codex", SID))

    def test_opencode_only_idle_failed_root(self):
        folder = self.home / "opencode"
        folder.mkdir()
        db = sqlite3.connect(folder / "opencode.db")
        self.addCleanup(db.close)
        db.executescript("""
            CREATE TABLE session_message (session_id,id,type,data,seq);
            CREATE TABLE session_v2 (id,parent_id,time_archived,time_busy,time_suspended,directory,model);
            INSERT INTO session_v2 VALUES ('a',NULL,NULL,NULL,NULL,'work','model');
            INSERT INTO session_message VALUES ('a','e','idle',
                '{"outcome":"failed","time":{"created":123000},"error":{"message":"usage limit reached"}}',1);
        """)
        self.assertEqual(retry["opencode_stop"]("a").at, 123)
        with db:
            db.execute("UPDATE session_v2 SET time_busy=123")
        self.assertIsNone(retry["opencode_stop"]("a"))

    def test_backoff_and_pause(self):
        now = time.time()
        for i, delay in enumerate([900, 1800, 3600, 0]):
            stop = Stop(str(i), now, "HTTP 429")
            with patch("time.time", return_value=now + delay):
                job = retry["schedule"](self.db, "pi", SID, "1", stop)
                self.assertEqual(job["due"], now + delay)
                self.db.execute("INSERT OR IGNORE INTO settings VALUES ('paused','1')")
                self.assertFalse(retry["claim"](self.db, job))
                self.db.execute("DELETE FROM settings")
                self.assertEqual(retry["claim"](self.db, job), i < 3)
                self.assertFalse(retry["claim"](self.db, job))
            now += delay + 1
        self.assertEqual(job["state"], "exhausted")
        self.assertIsNone(retry["schedule"](self.db, "pi", SID, "1", Stop("x", now, "billing hard limit")))

    def test_scan_exhausts_rapid_failures_between_polls(self):
        sender = Mock()
        now = 10000
        stop = Stop("0", now, "HTTP 429")
        runtime.update(live=lambda: ("laptop", {("agy", SID): "10"}), xmsg=sender,
                       transcript_stop=lambda *_: stop)
        with patch("time.time", side_effect=lambda: now):
            retry["scan"](self.db, {})
            for i, delay in enumerate([900, 1800, 3600], 1):
                job = self.db.execute("SELECT * FROM jobs ORDER BY id DESC LIMIT 1").fetchone()
                self.assertEqual(job["due"], stop.at + delay)
                while now < job["due"]:
                    now += 15
                    retry["scan"](self.db, {})
                self.assertEqual(sender.call_count, i)
                stop = Stop(str(i), now + 1, "HTTP 429")
                now += 15
                retry["scan"](self.db, {})
            now += 7200
            retry["scan"](self.db, {})
        self.assertEqual(sender.call_count, 3)
        self.assertEqual(self.db.execute("SELECT state FROM jobs WHERE event='3'").fetchone()[0], "exhausted")

    def test_local_roster_uses_daemon_identity(self):
        local = "laptop.example"
        roster = {
            "nodes": [{"node": local, "status": "ok"}, {"node": "local", "status": "ok"},
                      {"node": "offline", "status": "timeout"}],
            "truncated": False,
            "total": 2,
            "recipients": [
                dict(address=SID + "@" + node, node=node, status="live", harness="agy", registered_at=owner)
                for node, owner in [("local", 20), (local, 10)]
            ],
        }
        sender = Mock(side_effect=[roster, roster, {}])
        runtime.update(xmsg=sender, transcript_stop=lambda *_: Stop("one", 12, "HTTP 429"))
        retry["scan"](self.db, {})
        for call in sender.call_args_list[:2]:
            self.assertEqual(call.args, ("list", "--kind", "instance", "--limit", "500"))
        self.assertEqual(sender.call_args.args[:2], ("send", SID + "@" + local))
        sender.side_effect = None
        sender.return_value = roster
        roster["recipients"].pop()
        roster["total"] = 1
        self.assertEqual(retry["live"](), (local, {}))

    def test_incomplete_roster_keeps_waiting_jobs(self):
        retry["schedule"](self.db, "agy", SID, "10", Stop("one", 12, "HTTP 429"))
        roster = {"nodes": [{"node": "laptop", "status": "ok"}], "recipients": [], "total": 0, "truncated": False}
        for change in ({"nodes": []}, {"nodes": [{"node": "laptop", "status": "error"}]},
                       {"total": 1}, {"truncated": True}, {"truncated": None}):
            with self.subTest(change=change):
                runtime.update(xmsg=Mock(return_value={**roster, **change}))
                with self.assertRaises(ValueError):
                    retry["scan"](self.db, {})
                self.assertEqual(self.db.execute("SELECT state FROM jobs").fetchone()[0], "waiting")

    def test_native_waiters_survive_scan_without_procfs(self):
        runtime.update(live=lambda: ("laptop", {}))
        for harness in ("pi", "opencode"):
            retry["schedule"](self.db, harness, SID, "123", Stop("one", 12, "HTTP 429"))
        for result, state in [(None, "waiting"), (PermissionError(), "waiting"), (ProcessLookupError(), "closed")]:
            with patch("os.kill", side_effect=result) as kill:
                retry["scan"](self.db, {})
                self.assertEqual(kill.call_count, 2)
                kill.assert_called_with(123, 0)
            self.assertEqual([row[0] for row in self.db.execute("SELECT state FROM jobs")], [state, state])

    def test_restart_and_manual_resume(self):
        sender = Mock()
        sessions = {("agy", SID): "10"}
        stop = Stop("one", 12, "usage limit")
        runtime.update(live=lambda: ("laptop", sessions), xmsg=sender, transcript_stop=lambda *_: stop)
        retry["scan"](self.db, {})
        with retry["connect"]() as db:
            retry["scan"](db, {})
            sender.assert_called_once()
            self.assertEqual(sender.call_args.args[1], SID + "@laptop")
            stop = Stop("two", time.time(), "usage limit")
            retry["scan"](db, {})
            stop = None
            retry["scan"](db, {})
            self.assertEqual(db.execute("SELECT state FROM jobs WHERE event='two'").fetchone()[0], "superseded")
            stop = Stop("three", time.time(), "usage limit")
            retry["scan"](db, {})
            sessions.clear()
            retry["scan"](db, {})
            self.assertEqual(db.execute("SELECT state FROM jobs WHERE event='three'").fetchone()[0], "closed")
            sender.assert_called_once()
        db.close()


if __name__ == "__main__":
    unittest.main()
