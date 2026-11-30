"""The wrong-version grid: building wrong versions without containers, then running them on the Flask
tutorial application (skipped when docker or the flaskr image is missing)."""

from __future__ import annotations

import json
import shutil
import tempfile
import tomllib
import unittest
from pathlib import Path

from task_factory.generation.pipeline import Factory, GridOptions, Roles
from task_factory.ledger import Ledger
from task_factory.llm.client import Reply, ScriptedClient, ToolCall, Usage
from task_factory.repo.git import apply_diff
from task_factory.repo.loader import fresh_copy
from task_factory.sandbox.container import Sandbox
from task_factory.sandbox.recipe import load_recipe
from task_factory.validation.pertest import files_in_diff
from task_factory.validation.wrong_versions import (WrongVersion, apply_hunks, line_changes, mechanical_versions,
                                                    parse_diff, reference_contents, run_grid, summarise,
                                                    versions_from_edits)

ROOT = Path(__file__).resolve().parent.parent
RECIPE = load_recipe(ROOT / "recipes" / "flaskr.toml")
BASE = ROOT / "workspace" / "flask-base"
PACKAGE = ROOT / "examples" / "handwritten" / "flaskr-post-search"
BLOG, PAGE = "examples/tutorial/flaskr/blog.py", "examples/tutorial/flaskr/templates/blog/index.html"

BEFORE = """\
def price(items, code=None):
    total = sum(items)
    return total
"""
DIFF = """\
diff --git a/shop.py b/shop.py
--- a/shop.py
+++ b/shop.py
@@ -1,3 +1,8 @@
 def price(items, code=None):
     total = sum(items)
+    # ten percent off large orders
+    if code == "SAVE10" and total >= 50:
+        total = total * 0.9
+    if total < 0:
+        raise ValueError("negative total")
     return total
diff --git a/limits.py b/limits.py
new file mode 100644
--- /dev/null
+++ b/limits.py
@@ -0,0 +1,2 @@
+MAX_ITEMS = 20
+ENABLED = True
"""
AFTER = BEFORE.replace("    return total\n", "    # ten percent off large orders\n"
                       "    if code == \"SAVE10\" and total >= 50:\n        total = total * 0.9\n"
                       "    if total < 0:\n        raise ValueError(\"negative total\")\n    return total\n")


