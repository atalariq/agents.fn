import importlib.util
import json
import sqlite3
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/rex-coordinator.py"


class FakeBridge:
    def __init__(self, summary=None):
        self.workers = {}
        self.dispatched = []
        self.sent = []
        self.summary_calls = []
        self.summary_fn = summary or (
            lambda worker, message: {"state": "done", "summary": "worker summary"}
        )
        self.counter = 0

    def list(self):
        return {
            "workers": [
                {"worker_id": worker, "state": state}
                for worker, state in self.workers.items()
            ]
        }

    def dispatch(self, cwd, profile, extension, model=None):
        self.counter += 1
        worker_id = f"00000000-0000-4000-8000-{self.counter:012d}"
        self.workers[worker_id] = "live"
        self.dispatched.append((str(cwd), str(profile), str(extension), model))
        return {"worker_id": worker_id}

    def send(self, worker_id, key, body):
        self.sent.append((worker_id, key, body))
        message_id = f"{len(self.sent):026d}"
        return {"message_id": message_id, "transport": "queued"}

    def summary(self, worker_id, message_id):
        self.summary_calls.append((worker_id, message_id))
        value = self.summary_fn(worker_id, message_id)
        if isinstance(value, Exception):
            raise value
        return {"message_id": message_id, "transport": "delivered", **value}


