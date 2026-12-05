"""The reviewer panel and the Gemini adapter, with a stand-in transport: no key, no network."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from task_factory.ledger import Budget, Ledger
from task_factory.llm.client import ScriptedClient, Reply, ToolCall, ToolSpec, Usage
from task_factory.llm.gemini_client import GeminiClient
from task_factory.review.panel import PERSONAS, material, persona, review_package, review_set

ROOT = Path(__file__).resolve().parent.parent
AGENTS = ROOT / ".claude" / "agents"

SOLUTION = """diff --git a/src/cli/core.py b/src/cli/core.py
--- a/src/cli/core.py
+++ b/src/cli/core.py
@@ -1,1 +1,2 @@
 x = 1
+SECRET_REFERENCE_LINE = 2
"""
TESTS = """diff --git a/tests/test_core.py b/tests/test_core.py
new file mode 100644
--- /dev/null
+++ b/tests/test_core.py
@@ -0,0 +1,2 @@
+def test_x():
+    assert True
"""
EVIDENCE = {"states": [{"name": "baseline", "expected": "pass", "actual": "pass", "counts": {"passed": 3}}],
            "grading": {"fail_to_pass": ["tests.test_core::test_x"], "pass_to_pass": 3},
            "wrong_versions": {"caught": 4, "survived": 1, "versions": [
                {"id": "m1", "kind": "operator", "outcome": "survived", "description": "off by one",
                 "change": "SECRET_REFERENCE_LINE = 3"}]}}


def make_package(root: Path, name: str) -> Path:
    pkg = root / name
    for rel, text in {"instruction.md": f"# {name}\n\n1. Do the thing.\n", "solution/solution.diff": SOLUTION,
                      "tests/tests.diff": TESTS, "validation/evidence.json": json.dumps(EVIDENCE),
                      "task.toml": '[task]\ntype = "new_feature"\n'}.items():
        (pkg / rel).parent.mkdir(parents=True, exist_ok=True)
        (pkg / rel).write_text(text)
    return pkg


def review_reply(messages) -> Reply:
    return Reply("", (ToolCall("c1", "submit_review", {
        "verdict": "minor concerns", "not_checked": "nothing run",
        "findings": [{"finding": "Requirement 1 is vague", "citation": "instruction.md line 3", "why": "two readings",
                      "fix": "say which", "basis": "observed"}]}),), Usage(10, 10, 0.001))


class MaterialTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.pkg = make_package(self.root, "cli-flag")
        self.repo = self.root / "repo"
        (self.repo / "src" / "cli").mkdir(parents=True)
        (self.repo / "src" / "cli" / "core.py").write_text("x = 1\n")

    def test_personas_load_without_front_matter(self):
        for name in PERSONAS:
            text = persona(name, AGENTS)
            self.assertFalse(text.startswith("---"), name)
            self.assertIn("submit_review", text)

    def test_test_engineer_never_sees_the_reference(self):
        text = material("task-test-engineer", self.pkg, self.repo)
        self.assertNotIn("SECRET_REFERENCE_LINE", text)  # neither the diff nor a survivor's change
        self.assertIn("def test_x", text)

    def test_maintainer_sees_the_solution_and_the_base_file(self):
        text = material("task-repo-maintainer", self.pkg, self.repo)
        self.assertIn("SECRET_REFERENCE_LINE", text)
        self.assertIn("src/cli/core.py (base commit)", text)
        self.assertNotIn("def test_x", text)

    def test_product_owner_sees_neither_solution_nor_tests(self):
        text = material("task-product-owner", self.pkg, self.repo)
        self.assertNotIn("SECRET_REFERENCE_LINE", text)
        self.assertNotIn("def test_x", text)


class PanelTests(unittest.TestCase):
    def test_package_review_writes_briefs_and_charges_the_ledger(self):
        root = Path(tempfile.mkdtemp())
        pkg = make_package(root, "cli-flag")
        ledger = Ledger(root / "ledger.jsonl")
        client = ScriptedClient([review_reply] * 4, model="gemini-3.8-flash")
        record = review_package(client, pkg, None, AGENTS, budget=Budget(5.0, ledger))
        self.assertEqual(set(record["reviews"]), set(PERSONAS))
        brief = (pkg / "review" / "panel.md").read_text()
        self.assertIn("Requirement 1 is vague", brief)
        self.assertIn("gemini-3.8-flash", brief)
        self.assertTrue((pkg / "review" / "panel.json").exists())
        self.assertAlmostEqual(ledger.spent(), 0.004, places=6)

    def test_a_reply_without_the_tool_is_recorded_as_cannot_judge(self):
        root = Path(tempfile.mkdtemp())
        pkg = make_package(root, "cli-flag")
        client = ScriptedClient([Reply("I think it is fine.")] * 4, model="gemini-3.8-flash")
        record = review_package(client, pkg, None, AGENTS, budget=Budget(5.0, Ledger(root / "l.jsonl")))
        self.assertTrue(all(r["verdict"] == "cannot judge" for r in record["reviews"].values()))

    def test_set_review(self):
        root = Path(tempfile.mkdtemp())
        pkgs = [make_package(root, f"cli-{i}") for i in range(3)]
        reply = Reply("", (ToolCall("c", "submit_review", {
            "verdict": "no concerns", "tasks": [{"task": "cli-0", "behaviour": "flag", "closest": "cli-1"}],
            "too_similar": [], "missing": ["bug fixes are out of scope"], "summary": "Distinct."}),))
        out = root / "review" / "variation.md"
        review_set(ScriptedClient([reply], model="gemini-3.8-flash"), pkgs, AGENTS, out,
                   budget=Budget(5.0, Ledger(root / "l.jsonl")))
        self.assertIn("Distinct.", out.read_text())


class ReviewCommandTests(unittest.TestCase):
    """`task-factory review` finishes a run that was cut short without paying for briefs already written."""

    def run_review(self, root: Path, pkgs: list[Path], replies: list, redo: bool = False):
        import argparse
        from unittest import mock
        from task_factory import cli
        client = ScriptedClient(replies, model="gemini-3.8-flash")
        args = argparse.Namespace(budget=5.0, ledger=str(root / "l.jsonl"), provider="gemini",
                                  model="gemini-3.8-flash", recipe=None, agents=str(AGENTS),
                                  packages=[str(p) for p in pkgs], set_out=str(root / "variation.md"), redo=redo)
        with mock.patch.object(cli, "get_client", return_value=client):
            return cli.cmd_review(args, None)

    def set_reply(self, messages) -> Reply:
        return Reply("", (ToolCall("c", "submit_review", {"verdict": "no concerns", "tasks": [], "too_similar": [],
                                                           "missing": [], "summary": "Distinct."}),))

    def test_reviewed_packages_are_skipped_and_the_set_still_reviewed(self):
        root = Path(tempfile.mkdtemp())
        pkgs = [make_package(root, f"cli-{i}") for i in range(3)]
        for done in pkgs[:2]:
            (done / "review").mkdir()
            (done / "review" / "panel.json").write_text('{"kept": true}')
        # Four persona calls for the one new package, then one for the set; a sixth call would fail.
        code = self.run_review(root, pkgs, [review_reply] * 4 + [self.set_reply])
        self.assertEqual(code, 0)
        self.assertEqual((pkgs[0] / "review" / "panel.json").read_text(), '{"kept": true}')
        self.assertTrue((pkgs[2] / "review" / "panel.md").exists())
        self.assertIn("Distinct.", (root / "variation.md").read_text())

    def test_redo_reviews_a_package_again(self):
        root = Path(tempfile.mkdtemp())
        pkgs = [make_package(root, "cli-0")]
        (pkgs[0] / "review").mkdir()
        (pkgs[0] / "review" / "panel.json").write_text('{"kept": true}')
        self.assertEqual(self.run_review(root, pkgs, [review_reply] * 4, redo=True), 0)
        self.assertNotEqual((pkgs[0] / "review" / "panel.json").read_text(), '{"kept": true}')


class GeminiClientTests(unittest.TestCase):
    def test_tool_call_reply_and_cost(self):
        sent = {}

        def transport(url, headers, body, timeout):
            sent.update(url=url, headers=headers, body=json.loads(body))
            return 200, json.dumps({
                "candidates": [{"finishReason": "STOP", "content": {"role": "model", "parts": [
                    {"text": "thinking", "thought": True},
                    {"functionCall": {"name": "submit_review", "args": {"verdict": "no concerns"}}}]}}],
                "usageMetadata": {"promptTokenCount": 1000, "candidatesTokenCount": 100, "thoughtsTokenCount": 100}})

        client = GeminiClient("gemini-3.8-flash", "k", transport=transport)
        tool = ToolSpec("submit_review", "d", {"type": "object", "properties": {}})
        reply = client.chat("system", [{"role": "user", "content": "hi"}], [tool], 500)
        self.assertIn("gemini-3.8-flash:generateContent", sent["url"])
        self.assertEqual(sent["headers"]["x-goog-api-key"], "k")
        self.assertEqual(sent["body"]["tools"][0]["functionDeclarations"][0]["name"], "submit_review")
        self.assertEqual(reply.tool_calls[0].arguments, {"verdict": "no concerns"})
        self.assertEqual(reply.text, "")  # thoughts are not part of the reply
        self.assertAlmostEqual(reply.usage.cost_usd, (1000 * 0.75 + 200 * 3.75) / 1_000_000, places=9)

    def test_an_unknown_model_is_refused(self):
        with self.assertRaises(KeyError):
            GeminiClient("gemini-unpriced", "k")


if __name__ == "__main__":
    unittest.main()