class BuildingWrongVersions(unittest.TestCase):
    def test_hunks_rebuild_the_reference_and_leave_one_out(self):
        hunks = parse_diff(DIFF)
        self.assertEqual(sorted(hunks), ["limits.py", "shop.py"])
        self.assertEqual(apply_hunks(BEFORE, hunks["shop.py"]), AFTER)
        self.assertEqual(apply_hunks(BEFORE, hunks["shop.py"], skip=0), BEFORE)
        self.assertEqual(apply_hunks(None, hunks["limits.py"]), "MAX_ITEMS = 20\nENABLED = True\n")
        self.assertIsNone(apply_hunks(None, hunks["limits.py"], skip=0))

    def test_small_changes_per_language(self):
        py = dict(line_changes('    if code == "SAVE10" and total >= 50:', "python"))
        self.assertEqual(py["boundary"], '    if code == "SAVE10" and total > 50:')
        self.assertEqual(py["comparison"], '    if code != "SAVE10" and total >= 50:')
        self.assertEqual(py["logic"], '    if code == "SAVE10" or total >= 50:')
        limits = [new for name, new in line_changes('    if code == "SAVE10" and total >= 50:', "python") if name == "limit"]
        self.assertEqual(limits, ['    if code == "SAVE10" and total >= 51:',  # never the 10 inside the text
                                  '    if code == "SAVE10" and total >= 49:'])
        self.assertEqual(dict(line_changes('        raise ValueError("negative total")', "python")), {"result": "        pass"})
        self.assertEqual(dict(line_changes("    if total > limit:", "python"))["condition"], "    if not (total > limit):")
        js = dict(line_changes("  if (count === max || !ready) {", "script"))
        self.assertEqual(js["comparison"], "  if (count !== max || !ready) {")
        self.assertEqual(js["logic"], "  if (count === max && !ready) {")
        self.assertEqual(js["negation"], "  if (count === max || ready) {")
        self.assertEqual(dict(line_changes("  return items.length;", "script"))["result"], "  return;")
        self.assertNotIn("result", dict(line_changes("    return items.size();", "typed")))  # would not build
        self.assertEqual(line_changes("    List<String> names = load();", "typed"), [])  # generics are not comparisons
        self.assertEqual(line_changes('    message = "a > b and c == 1"', "python"), [])  # nothing inside strings

    def test_mechanical_versions_cover_each_place_and_kind(self):
        versions = mechanical_versions({"shop.py": BEFORE, "limits.py": None}, DIFF, limit=30, seed="t")
        kinds = {v.kind for v in versions}
        self.assertEqual(kinds, {"partial", "operator"})
        partial = [v for v in versions if v.kind == "partial"]
        self.assertEqual([sorted(v.files) for v in partial], [["shop.py"], ["limits.py"]])
        self.assertEqual(partial[0].files["shop.py"], BEFORE)  # the feature left out of this file
        self.assertIsNone(partial[1].files["limits.py"])  # the new file never created
        changes = " | ".join(v.change for v in versions)
        self.assertIn("`MAX_ITEMS = 20` -> `MAX_ITEMS = 21`", changes)
        self.assertIn("`ENABLED = True` -> `ENABLED = False`", changes)
        self.assertNotIn("ten percent", changes)  # comments are left alone
        self.assertTrue(all(v.id for v in versions))
        self.assertEqual(len({v.change for v in versions}), len(versions))
        # the same seed picks the same versions; a limit is spread over the kinds of change
        few = mechanical_versions({"shop.py": BEFORE, "limits.py": None}, DIFF, limit=6, seed="t")
        again = mechanical_versions({"shop.py": BEFORE, "limits.py": None}, DIFF, limit=6, seed="t")
        self.assertEqual([v.change for v in few], [v.change for v in again])
        self.assertGreaterEqual(len({v.operator for v in few}), 4)

    def test_versions_written_as_edits(self):
        reference = {"shop.py": AFTER}
        versions = versions_from_edits(reference, [
            {"requirement": "2", "description": "An order of exactly 50 gets no discount.",
             "edits": [{"path": "shop.py", "old": "total >= 50", "new": "total > 50"}]},
            {"description": "x", "edits": [{"path": "shop.py", "old": "total", "new": "t"}]},  # not unique
            {"description": "x", "edits": [{"path": "other.py", "old": "a", "new": "b"}]},
            {"description": "x", "edits": [{"path": "shop.py", "old": "return total", "new": "return total +"}]},
            {"description": "x", "edits": []},
        ])
        good = versions[0]
        self.assertEqual((good.id, good.kind, good.requirement, good.outcome), ("model-01", "model", "2", ""))
        self.assertIn("total > 50", good.files["shop.py"])
        self.assertEqual([v.outcome for v in versions[1:]], ["discarded"] * 4)
        self.assertIn("occurs 7 times", versions[1].note)
        self.assertIn("not a file of the reference", versions[2].note)
        self.assertIn("no longer parses", versions[3].note)

    def test_summary_counts_and_rates(self):
        def v(kind, outcome, excused=False):
            return WrongVersion("x", kind, "c", outcome=outcome, judged_unobservable=excused)

        s = summarise([v("operator", "caught"), v("operator", "caught"), v("operator", "survived", True),
                       v("model", "caught"), v("model", "survived"), v("model", "discarded")])
        self.assertEqual((s["caught"], s["survived"], s["discarded"], s["survivors_judged_unobservable"]), (3, 2, 1, 1))
        self.assertEqual((s["caught_rate_raw"], s["caught_rate"], s["judged"]), (0.6, 0.75, 4))
        self.assertEqual(s["by_kind"]["operator"]["caught_rate"], 1.0)
        self.assertEqual(s["by_kind"]["model"]["caught_rate"], 0.5)
        self.assertIsNone(summarise([v("model", "discarded")])["caught_rate"])


def _ready() -> str | None:
    sandbox = Sandbox()
    if not sandbox.available():
        return "docker is not reachable"
    if not sandbox.image_exists(RECIPE.image_tag) or not BASE.exists():
        return "environment not prepared: run `task-factory env recipes/flaskr.toml`"
    return None


ALWAYS_SAYS_NO_MATCH = {"requirement": "7", "description": "A search that finds posts still shows the sentence saying no posts match.",
                        "edits": [{"path": PAGE, "old": "{% if query and not posts %}", "new": "{% if query %}"}]}
