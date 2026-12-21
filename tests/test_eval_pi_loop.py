#!/usr/bin/env python3
"""Offline tests for the synthetic Pi compaction evaluator."""
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/eval-pi-loop.py"
spec = importlib.util.spec_from_file_location("eval_pi_loop", SCRIPT)
if spec is None or spec.loader is None:
    raise RuntimeError(f"cannot load {SCRIPT}")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def entries(summary, kept_id="last", compactor="blackhole"):
    return [
        {"type": "session"},
        {"type": "message", "id": "old", "parentId": None, "message": {"role": "user", "content": " ".join(module.FACTS.values()) + " filler" * 100}},
        {"type": "message", "id": "last", "parentId": "old", "message": {"role": "user", "content": module.FACTS["next_action"]}},
        {"type": "compaction", "id": "compact", "parentId": "last", "firstKeptEntryId": kept_id, "summary": summary, "details": {"compactor": compactor}},
    ]


class AssessTest(unittest.TestCase):
    def test_summary_and_tail_count(self):
        result = module.assess(entries(" ".join(v for k, v in module.FACTS.items() if k != "next_action")))
        self.assertTrue(result["passed"])
        self.assertEqual(result["kept_entries"], 1)

    def test_old_raw_history_does_not_count(self):
        result = module.assess(entries("unrelated summary"))
        self.assertFalse(result["passed"])
        self.assertFalse(result["checks"]["restriction"])
        self.assertTrue(result["checks"]["next_action"])

    def test_retain_none_does_not_count_tail(self):
        result = module.assess(entries("unrelated summary", kept_id="compact"))
        self.assertFalse(result["checks"]["next_action"])

    def test_unchanged_or_expanded_context_fails(self):
        all_facts = " ".join(module.FACTS.values())
        uncut = module.assess(entries(all_facts, kept_id="old"))
        self.assertFalse(uncut["checks"]["history_cut"])
        expanded = module.assess(entries(all_facts + " filler" * 200))
        self.assertFalse(expanded["checks"]["context_reduced"])
        self.assertFalse(expanded["passed"])

    def test_invalid_compaction_fails_closed(self):
        with self.assertRaisesRegex(ValueError, "not produced by Blackhole"):
            module.assess(entries("summary", compactor="other"))
        with self.assertRaisesRegex(ValueError, "first kept entry"):
            module.assess(entries("summary", kept_id="missing"))
        with self.assertRaisesRegex(ValueError, "expected one"):
            module.assess([])

    def test_context_edits_and_later_messages_fail_closed(self):
        data = entries("summary")
        data.append({"type": "context_edit", "targetId": "last", "replacement": None})
        with self.assertRaisesRegex(ValueError, "context edits"):
            module.assess(data)
        data = entries("summary")
        data.append({"type": "message", "message": {"role": "user", "content": "later"}})
        with self.assertRaisesRegex(ValueError, "after compaction"):
            module.assess(data)

    def test_branched_or_duplicate_entries_fail_closed(self):
        data = entries("summary")
        data[2]["parentId"] = None
        with self.assertRaisesRegex(ValueError, "linear branch"):
            module.assess(data)
        data = entries("summary")
        data[2]["id"] = "old"
        with self.assertRaisesRegex(ValueError, "linear branch"):
            module.assess(data)
        data = entries("summary")
        data.append({"type": "custom", "id": "later", "parentId": "old"})
        with self.assertRaisesRegex(ValueError, "linear branch"):
            module.assess(data)
        data[-1]["parentId"] = "compact"
        module.assess(data)

    def test_generated_session_has_linear_branch_and_facts(self):
        with tempfile.TemporaryDirectory() as directory:
            session = module.make_session(Path(directory))
            data = [json.loads(line) for line in session.read_text().splitlines()]
        self.assertEqual(data[0]["type"], "session")
        parent = None
        for entry in data[1:]:
            self.assertEqual(entry["parentId"], parent)
            parent = entry["id"]
        text = " ".join(entry["message"]["content"] for entry in data[1:])
        for fact in module.FACTS.values():
            self.assertIn(fact, text)

    def test_rpc_outcomes_and_isolation(self):
        with tempfile.TemporaryDirectory() as directory:
            extension = Path(directory) / "extension.js"
            extension.touch()

            def fake_run(command, **kwargs):
                self.assertEqual(command[0], str(Path("./pi").resolve()))
                self.assertNotIn("OPENAI_API_KEY", kwargs["env"])
                self.assertEqual(kwargs["env"]["HOME"], str(kwargs["cwd"]))
                self.assertIn("--offline", command)
                self.assertIn("--no-extensions", command)
                self.assertEqual(json.loads(kwargs["input"])["message"], "/blackhole")
                session = Path(command[command.index("--session") + 1])
                source = [json.loads(line) for line in session.read_text().splitlines()]
                compact = {"type": "compaction", "id": "compact", "parentId": source[-1]["id"],
                           "firstKeptEntryId": source[-1]["id"], "summary": " ".join(module.FACTS.values()),
                           "details": {"compactor": "blackhole"}}
                with session.open("a") as handle:
                    handle.write(json.dumps(compact) + "\n")
                response = {"type": "response", "id": "compact", "success": True, "data": {"disposition": "handled"}}
                end = {"type": "compaction_end", "result": {"summary": compact["summary"], "firstKeptEntryId": compact["firstKeptEntryId"]}}
                events = [response, end]
                if mode == "aborted":
                    end.pop("result")
                    end["aborted"] = True
                elif mode == "mismatch":
                    end["result"]["summary"] = "different"
                elif mode == "agent":
                    events.append({"type": "agent_start"})
                return subprocess.CompletedProcess(command, 0, "\n".join(map(json.dumps, events)), "")

            with patch.object(module.subprocess, "run", side_effect=fake_run):
                for mode in ("ok", "aborted", "mismatch", "agent"):
                    with self.subTest(mode=mode):
                        if mode == "ok":
                            self.assertTrue(module.run("./pi", extension, 5)["passed"])
                        else:
                            with self.assertRaises(RuntimeError):
                                module.run("./pi", extension, 5)

    def test_missing_extension_is_error_not_pass(self):
        with tempfile.TemporaryDirectory() as directory:
            result = subprocess.run([sys.executable, str(SCRIPT), "--extension", str(Path(directory) / "missing")], capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn("evaluation error", result.stderr)


if __name__ == "__main__":
    unittest.main()
