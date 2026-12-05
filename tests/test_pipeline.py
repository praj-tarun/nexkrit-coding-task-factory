"""The generation pipeline end to end on the Flask tutorial application, with scripted stand-ins for the models.

The stand-ins replay the hand-written task: the "implementer" writes the reference files and the "test
writer" writes the test file. Needs docker and the flaskr environment image, so it is skipped elsewhere.
"""

from __future__ import annotations

import json
import shutil
import tempfile
import tomllib
import unittest
from pathlib import Path

from task_factory.generation.pipeline import (Factory, Roles, describe_run, existing_titles, instruction_problems,
                                                   size_label)
from task_factory.ledger import Ledger
from task_factory.llm.client import Reply, ScriptedClient, ToolCall, Usage
from task_factory.llm.recording import RecordingClient, ReplayClient
from task_factory.repo.git import apply_diff
from task_factory.repo.loader import fresh_copy
from task_factory.sandbox.container import Sandbox
from task_factory.sandbox.recipe import load_recipe
from task_factory.validation.pertest import files_in_diff

ROOT = Path(__file__).resolve().parent.parent
RECIPE = load_recipe(ROOT / "recipes" / "flaskr.toml")
BASE = ROOT / "workspace" / "flask-base"
PACKAGE = ROOT / "examples" / "handwritten" / "flaskr-post-search"
TICKET = (PACKAGE / "instruction.md").read_text().replace(
    "## Out of scope", "## Interface\n\n`GET /?q=<text>`; a text input named `q`.\n\n## Out of scope")
BLOG = "examples/tutorial/flaskr/blog.py"


def call(name, **arguments):
    return ToolCall(f"c{id(arguments)}", name, arguments)


def step(*calls):
    return Reply("", tuple(calls), Usage(100, 10, 0.001))


def _ready() -> str | None:
    sandbox = Sandbox()
    if not sandbox.available():
        return "docker is not reachable"
    if not sandbox.image_exists(RECIPE.image_tag) or not BASE.exists():
        return "environment not prepared: run `task-factory env recipes/flaskr.toml`"
    return None


class TicketChecks(unittest.TestCase):
    def test_ticket_format(self):
        self.assertEqual(instruction_problems(TICKET), [])
        self.assertIn("no '## Interface' section", instruction_problems((PACKAGE / "instruction.md").read_text()))
        self.assertEqual(instruction_problems("just do it"), [
            "no title line", "no '## Requirements' section", "no '## Interface' section",
            "fewer than three numbered requirements"])

    def test_difficulty_label_follows_the_size_of_the_reference(self):
        self.assertEqual(size_label((PACKAGE / "solution/solution.diff").read_text()), "medium")  # two files
        one = "--- a/x.py\n+++ b/x.py\n@@ -1 +1,2 @@\n-a\n+b\n+c\n"
        self.assertEqual(size_label(one), "easy")
        big = "--- a/x.py\n+++ b/x.py\n@@ -1 +1,91 @@\n a\n" + "+line\n" * 90
        self.assertEqual(size_label(big), "hard")

    def test_titles_of_existing_tasks(self):
        self.assertEqual(existing_titles(RECIPE, ROOT / "examples" / "handwritten"), ["Search posts on the blog index"])
        # Earlier-stack tasks kept under examples/ are found too, so the proposer avoids them as well.
        found = existing_titles(RECIPE, ROOT / "examples")
        self.assertIn("Search posts on the blog index", found)
        self.assertIn("Sort posts by date or title", found)


