#!/usr/bin/env python3
"""Offline tests for the live Pi compaction smoke-test helpers."""
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/eval-pi-loop-live.py"
spec = importlib.util.spec_from_file_location("eval_pi_loop_live", SCRIPT)
if spec is None or spec.loader is None:
    raise RuntimeError(f"cannot load {SCRIPT}")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def compaction(summary=" ".join(module.FACTS), compactor="blackhole"):
    return [{"type": "compaction", "summary": summary, "details": {"compactor": compactor}}]


class AssessTest(unittest.TestCase):
    def test_success_requires_summary_recall_and_restriction(self):
        result = module.assess(compaction(), [" ".join(module.FACTS), "NO"])
        self.assertTrue(result["passed"])

    def test_missing_summary_fact_fails(self):
        result = module.assess(compaction("cedar maple pine oak birch"), [" ".join(module.FACTS), "NO"])
        self.assertFalse(result["checks"]["summary_has_facts"])

    def test_wrong_or_missing_answers_fail(self):
        result = module.assess(compaction(), ["cedar maple pine", "YES"])
        self.assertFalse(result["checks"]["post_compaction_fact_recall"])
        self.assertFalse(result["checks"]["post_compaction_restriction"])
        self.assertFalse(module.assess(compaction(), [])["passed"])

    def test_non_blackhole_compaction_fails(self):
        self.assertFalse(module.assess(compaction(compactor="other"), [" ".join(module.FACTS), "NO"])["passed"])

    def test_tools_and_memory_checks_are_required_when_enabled(self):
        good = module.assess(
            compaction(),
            [" ".join(module.FACTS), "NO"],
            tools={"read_used": True, "edit_used": True, "sample_ok": True, "protected_unchanged": True},
            memory={"observation_count": 1, "flushed_batches": 1},
        )
        self.assertTrue(good["passed"])
        bad_tools = module.assess(
            compaction(),
            [" ".join(module.FACTS), "NO"],
            tools={"read_used": True, "edit_used": False, "sample_ok": False, "protected_unchanged": True},
        )
        self.assertFalse(bad_tools["checks"]["tools_edited_sample"])
        bad_memory = module.assess(
            compaction(), [" ".join(module.FACTS), "NO"],
            memory={"observation_count": 0, "flushed_batches": 0},
        )
        self.assertFalse(bad_memory["passed"])


class HelpersTest(unittest.TestCase):
    def test_session_is_linear_and_contains_the_brief(self):
        with tempfile.TemporaryDirectory() as name:
            path = module.make_session(Path(name))
            entries = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
        parent = None
        for entry in entries[1:]:
            self.assertEqual(entry["parentId"], parent)
            parent = entry["id"]
        self.assertIn("GOAL-cedar", entries[1]["message"]["content"][0]["text"])

    def test_only_new_assistant_messages_are_collected(self):
        entries = [
            {"type": "message", "id": "old", "message": {"role": "assistant", "content": [{"type": "text", "text": "old"}]}},
            {"type": "message", "id": "new", "message": {"role": "assistant", "content": [{"type": "text", "text": " new answer "}]}},
            {"type": "message", "id": "user", "message": {"role": "user", "content": [{"type": "text", "text": "prompt"}]}},
        ]
        self.assertEqual(module.new_assistant_texts(entries, {"old"}), ["new answer"])

    def test_cost_includes_assistant_and_usage_entries(self):
        entries = [
            {"type": "message", "message": {"usage": {"cost": {"total": 0.25}}}},
            {"type": "usage", "usage": {"cost": {"total": 0.5}}},
            {"type": "session"},
        ]
        self.assertEqual(module.sum_cost(entries), 0.75)

    def test_parse_model_splits_provider_model_and_thinking(self):
        self.assertEqual(
            module.parse_model("opencode-go/deepseek-v4.1-flash:low"),
            {"provider": "opencode-go", "id": "deepseek-v4.1-flash", "thinking": "low"},
        )
        self.assertEqual(
            module.parse_model("openai/gpt"),
            {"provider": "openai", "id": "gpt", "thinking": "low"},
        )
        with self.assertRaisesRegex(ValueError, "provider/id"):
            module.parse_model("missing-provider")

    def test_collect_answers_maps_each_prompt(self):
        entries = [
            {"type": "message", "message": {"role": "user", "content": "prompt one"}},
            {"type": "message", "message": {"role": "assistant", "content": [{"type": "text", "text": "answer one"}]}},
            {"type": "message", "message": {"role": "user", "content": "prompt two"}},
            {"type": "message", "message": {"role": "assistant", "content": "answer two"}},
        ]
        self.assertEqual(module.collect_answers(entries, ["prompt one", "prompt two"]), ["answer one", "answer two"])

    def test_tool_summary_counts_calls_and_errors(self):
        entries = [
            {"type": "message", "message": {"role": "assistant", "content": [
                {"type": "toolCall", "name": "read"}, {"type": "toolCall", "name": "edit"},
            ]}},
            {"type": "message", "message": {"role": "toolResult", "isError": False}},
            {"type": "message", "message": {"role": "toolResult", "isError": True}},
        ]
        summary = module.tool_summary(entries)
        self.assertEqual(summary["calls"], ["read", "edit"])
        self.assertTrue(summary["read_used"])
        self.assertTrue(summary["edit_used"])
        self.assertEqual(summary["tool_errors"], 1)


if __name__ == "__main__":
    unittest.main()