KEEPS_SPACES = {"requirement": "4", "description": "Spaces around the searched text are not ignored.",
                "edits": [{"path": BLOG, "old": 'request.args.get("q", "").strip()', "new": 'request.args.get("q", "")'}]}
EXTRA_TEST = '''

def test_no_match_message_is_absent_when_posts_match(client, posts):
    assert "No posts match" not in client.get("/?q=bread").get_data(as_text=True)
'''


class WrongWriter:
    """Stands in for the model that writes wrong versions and judges survivors."""

    model = "m-wrong"

    def __init__(self, proposals, targeted=()):
        self.proposals, self.targeted, self.asked = proposals, list(targeted), []

    def worst_case_cost(self, *args, **kwargs):
        return 0.0

    def chat(self, system, messages, tools=(), max_tokens=4096):
        hunting = "The task's tests" in messages[0]["content"]
        self.asked.append("hunt" if hunting else tools[0].name)
        if tools[0].name == "submit_wrong_versions":
            versions = self.targeted if hunting else self.proposals
            return Reply("", (ToolCall("w1", tools[0].name, {"versions": versions}),), Usage(100, 50, 0.002))
        import re
        ids = re.findall(r"^- id (\S+):", messages[0]["content"], re.MULTILINE)
        verdicts = [{"id": i, "observable": False, "description": "This path cannot be reached through the page."} for i in ids]
        return Reply("", (ToolCall("j1", tools[0].name, {"judgements": verdicts}),), Usage(100, 50, 0.002))


@unittest.skipIf(_ready(), _ready() or "")
class GridOnFlaskr(unittest.TestCase):
    def setUp(self):
        (ROOT / "workspace").mkdir(exist_ok=True)
        self.workspace = Path(tempfile.mkdtemp(prefix="test-", dir=ROOT / "workspace"))
        self.addCleanup(shutil.rmtree, self.workspace, ignore_errors=True)
        self.solution = (PACKAGE / "solution/solution.diff").read_text()
        self.tests = (PACKAGE / "tests/tests.diff").read_text()
        self.before, self.reference = reference_contents(BASE, RECIPE.commit, self.solution, self.workspace)

    def grid(self, versions, tests=None, **options):
        return run_grid(Sandbox(), RECIPE, RECIPE.image_tag, BASE, self.workspace, self.solution, tests or self.tests,
                        versions, **options)

    def test_each_kind_of_wrong_version_gets_a_verdict(self):
        mechanical = mechanical_versions(self.before, self.solution, 8, "t", self.reference)
        written = versions_from_edits(self.reference, [ALWAYS_SAYS_NO_MATCH, KEEPS_SPACES,
                                                       {"description": "x", "edits": [{"path": BLOG, "old": "nowhere", "new": "y"}]}])
        broken = WrongVersion("rev-01", "reviewer", "blog.py does not load",
                              {BLOG: self.reference[BLOG].replace("def index():", "def index(:")})
        summary = self.grid(mechanical + written + [broken])
        by_id = {v.id: v for v in mechanical + written + [broken]}
        self.assertEqual(by_id["model-01"].outcome, "survived")  # nothing checks the sentence is absent on a hit
        self.assertEqual(by_id["model-02"].outcome, "caught")
        self.assertEqual(by_id["model-02"].caught_by, ["tests.test_blog_search::test_blank_term_shows_every_post[   ]",
                                                       "tests.test_blog_search::test_surrounding_spaces_are_ignored"])
        self.assertEqual((by_id["model-03"].outcome, by_id["rev-01"].outcome), ("discarded", "discarded"))
        self.assertEqual(by_id["rev-01"].note, "the code does not load with this change")
        partial = [v for v in mechanical if v.kind == "partial"]
        self.assertTrue(partial and all(v.outcome == "caught" for v in partial), [(v.change, v.outcome) for v in partial])
        self.assertEqual(summary["versions"], len(by_id))
        self.assertEqual(summary["by_kind"]["model"], {**summary["by_kind"]["model"], "caught": 1, "survived": 1, "discarded": 1})
        # every file is back to the reference after the run, so one version cannot leak into the next
        self.assertEqual(self.grid([WrongVersion("same", "reviewer", "nothing changed", {BLOG: self.reference[BLOG]})])["survived"], 1)

    def test_a_version_that_breaks_old_behaviour_is_caught_by_the_existing_suite(self):
        # Creating a post without a title is accepted. No test of the search feature looks at that.
        text = self.reference[BLOG]
        old = 'if not title:\n            error = "Title is required."'
        self.assertEqual(text.count(old), 2)
        no_title_check = WrongVersion("rev-01", "reviewer", "a post needs no title", {BLOG: text.replace(old, 'if False:\n            error = "Title is required."')})
        self.assertEqual(self.grid([no_title_check])["survived"], 1)
        stable = {"tests.test_blog::test_create_update_validate[/create]", "tests.test_blog::test_index"}
        summary = self.grid([no_title_check], suite_stable=stable)
        self.assertEqual((summary["caught"], summary["existing_suite_run_against_survivors"]), (1, True))
        self.assertEqual(no_title_check.caught_by, ["tests.test_blog::test_create_update_validate[/create]"])
        self.assertEqual(no_title_check.note, "caught by the existing suite, not by the new tests")

    def test_versions_run_one_after_another_do_not_leak_into_each_other(self):
        # Same file, rewritten for every version, with runs well under a second apart: the case in which a
        # VM-based docker showed a container the previous version's content.
        shorter = versions_from_edits(self.reference, [ALWAYS_SAYS_NO_MATCH])[0]
        unchanged = [WrongVersion(f"same-{i}", "reviewer", "nothing changed", {PAGE: self.reference[PAGE]}) for i in range(3)]
        spaces = versions_from_edits(self.reference, [KEEPS_SPACES])[0]
        order = [unchanged[0], shorter, unchanged[1], spaces, unchanged[2]]
        self.grid(order)
        self.assertEqual([v.outcome for v in order], ["survived", "survived", "survived", "caught", "survived"])
        self.assertEqual(len(spaces.caught_by), 2)


