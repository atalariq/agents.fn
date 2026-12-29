import base64
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/rex-control-bridge.py"
WORKER = "98aa60d3-3780-4bf3-87b1-c83d5eb638b0"
INSTANCE = "ebb9bda0-387e-4caa-b4a9-49721df4e602"
SESSION = f"session:{INSTANCE}"
BLOCK = f"block:{WORKER}"
ADDRESS = f"{INSTANCE}~2@local-node"
MESSAGE = "01ARZ3NDEKTSV4RRFFQ69G5FAV"


@unittest.skipUnless(SCRIPT.exists(), "The bridge has not been implemented")
class BridgeTests(unittest.TestCase):
    def setUp(self):
        spec = importlib.util.spec_from_file_location("rex_control_bridge", SCRIPT)
        assert spec is not None and spec.loader is not None
        self.mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.mod)
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.calls = []
        self.actual_instance = INSTANCE
        self.actual_birth = "54321"
        self.actual_address = ADDRESS
        self.truncated = False
        self.transport = "queued"
        self.bridge = self.mod.Bridge(self.root, "unix:///fake/rex.sock", self.command)
        self.worker = {
            "worker_id": WORKER, "instance_id": INSTANCE, "session_id": SESSION,
            "block_id": BLOCK, "pid": 27, "birth": "54321", "cwd": str(self.root),
            "node": "local-node", "address": ADDRESS, "pi": sys.executable,
        }
        self.directory = self.root / WORKER
        self.directory.mkdir(mode=0o700)
        (self.directory / "worker.json").write_text(json.dumps(self.worker))
        self.proc = patch.object(self.mod, "process_birth", side_effect=self.process_birth)
        self.proc.start()
        self.addCleanup(self.proc.stop)

    def process_birth(self, pid, block, worker):
        self.assertEqual((pid, block, worker), (27, BLOCK, WORKER))
        return self.actual_birth

    def command(self, args, *, stdin=None):
        self.calls.append((args, stdin))
        if "server.status" in args:
            return {"instance_id": self.actual_instance}
        if "process" in args:
            self.assertEqual(args[-5:], ["-s", SESSION, "-b", BLOCK, "process"])
            return {"child": {"name": "pi", "path": sys.executable, "pid": 27, "cwd": str(self.root)}, "last_exit": None}
        if "list" in args and args[0] == "xmsg":
            return {"nodes": [{"node": "local-node", "status": "ok"}], "truncated": self.truncated,
                    "recipients": [{"address": self.actual_address, "node": "local-node", "harness": "pi", "status": "live", "label": WORKER}]}
        if "locate" in args:
            return {"nodes": [{"node": "local-node", "status": "ok"}], "locators": [
                {"native_id": WORKER, "reason": "live", "recipient": {"address": self.actual_address, "harness": "pi"}}
            ]}
        if "send" in args:
            return {"message_id": MESSAGE, "address": ADDRESS, "outcome": "queued"}
        if "show" in args:
            return {"id": MESSAGE, "sessionId": ADDRESS.split("@")[0], "outcome": self.transport, "recipientHarness": "pi"}
        if "block.close" in args:
            assert stdin is not None
            self.assertEqual(json.loads(stdin), {"session_id": SESSION, "block_id": BLOCK})
            return {}
        self.fail(f"Unexpected call: {args}")

    def test_prompt_passes_as_data_to_exact_address_with_idempotency_key(self):
        body = "$(echo not-a-shell)\n/quit"
        result = self.bridge.send(WORKER, "test-dispatch-1", body)
        self.assertEqual(result["message_id"], MESSAGE)
        self.assertEqual(result["transport"], "queued")
        send, stdin = self.calls[-1]
        self.assertEqual(send, ["xmsg", "send", "--json", "--idempotency-key", f"{WORKER}:test-dispatch-1", ADDRESS, "-"])
        self.assertIsNotNone(stdin)
        assert stdin is not None
        prefix, nonce, encoded = stdin.split()
        self.assertEqual(prefix, "rex-bridge")
        self.assertRegex(nonce, r"^[0-9a-f]{32}$")
        self.assertEqual(base64.b64decode(encoded).decode(), body)
        self.bridge.send(WORKER, "test-dispatch-1", body)
        self.assertEqual(self.calls[-1], (send, stdin))
        with self.assertRaises(self.mod.BridgeError):
            self.bridge.send(WORKER, "test-dispatch-1", "Different prompt")

    def test_rejects_changed_server_pid_generation_fork_and_truncated_roster(self):
        for key, stale in (("actual_instance", WORKER), ("actual_birth", "99999"),
                           ("actual_address", f"{INSTANCE}~3@local-node"), ("truncated", True)):
            with self.subTest(key=key):
                previous = getattr(self, key)
                setattr(self, key, stale)
                self.calls.clear()
                with self.assertRaises(self.mod.BridgeError):
                    self.bridge.send(WORKER, "test-dispatch-1", "Do not deliver")
                self.assertFalse(any("send" in args for args, _ in self.calls))
                setattr(self, key, previous)

    def test_ack_start_and_completion_are_separate(self):
        self.assertEqual(self.bridge.summary(WORKER, MESSAGE)["state"], "queued")
        self.transport = "delivered"
        self.assertEqual(self.bridge.summary(WORKER, MESSAGE)["state"], "acknowledged")
        receipt = self.directory / f"{MESSAGE}.json"
        receipt.write_text(json.dumps({"state": "running"}))
        self.assertEqual(self.bridge.summary(WORKER, MESSAGE)["state"], "running")
        receipt.write_text(json.dumps({"state": "done", "summary": "proof"}))
        self.assertEqual(self.bridge.summary(WORKER, MESSAGE), {
            "message_id": MESSAGE, "transport": "delivered", "state": "done", "summary": "proof",
        })

    def test_stop_closes_only_validated_block(self):
        self.bridge.stop(WORKER)
        self.assertIn("block.close", self.calls[-1][0])
        self.assertFalse(any("session.destroy" in args for args, _ in self.calls))

    def test_rejects_path_like_ids(self):
        with self.assertRaises(self.mod.BridgeError):
            self.bridge.summary(WORKER, "../../auth.json")
        with self.assertRaises(self.mod.BridgeError):
            self.bridge.stop("../wrong-target")


class EntryPointTests(unittest.TestCase):
    def test_cli_advertises_the_five_operations(self):
        result = subprocess.run([sys.executable, str(SCRIPT), "--help"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, "The control bridge CLI is not available")
        for command in ("list_workers", "dispatch_worker", "send_to_worker", "read_worker_summary", "stop_worker"):
            self.assertIn(command, result.stdout)


if __name__ == "__main__":
    unittest.main()
