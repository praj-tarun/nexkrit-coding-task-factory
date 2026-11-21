"""The agent loop, its tools and the ledger, driven by a scripted stand-in for a model."""

from __future__ import annotations

import subprocess
import tempfile
import unittest
from pathlib import Path

from task_factory.agents.loop import run_agent
from task_factory.agents.tools import Toolbox
from task_factory.ledger import Ledger
from task_factory.llm.client import Reply, ScriptedClient, ToolCall, Usage


def call(name, **arguments):
    return ToolCall(f"c{id(arguments)}", name, arguments)


class AgentLoopTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp()) / "repo"
        self.root.mkdir()
        (self.root / "cart.py").write_text("def total(prices):\n    return sum(prices)\n")
        (self.root / "tests").mkdir()
        (self.root / "tests" / "test_cart.py").write_text("def test_total():\n    pass\n")
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        subprocess.run(["git", "add", "."], cwd=self.root, check=True)

    def tool_results(self, result):
        return [m["content"] for m in result.messages if m["role"] == "tool"]

    def test_agent_edits_runs_tests_and_finishes(self):
        ran = []
        box = Toolbox(self.root, run_tests=lambda targets: ran.append(targets) or "2 passed")
        client = ScriptedClient([
            Reply("Looking.", (call("search", pattern="def total"), call("read_file", path="cart.py")), Usage(100, 10, 0.01)),
            Reply("", (call("replace_in_file", path="cart.py", old="sum(prices)", new="round(sum(prices), 2)"),), Usage(200, 20, 0.02)),
            Reply("", (call("run_tests", targets=["tests/test_cart.py"]),), Usage(50, 5, 0.005)),
            Reply("", (call("finish", summary="rounded the total"),), Usage(10, 1, 0.001)),
        ])
        ledger = Ledger(self.root.parent / "ledger.jsonl")
        result = run_agent(client, "system", "Round the total.", box, ledger=ledger, role="implementer", task_id="t1")

        self.assertTrue(result.finished)
        self.assertEqual(result.summary, "rounded the total")
        self.assertIn("round(sum(prices), 2)", (self.root / "cart.py").read_text())
        self.assertEqual(ran, [["tests/test_cart.py"]])
        self.assertEqual(box.written, {"cart.py"})
        out = self.tool_results(result)
        self.assertIn("cart.py:1:def total", out[0])
        self.assertIn("1\tdef total(prices):", out[1])
        self.assertEqual(result.usage, Usage(360, 36, 0.036))
        totals = Ledger(self.root.parent / "ledger.jsonl").totals()  # read back from disk
        self.assertEqual(totals["t1"]["model_calls"], 4)
        self.assertEqual(totals["*"]["cost_usd"], 0.036)

    def test_paths_are_confined_and_roles_limited(self):
        box = Toolbox(self.root, writable=("tests/*",))
        self.assertTrue(box.call("read_file", {"path": "../ledger.jsonl"}).startswith("ERROR: path is outside"))
        self.assertTrue(box.call("read_file", {"path": ".git/config"}).startswith("ERROR"))
        self.assertTrue(box.call("write_file", {"path": "cart.py", "content": "x"}).startswith("ERROR: this role"))
        self.assertTrue(box.call("write_file", {"path": "tests/test_new.py", "content": "x"}).startswith("wrote"))
        self.assertTrue(box.call("run_tests", {}).startswith("ERROR"))
        self.assertTrue(box.call("replace_in_file", {"path": "tests/test_cart.py", "old": "zzz", "new": "y"}).startswith("ERROR: `old`"))
        self.assertTrue(box.call("read_file", {"nope": 1}).startswith("ERROR: bad arguments"))
        self.assertNotIn("run_tests", [s.name for s in box.specs])

    def test_stops_at_the_step_limit(self):
        client = ScriptedClient([Reply("", (call("list_files"),))] * 3)
        result = run_agent(client, "s", "p", Toolbox(self.root), max_steps=3)
        self.assertFalse(result.finished)
        self.assertEqual(result.stop_reason, "max_steps")

    def test_a_model_that_stops_using_tools_is_reminded_once(self):
        client = ScriptedClient([Reply("All done, I think."), Reply("Really done.")])
        result = run_agent(client, "s", "p", Toolbox(self.root))
        self.assertEqual(result.stop_reason, "no_tool_calls")
        self.assertEqual(len(client.calls), 2)
        self.assertEqual(client.calls[1][-1]["role"], "user")


if __name__ == "__main__":
    unittest.main()