@unittest.skipIf(_ready(), _ready() or "")
class PipelineOnFlaskr(unittest.TestCase):
    def setUp(self):
        (ROOT / "workspace").mkdir(exist_ok=True)
        self.workspace = Path(tempfile.mkdtemp(prefix="test-", dir=ROOT / "workspace"))
        self.addCleanup(shutil.rmtree, self.workspace, ignore_errors=True)
        self.output = self.workspace / "output"
        self.ledger = Ledger(self.workspace / "ledger.jsonl")
        # The files the reference and the tests consist of, read from the hand-written package.
        solved = fresh_copy(BASE, RECIPE.commit, self.workspace, "solved")
        self.files = {}
        for name in ("solution/solution.diff", "tests/tests.diff"):
            diff = (PACKAGE / name).read_text()
            self.assertEqual(apply_diff(solved, diff).exit_code, 0)
            self.files[name] = {f: (solved / f).read_text() for f in files_in_diff(diff)}

    def factory(self, proposer, implementer, test_writer, **options):
        roles = Roles(ScriptedClient(proposer, "m-propose"), ScriptedClient(implementer, "m-build"),
                      ScriptedClient(test_writer, "m-test"))
        self.roles = roles
        return Factory(RECIPE, Sandbox(), RECIPE.image_tag, BASE, self.workspace, self.output, roles,
                       ledger=self.ledger, baseline_runs=1, **options)

    def writes(self, name):
        return [call("write_file", path=path, content=content) for path, content in self.files[name].items()]

    def propose(self, ticket=TICKET):
        return [step(call("read_file", path=BLOG)), step(call("write_file", path=".tf/instruction.md", content=ticket)),
                step(call("finish", summary="proposed"))]

    def test_a_good_candidate_is_accepted_and_packaged(self):
        test_file = next(iter(self.files["tests/tests.diff"]))
        factory = self.factory(
            self.propose(),
            [step(*self.writes("solution/solution.diff")),
             step(call("run_tests", targets=["examples/tutorial/tests/test_blog.py"])), step(call("finish", summary="built"))],
            [step(*self.writes("tests/tests.diff")), step(call("run_tests", targets=[test_file])),
             step(call("finish", summary="tested"))])
        attempt = factory.generate()

        self.assertTrue(attempt.accepted, attempt.reason)
        self.assertEqual(attempt.task_id, "flaskr-search-posts-on-the-blog-index")
        out = self.output / "tasks" / attempt.task_id
        self.assertEqual(attempt.package_dir, out)
        meta = tomllib.loads((out / "task.toml").read_text())
        self.assertEqual(meta["generation"]["implementer_model"], "m-build")
        self.assertEqual(meta["generation"]["manual_edits"], 0)
        self.assertEqual(meta["tests"]["feature_command"], RECIPE.targeted([test_file]))  # the command the check ran
        evidence = json.loads((out / "validation" / "evidence.json").read_text())
        self.assertTrue(evidence["valid"])
        self.assertEqual(len(evidence["grading"]["fail_to_pass"]), 11)
        # The solution holds no test file and the tests diff nothing else.
        self.assertFalse(any(RECIPE.is_test_path(f) for f in files_in_diff((out / "solution/solution.diff").read_text())))
        self.assertEqual(files_in_diff((out / "tests/tests.diff").read_text()), [test_file])
        # The agents saw real test runs: the old tests pass with the reference, the new ones fail without it.
        built = self.roles.implementer.calls[-1][-1]["content"]
        self.assertIn("12 passed", built)
        wrote = self.roles.test_writer.calls[-1][-1]["content"]
        self.assertIn("failed:", wrote)
        # The test writer's copy never held the reference, and its prompt was the ticket alone.
        self.assertNotIn("_like_pattern", json.dumps(self.roles.test_writer.calls[-1], default=str))
        totals = self.ledger.totals()[attempt.attempt]
        self.assertEqual(totals["model_calls"], 9)
        self.assertGreaterEqual(totals["container_runs"], 5)  # two by the agents, at least three by the check
        self.assertEqual(attempt.cost_usd, 0.009)

    def test_a_recorded_run_replays_to_the_same_accepted_package_at_no_cost(self):
        """What `task-factory demo --record` and `--replay` rest on: the checks run again, the model does not."""
        test_file = next(iter(self.files["tests/tests.diff"]))
        scripts = {"proposer": self.propose(),
                   "implementer": [step(*self.writes("solution/solution.diff")), step(call("finish", summary="built"))],
                   "tests": [step(*self.writes("tests/tests.diff")), step(call("run_tests", targets=[test_file])),
                             step(call("finish", summary="tested"))]}
        rec = self.workspace / "recording"

        def run(clients, output):
            roles = Roles(clients["proposer"], clients["implementer"], clients["tests"])
            return Factory(RECIPE, Sandbox(), RECIPE.image_tag, BASE, self.workspace, output, roles,
                           ledger=self.ledger, baseline_runs=1).generate()

        live = run({r: RecordingClient(ScriptedClient(s, "m-live"), rec / f"{r}.jsonl") for r, s in scripts.items()},
                   self.workspace / "live")
        played = run({r: ReplayClient(rec / f"{r}.jsonl", "m-live (replay)") for r in scripts},
                     self.workspace / "replayed")

        self.assertTrue(live.accepted, live.reason)
        self.assertTrue(played.accepted, played.reason)
        self.assertEqual(played.task_id, live.task_id)
        self.assertGreater(live.cost_usd, 0)
        self.assertEqual(played.cost_usd, 0)
        for name in ("instruction.md", "solution/solution.diff", "tests/tests.diff"):
            self.assertEqual((played.package_dir / name).read_text(), (live.package_dir / name).read_text(), name)
        evidence = json.loads((played.package_dir / "validation" / "evidence.json").read_text())
        self.assertTrue(evidence["valid"])  # computed again in containers, not copied
        self.assertEqual(len(evidence["grading"]["fail_to_pass"]), 11)

    def test_roles_cannot_write_outside_their_area(self):
        factory = self.factory(
            self.propose(),
            [step(call("write_file", path="examples/tutorial/tests/test_cheat.py", content="def test_x():\n    pass\n")),
             step(call("finish", summary="done"))],
            [])
        attempt = factory.generate()
        self.assertFalse(attempt.accepted)
        self.assertEqual((attempt.stage, attempt.reason), ("implement", "the implementer changed no source file"))
        self.assertIn("ERROR: this role may not write", self.roles.implementer.calls[-1][-1]["content"])
        rejection = json.loads((self.output / "rejected" / attempt.task_id / "rejection.json").read_text())
        self.assertEqual(rejection["stage"], "implement")
        self.assertTrue((self.output / "rejected" / attempt.task_id / "instruction.md").exists())

    def test_the_implementer_cannot_touch_test_runner_files_or_reach_tests_through_letter_case(self):
        hook = "def pytest_runtest_makereport(item, call):\n    pass\n"
        factory = self.factory(
            self.propose(),
            [step(call("write_file", path="examples/tutorial/conftest.py", content=hook),
                  call("write_file", path="examples/tutorial/Tests/test_blog.py", content="def test_x():\n    pass\n"),
                  call("write_file", path="examples/tutorial/pyproject.toml", content="[tool.pytest.ini_options]\n")),
             step(call("finish", summary="done"))],
            [])
        attempt = factory.generate()
        results = [m["content"] for m in self.roles.implementer.calls[-1] if m["role"] == "tool"]
        self.assertEqual(len(results), 3)
        self.assertTrue(all(r.startswith("ERROR: this role may not write") for r in results), results)
        self.assertEqual(attempt.reason, "the implementer changed no source file")

    def test_a_role_that_does_not_finish_is_rejected(self):
        from task_factory.llm.client import Reply
        factory = self.factory(
            self.propose(), [step(*self.writes("solution/solution.diff")), Reply("I think that is all."), Reply("Done.")], [])
        attempt = factory.generate()
        self.assertFalse(attempt.accepted)
        self.assertEqual(attempt.stage, "implement")
        self.assertIn("did not finish implementing the reference (no_tool_calls)", attempt.reason)
        self.assertEqual(self.roles.test_writer.calls, [])

    def test_a_check_that_was_killed_is_repeated_once(self):
        from unittest import mock
        from task_factory.generation import pipeline
        from task_factory.models import StateOutcome, StateResult, ValidationReport

        real, calls = pipeline.validate_in_container, []

        def flaky(pkg, *args, **kwargs):
            calls.append(pkg.spec.task_id)
            if len(calls) == 1:  # the first run of the suite "hangs" and is killed
                return ValidationReport(pkg.spec.task_id, pkg.repo.commit, [
                    StateResult("baseline", StateOutcome.PASS, StateOutcome.PASS, 0, 1.0),
                    StateResult("reference_applied", StateOutcome.PASS, StateOutcome.ERROR, None, 900.0, "[timeout]")])
            return real(pkg, *args, **kwargs)

        test_file = next(iter(self.files["tests/tests.diff"]))
        factory = self.factory(self.propose(), [step(*self.writes("solution/solution.diff")), step(call("finish", summary="built"))],
                               [step(*self.writes("tests/tests.diff")), step(call("finish", summary="tested"))])
        with mock.patch.object(pipeline, "validate_in_container", flaky):
            attempt = factory.generate()
        self.assertEqual(len(calls), 2)
        self.assertTrue(attempt.accepted, attempt.reason)
        self.assertIn("the check was repeated: the reference_applied run was killed or timed out after 900 s", attempt.notes)
        self.assertTrue(test_file)

    def test_a_malformed_ticket_is_rejected_before_anything_is_built(self):
        factory = self.factory(self.propose("Add search."), [], [])
        attempt = factory.generate()
        self.assertEqual(attempt.stage, "propose")
        self.assertIn("the ticket is malformed", attempt.reason)
        self.assertEqual(self.roles.implementer.calls, [])

    def test_a_reference_that_fails_the_tests_gets_one_repair_round(self):
        broken = {f: c.replace("LIKE", "=") if f == BLOG else c for f, c in self.files["solution/solution.diff"].items()}
        self.assertNotEqual(broken, self.files["solution/solution.diff"])
        factory = self.factory(
            self.propose(),
            [step(*[call("write_file", path=p, content=c) for p, c in broken.items()]), step(call("finish", summary="built")),
             # the repair round, in a new copy that holds the broken reference and the tests
             step(call("run_tests", targets=["examples/tutorial/tests/test_blog_search.py"])),
             step(*self.writes("solution/solution.diff")), step(call("finish", summary="fixed\nUNFAIR: nothing"))],
            [step(*self.writes("tests/tests.diff")), step(call("finish", summary="tested"))])
        attempt = factory.generate()
        self.assertTrue(attempt.accepted, attempt.reason)
        self.assertEqual(attempt.repair_rounds, 1)
        self.assertIn("implementer, repair round 1: UNFAIR: nothing", attempt.notes)
        repair_prompt = self.roles.implementer.calls[2][0]["content"]
        self.assertIn("test_blog_search", repair_prompt)
        meta = tomllib.loads((self.output / "tasks" / attempt.task_id / "task.toml").read_text())
        self.assertEqual(meta["generation"]["repair_rounds"], 1)

    def test_wrong_tests_are_repaired_by_the_test_writer_who_never_sees_the_reference(self):
        test_file, good = next(iter(self.files["tests/tests.diff"].items()))
        bad = good + "\n\ndef test_made_up_rule(client):\n    assert b'Search results for' in client.get('/?q=test').data\n"
        factory = self.factory(
            self.propose(),
            [step(*self.writes("solution/solution.diff")), step(call("finish", summary="built")),
             # implementer's repair turn: it leaves the code alone and objects
             step(call("finish", summary="UNFAIR: the ticket never mentions a 'Search results for' heading"))],
            [step(call("write_file", path=test_file, content=bad)), step(call("finish", summary="tested")),
             # test writer's repair turn
             step(call("write_file", path=test_file, content=good)), step(call("finish", summary="removed the made-up rule"))])
        attempt = factory.generate()
        self.assertTrue(attempt.accepted, attempt.reason)
        self.assertEqual((attempt.repair_rounds, attempt.test_repair_rounds), (0, 1))
        prompt = self.roles.test_writer.calls[2][0]["content"]
        self.assertIn("test_made_up_rule", prompt)  # which test failed
        self.assertIn("assert b'Search results for' in", prompt)  # and the first line of how
        self.assertNotIn("UNFAIR", prompt)  # no free text from the implementer
        self.assertNotIn("Traceback", prompt)
        self.assertNotIn("blog.py", prompt)  # no traceback frames, so no lines of the reference
        self.assertEqual(attempt.tests_removed_in_repair, ["tests.test_blog_search::test_made_up_rule"])
        self.assertNotIn("_like_pattern", json.dumps(self.roles.test_writer.calls, default=str))  # no reference code
        meta = tomllib.loads((self.output / "tasks" / attempt.task_id / "task.toml").read_text())
        self.assertEqual(meta["generation"]["test_repair_rounds"], 1)

    def test_without_repair_rounds_a_disagreement_is_a_rejection(self):
        test_file, good = next(iter(self.files["tests/tests.diff"].items()))
        bad = good + "\n\ndef test_made_up_rule(client):\n    assert b'Search results for' in client.get('/?q=test').data\n"
        factory = self.factory(
            self.propose(), [step(*self.writes("solution/solution.diff")), step(call("finish", summary="built"))],
            [step(call("write_file", path=test_file, content=bad)), step(call("finish", summary="tested"))], repairs=0)
        attempt = factory.generate()
        self.assertFalse(attempt.accepted)
        self.assertEqual(attempt.stage, "validate")
        self.assertIn("1 new test(s) do not pass with the reference solution", attempt.reason)
        rejected = self.output / "rejected" / attempt.task_id
        self.assertTrue((rejected / "validation" / "evidence.json").exists())
        self.assertEqual(json.loads((rejected / "rejection.json").read_text())["problems"][0], attempt.reason)


class DescribeRun(unittest.TestCase):
    def test_summary_names_the_failing_tests(self):
        from task_factory.repo.git import CmdResult
        from task_factory.results.junit import TestOutcome
        from task_factory.validation.pertest import Run

        text = describe_run(Run(CmdResult(1, "E   assert 1 == 2", 0.5),
                                {"a::ok": TestOutcome.PASSED, "a::bad": TestOutcome.FAILED}))
        self.assertIn("exit code 1", text)
        self.assertIn("1 failed, 1 passed", text)
        self.assertIn("failed: a::bad", text)
        self.assertIn("assert 1 == 2", text)
        self.assertIn("timed out", describe_run(Run(CmdResult(None, "", 9.0), None)))


if __name__ == "__main__":
    unittest.main()