@unittest.skipUnless(SCRIPT.exists(), "The coordinator has not been implemented")
class CoordinatorTests(unittest.TestCase):
    def setUp(self):
        spec = importlib.util.spec_from_file_location("rex_coordinator", SCRIPT)
        assert spec is not None and spec.loader is not None
        self.mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.mod)
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.cwd1 = self.root / "project-one"
        self.cwd2 = self.root / "project-two"
        self.cwd1.mkdir()
        self.cwd2.mkdir()
        self.db = self.root / "coordinator.db"
        self.profile = self.root / "profile"
        self.extension = self.root / "xmsg.ts"
        self.profile.mkdir()
        self.extension.write_text("export default function () {}\n")

    def make(self, bridge, *, max_workers=1, summary=None):
        return self.mod.Coordinator(
            self.db,
            bridge,
            profile=self.profile,
            extension=self.extension,
            max_workers=max_workers,
            poll_interval=0.01,
            sleep=lambda seconds: None,
        )

    def test_submit_is_idempotent_and_rejects_conflicting_payload(self):
        coordinator = self.make(FakeBridge())
        first = coordinator.submit("task-1", self.cwd1, "Do the work")
        again = coordinator.submit("task-1", self.cwd1, "Do the work")
        self.assertEqual(first["created_at"], again["created_at"])
        self.assertEqual([task["id"] for task in coordinator.list_tasks()], ["task-1"])
        with self.assertRaises(self.mod.CoordinatorError):
            coordinator.submit("task-1", self.cwd1, "Different work")
        with self.assertRaises(self.mod.CoordinatorError):
            coordinator.submit("task-1", self.cwd2, "Do the work")

    def test_two_writers_claim_the_same_task_once(self):
        coordinator = self.make(FakeBridge())
        coordinator.submit("task-1", self.cwd1, "Only one winner")
        barrier = threading.Barrier(2)
        results = []

        def claim():
            contender = self.make(FakeBridge())
            barrier.wait()
            results.append(contender._claim_next())

        threads = [threading.Thread(target=claim) for _ in range(2)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        winners = [result for result in results if result is not None]
        self.assertEqual(len(winners), 1, results)
        self.assertEqual(winners[0]["id"], "task-1")
        self.assertEqual(coordinator.list_tasks()[0]["state"], "dispatching")

    def test_worker_is_reused_per_cwd_and_tasks_run_in_order(self):
        bridge = FakeBridge()
        coordinator = self.make(bridge)
        coordinator.submit("task-1", self.cwd1, "First")
        coordinator.submit("task-2", self.cwd1, "Second")
        result = coordinator.run()
        self.assertEqual(len(bridge.dispatched), 1)
        self.assertEqual(
            [key for _, key, _ in bridge.sent], ["task-task-1", "task-task-2"]
        )
        self.assertEqual(len({worker for worker, _, _ in bridge.sent}), 1)
        self.assertEqual([task["state"] for task in result["tasks"]], ["done", "done"])
        self.assertEqual(
            [task["summary"] for task in result["tasks"]],
            ["worker summary", "worker summary"],
        )

    def test_claims_respect_worker_limit_and_one_active_task_per_cwd(self):
        coordinator = self.make(FakeBridge(), max_workers=2)
        coordinator.submit("task-a", self.cwd1, "A")
        coordinator.submit("task-b", self.cwd1, "B")
        coordinator.submit("task-c", self.cwd2, "C")
        self.assertEqual(coordinator._claim_next()["id"], "task-a")
        self.assertEqual(coordinator._claim_next()["id"], "task-c")
        self.assertIsNone(coordinator._claim_next())

    def test_restart_reconciles_running_task_without_resending(self):
        bridge = FakeBridge()
        coordinator = self.make(bridge)
        coordinator.submit("task-1", self.cwd1, "Work")
        worker_id = "11111111-1111-4111-8111-111111111111"
        message_id = "01ARZ3NDEKTSV4RRFFQ69G5FAV"
        with sqlite3.connect(self.db) as db:
            db.execute(
                "UPDATE tasks SET state='running', worker_id=?, message_id=? WHERE id='task-1'",
                (worker_id, message_id),
            )
        bridge.workers[worker_id] = "live"
        result = self.make(bridge).run()
        self.assertEqual(bridge.dispatched, [])
        self.assertEqual(bridge.sent, [])
        self.assertEqual(result["tasks"][0]["state"], "done")

    def test_uncertain_result_is_failed_without_retry(self):
        bridge = FakeBridge(
            summary=lambda worker, message: RuntimeError("service unreachable")
        )
        coordinator = self.make(bridge)
        coordinator.submit("task-1", self.cwd1, "Work")
        with sqlite3.connect(self.db) as db:
            db.execute(
                "UPDATE tasks SET state='running', worker_id=?, message_id=? WHERE id='task-1'",
                ("11111111-1111-4111-8111-111111111111", "01ARZ3NDEKTSV4RRFFQ69G5FAV"),
            )
        result = coordinator.run()
        self.assertEqual(bridge.dispatched, [])
        self.assertEqual(bridge.sent, [])
        self.assertEqual(result["tasks"][0]["state"], "failed")
        self.assertIn("not re-dispatched", result["tasks"][0]["error"])

    def test_failed_dispatch_does_not_block_later_tasks(self):
        bridge = FakeBridge()
        original_dispatch = bridge.dispatch

        def dispatch(cwd, profile, extension, model=None):
            if len(bridge.dispatched) == 0:
                bridge.dispatched.append(
                    (str(cwd), str(profile), str(extension), model)
                )
                raise RuntimeError("Rex unavailable")
            return original_dispatch(cwd, profile, extension, model)

        bridge.dispatch = dispatch
        coordinator = self.make(bridge)
        coordinator.submit("task-1", self.cwd1, "Fails")
        coordinator.submit("task-2", self.cwd2, "Works")
        result = coordinator.run()
        states = {task["id"]: task["state"] for task in result["tasks"]}
        self.assertEqual(states, {"task-1": "failed", "task-2": "done"})
        self.assertEqual(len(bridge.sent), 1)


class EntryPointTests(unittest.TestCase):
    def test_cli_advertises_commands(self):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--help"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        for command in ("submit", "list", "run"):
            self.assertIn(command, result.stdout)

    @unittest.skipUnless(SCRIPT.exists(), "The coordinator has not been implemented")
    def test_submit_and_list_round_trip(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            db = root / "state" / "coordinator.db"
            cwd = root / "repo"
            cwd.mkdir()
            prompt = root / "prompt.txt"
            prompt.write_text("Plan the work\n")
            submit = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "--db",
                    str(db),
                    "submit",
                    "--id",
                    "task-1",
                    "--cwd",
                    str(cwd),
                    "--prompt-file",
                    str(prompt),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(submit.returncode, 0, submit.stderr)
            self.assertEqual(json.loads(submit.stdout)["state"], "queued")
            listing = subprocess.run(
                [sys.executable, str(SCRIPT), "--db", str(db), "list"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(listing.returncode, 0, listing.stderr)
            self.assertEqual(
                [task["id"] for task in json.loads(listing.stdout)["tasks"]], ["task-1"]
            )


if __name__ == "__main__":
    unittest.main()