def call(name, **arguments):
    return ToolCall(f"c{id(arguments)}", name, arguments)


def step(*calls):
    return Reply("", tuple(calls), Usage(100, 10, 0.001))


@unittest.skipIf(_ready(), _ready() or "")
class PipelineWithGrid(unittest.TestCase):
    def setUp(self):
        (ROOT / "workspace").mkdir(exist_ok=True)
        self.workspace = Path(tempfile.mkdtemp(prefix="test-", dir=ROOT / "workspace"))
        self.addCleanup(shutil.rmtree, self.workspace, ignore_errors=True)
        self.output = self.workspace / "output"
        solved = fresh_copy(BASE, RECIPE.commit, self.workspace, "solved")
        self.files = {}
        for name in ("solution/solution.diff", "tests/tests.diff"):
            diff = (PACKAGE / name).read_text()
            self.assertEqual(apply_diff(solved, diff).exit_code, 0)
            self.files[name] = {f: (solved / f).read_text() for f in files_in_diff(diff)}
        self.test_file, self.test_text = next(iter(self.files["tests/tests.diff"].items()))
        self.ticket = (PACKAGE / "instruction.md").read_text().replace(
            "## Out of scope", "## Interface\n\n`GET /?q=<text>`; a text input named `q`.\n\n## Out of scope")

    def factory(self, test_writer, wrong_writer, **grid):
        writes = [call("write_file", path=p, content=c) for p, c in self.files["solution/solution.diff"].items()]
        self.roles = Roles(
            ScriptedClient([step(call("write_file", path=".tf/instruction.md", content=self.ticket)), step(call("finish", summary="ok"))]),
            ScriptedClient([step(*writes), step(call("finish", summary="built"))]),
            ScriptedClient([step(call("write_file", path=self.test_file, content=self.test_text)), step(call("finish", summary="tested")),
                            *test_writer], "m-test"),
            wrong_writer)
        return Factory(RECIPE, Sandbox(), RECIPE.image_tag, BASE, self.workspace, self.output, self.roles,
                       ledger=Ledger(self.workspace / "ledger.jsonl"), baseline_runs=1,
                       grid=GridOptions(limit=6, **grid))

    def test_survivors_are_told_to_the_test_writer_and_the_new_test_catches_them(self):
        wrong = WrongWriter([KEEPS_SPACES], targeted=[ALWAYS_SAYS_NO_MATCH])  # the hunter finds the gap
        factory = self.factory([step(call("write_file", path=self.test_file, content=self.test_text + EXTRA_TEST)),
                                step(call("finish", summary="added one test"))], wrong, min_kind_size=1)
        attempt = factory.generate()
        self.assertEqual(wrong.asked[:2], ["submit_wrong_versions", "hunt"])

        self.assertTrue(attempt.accepted, (attempt.reason, attempt.notes))
        self.assertEqual(attempt.strengthening_rounds, 1)
        told = self.roles.test_writer.calls[2][0]["content"]  # what the strengthening round was given
        self.assertIn("- A search that finds posts still shows the sentence saying no posts match. (requirement 7)", told)
        self.assertNotIn("{% if query", told)  # the behaviour in words, never the code or the change
        self.assertNotIn("index.html", told)
        self.assertNotIn("_like_pattern", json.dumps(self.roles.test_writer.calls, default=str))
        out = self.output / "tasks" / attempt.task_id
        grid = json.loads((out / "validation" / "evidence.json").read_text())["wrong_versions"]
        self.assertTrue(grid["passed"])
        self.assertEqual((grid["by_kind"]["model"]["caught"], grid["by_kind"]["targeted"]["caught"]), (1, 1))
        self.assertEqual(grid["before_strengthening"]["by_kind"]["targeted"], {
            **grid["before_strengthening"]["by_kind"]["targeted"], "caught": 0, "survived": 1})
        self.assertEqual(grid["strengthening_rounds"], 1)
        model = [v for v in grid["versions"] if v["kind"] == "targeted"]
        self.assertEqual(model[0]["caught_by"], ["tests.test_blog_search::test_no_match_message_is_absent_when_posts_match"])
        self.assertNotIn("files", model[0])
        self.assertIn("test_no_match_message_is_absent_when_posts_match", (out / "tests/tests.diff").read_text())
        meta = tomllib.loads((out / "task.toml").read_text())
        self.assertEqual(meta["generation"]["strengthening_rounds"], 1)
        self.assertEqual(meta["generation"]["wrong_version_writer_model"], "m-wrong")
        self.assertIn("wrong versions", attempt.reason)

    def test_tests_that_let_too_many_wrong_versions_through_are_rejected(self):
        wrong = WrongWriter([ALWAYS_SAYS_NO_MATCH, KEEPS_SPACES])
        # The test writer answers the strengthening round by saying the ticket does not require it.
        factory = self.factory([step(call("finish", summary="NOT REQUIRED: the ticket allows the sentence"))], wrong,
                               min_kind_size=2)
        attempt = factory.generate()
        self.assertFalse(attempt.accepted)
        self.assertEqual(attempt.stage, "wrong_versions")
        self.assertIn("wrong versions through", attempt.reason)
        self.assertIn("model versions: 0.5", attempt.reason)
        self.assertIn("test writer, strengthening: NOT REQUIRED: the ticket allows the sentence", attempt.notes)
        self.assertFalse((self.output / "rejected" / attempt.task_id / "validation" / "strengthening_dropped.json").exists())

    def test_strengthened_tests_that_fail_the_check_are_dropped_and_kept_on_record(self):
        wrong = WrongWriter([KEEPS_SPACES], targeted=[ALWAYS_SAYS_NO_MATCH])
        broken = self.test_text + "\n\ndef test_made_up(client, posts):\n    assert b'Search results for' in client.get('/?q=bread').data\n"
        factory = self.factory([step(call("write_file", path=self.test_file, content=broken)),
                                step(call("finish", summary="added one test"))], wrong, min_kind_size=1)
        attempt = factory.generate()
        self.assertFalse(attempt.accepted)  # the gap stays open, so the targeted kind is at 0 of 1
        self.assertTrue(any(n.startswith("strengthened tests dropped: they did not pass the three-state check") for n in attempt.notes))
        kept = json.loads((self.output / "rejected" / attempt.task_id / "validation" / "strengthening_dropped.json").read_text())
        self.assertIn("test_made_up", kept["tests_diff"])
        self.assertEqual(kept["report"]["grading"]["new_not_passing"], ["tests.test_blog_search::test_made_up"])
        self.assertNotIn("test_made_up", (self.output / "rejected" / attempt.task_id / "tests" / "tests.diff").read_text())
        rejected = self.output / "rejected" / attempt.task_id
        evidence = json.loads((rejected / "validation" / "evidence.json").read_text())
        self.assertTrue(evidence["valid"])  # the three states hold; the grid is what rejected it
        self.assertFalse(evidence["wrong_versions"]["passed"])


if __name__ == "__main__":
    unittest.main()
