"""The per-test check, run for real in containers on the Flask tutorial application.

Needs a reachable docker and the environment image, so it is skipped elsewhere. Prepare with:

    task-factory env recipes/flaskr.toml
"""

from __future__ import annotations

import dataclasses
import shutil
import tempfile
import unittest
from pathlib import Path

from task_factory.models import StateOutcome
from task_factory.packaging.writer import read_package
from task_factory.repo.git import diff_working_tree
from task_factory.repo.loader import fresh_copy
from task_factory.sandbox.container import Sandbox
from task_factory.sandbox.recipe import load_recipe
from task_factory.validation.pertest import validate_in_container

ROOT = Path(__file__).resolve().parent.parent
RECIPE = load_recipe(ROOT / "recipes" / "flaskr.toml")
BASE = ROOT / "workspace" / "flask-base"
PACKAGE = ROOT / "examples" / "handwritten" / "flaskr-post-search"
BLOG = "examples/tutorial/flaskr/blog.py"

WEAK_TEST = '''\
def test_index_still_loads(client):
    assert client.get("/?q=bread").status_code == 200
'''


def new_file_diff(path: str, content: str) -> str:
    lines = content.splitlines()
    body = "\n".join("+" + line for line in lines)
    return (f"diff --git a/{path} b/{path}\nnew file mode 100644\n--- /dev/null\n+++ b/{path}\n"
            f"@@ -0,0 +1,{len(lines)} @@\n{body}\n")


def _ready() -> str | None:
    sandbox = Sandbox()
    if not sandbox.available():
        return "docker is not reachable"
    if not sandbox.image_exists(RECIPE.image_tag) or not BASE.exists():
        return "environment not prepared: run `task-factory env recipes/flaskr.toml`"
    return None


@unittest.skipIf(_ready(), _ready() or "")
class ContainerValidation(unittest.TestCase):
    def setUp(self):
        # Inside the project: a VM-based docker (Colima, Docker Desktop) shares only the home folder,
        # so a system temp directory would be mounted empty.
        (ROOT / "workspace").mkdir(exist_ok=True)
        self.workspace = Path(tempfile.mkdtemp(prefix="test-", dir=ROOT / "workspace"))
        self.addCleanup(shutil.rmtree, self.workspace, ignore_errors=True)
        self.sandbox = Sandbox()
        self.pkg = read_package(PACKAGE)

    def check(self, pkg, recipe=RECIPE, guardrails=True):
        return validate_in_container(pkg, recipe, self.sandbox, RECIPE.image_tag, BASE, self.workspace, 1,
                                     guardrails=guardrails)

    def test_commands_are_told_how_many_cpus_they_may_use(self):
        work = fresh_copy(BASE, RECIPE.commit, self.workspace, "cpus")
        out = self.sandbox.run(RECIPE.image_tag, work, "echo cpus=$TF_CPUS", 60).output.strip()
        self.assertEqual(out, f"cpus={int(float(self.sandbox.cpus()))}")

    def test_handwritten_task_is_valid(self):
        report = self.check(self.pkg)
        self.assertTrue(report.valid, report.to_dict())
        self.assertEqual(len(report.grading["fail_to_pass"]), 11)
        self.assertEqual(report.grading["fail_kinds"], {"failed": 11})
        self.assertEqual(report.grading["pass_to_pass"], 24)
        # State 3 ran three times and the stub control ran: every fail-to-pass test fails on behaviour.
        self.assertEqual(report.environment["feature_removed_runs"], 3)
        self.assertEqual(report.environment["stub_control"], "ran")
        self.assertEqual(report.grading["passes_against_stub"], [])
        self.assertEqual([s.name for s in report.states][-1], "stub_applied")
        self.assertEqual(report.states[-1].actual, StateOutcome.FAIL)

    def test_a_test_that_only_checks_a_new_name_exists_is_caught_by_the_stub(self):
        exists = "from flaskr.blog import _like_pattern\n\n\ndef test_helper_exists():\n    assert callable(_like_pattern)\n"
        report = self.check(dataclasses.replace(self.pkg, tests_diff=self.pkg.tests_diff + new_file_diff(
            "examples/tutorial/tests/test_exists.py", exists)))
        self.assertTrue(report.valid, report.to_dict())  # the other eleven still fail on behaviour
        # Without the feature the new file does not import, pytest stops at the collection error and no new
        # test runs, so the three guard tests (they pass either way) look fail-to-pass too. The stub shows
        # they are not.
        self.assertEqual(report.grading["passes_against_stub"], [
            "tests.test_blog_search::test_blank_term_shows_every_post[   ]",
            "tests.test_blog_search::test_blank_term_shows_every_post[]",
            "tests.test_blog_search::test_no_term_shows_every_post",
            "tests.test_exists::test_helper_exists"])
        self.assertEqual(len(report.grading["fail_to_pass"]), 11)
        only = dataclasses.replace(self.pkg, tests_diff=new_file_diff("examples/tutorial/tests/test_exists.py", exists))
        report = self.check(only)
        self.assertFalse(report.valid)
        self.assertEqual(report.states[-1].name, "stub_applied")
        self.assertEqual(report.states[-1].actual, StateOutcome.PASS)

    def test_a_solution_that_changes_test_or_runner_files_is_refused(self):
        hook = new_file_diff("examples/tutorial/conftest.py", "def pytest_runtest_makereport(item, call):\n    pass\n")
        report = self.check(dataclasses.replace(self.pkg, solution_diff=self.pkg.solution_diff + hook))
        self.assertFalse(report.valid)
        self.assertEqual(report.states[-1].actual, StateOutcome.ERROR)
        self.assertIn("the solution diff changes test-runner files: examples/tutorial/conftest.py", report.states[-1].log_tail)
        extra = new_file_diff("examples/tutorial/tests/test_extra.py", "def test_x():\n    pass\n")
        report = self.check(dataclasses.replace(self.pkg, solution_diff=self.pkg.solution_diff + extra))
        self.assertIn("the solution diff changes test files", report.states[-1].log_tail)
        report = self.check(dataclasses.replace(self.pkg, tests_diff=self.pkg.tests_diff + new_file_diff(
            "examples/tutorial/flaskr/extra.py", "x = 1\n")))
        self.assertIn("the tests diff changes files outside the test folders", report.states[-1].log_tail)

    def test_new_tests_skipped_with_the_reference_are_rejected(self):
        skipped = "import pytest\n\n\n@pytest.mark.skip\ndef test_nothing(client):\n    assert False\n"
        report = self.check(dataclasses.replace(self.pkg, tests_diff=self.pkg.tests_diff + new_file_diff(
            "examples/tutorial/tests/test_skipped.py", skipped)))
        self.assertFalse(report.valid)
        self.assertEqual(report.grading["new_skipped_with_reference"], ["tests.test_skipped::test_nothing"])

    def test_tests_that_pass_without_the_feature_are_rejected(self):
        weak = dataclasses.replace(
            self.pkg, tests_diff=new_file_diff("examples/tutorial/tests/test_weak.py", WEAK_TEST))
        report = self.check(weak)
        self.assertFalse(report.valid)
        self.assertEqual(report.grading["fail_to_pass"], [])
        self.assertEqual(report.states[-1].actual, StateOutcome.PASS)

    def test_a_solution_that_breaks_an_existing_test_is_rejected(self):
        work = fresh_copy(BASE, RECIPE.commit, self.workspace, "edit")
        target = work / BLOG
        target.write_text(target.read_text().replace('" ORDER BY created DESC"', '" ORDER BY created DESC LIMIT 0"'))
        breaking = dataclasses.replace(self.pkg, solution_diff=diff_working_tree(work, [BLOG]))
        self.assertIn("2 line(s) of code", self.check(breaking).states[-1].log_tail)  # too small to be a task
        report = self.check(breaking, guardrails=False)  # the checker's regression detection, on its own
        self.assertFalse(report.valid)
        self.assertIn("tests.test_blog::test_index", report.grading["regressions"])
        self.assertTrue(report.environment["suite_rerun_to_confirm_regressions"])

    def test_a_timeout_is_an_error_not_a_failure(self):
        slow = dataclasses.replace(RECIPE, targeted_command="sleep 60 # {targets}", timeout_s=3)
        report = self.check(self.pkg, slow)
        self.assertFalse(report.valid)
        self.assertEqual(report.states[-1].actual, StateOutcome.ERROR)

    def test_no_report_without_the_feature_is_an_error_not_a_failure(self):
        # The run exits non-zero and writes no report, as a crashed test process would.
        broken = dataclasses.replace(
            RECIPE, targeted_command="test -f examples/tutorial/flaskr/templates/blog/_x.html # {targets}")
        report = self.check(self.pkg, broken)
        self.assertFalse(report.valid)
        self.assertEqual(report.states[-1].actual, StateOutcome.ERROR)

    def test_a_regression_hidden_by_an_edited_test_is_caught(self):
        work = fresh_copy(BASE, RECIPE.commit, self.workspace, "edit")
        target = work / BLOG
        target.write_text(target.read_text().replace('" ORDER BY created DESC"', '" ORDER BY created DESC LIMIT 0"'))
        solution = diff_working_tree(work, [BLOG])
        # The tests diff rewrites the existing test that the broken solution fails.
        existing = work / "examples/tutorial/tests/test_blog.py"
        text = existing.read_text()
        start, end = text.index("def test_index("), text.index('@pytest.mark.parametrize("path", ("/create"')
        existing.write_text(text[:start] + "def test_index(client, auth):\n    assert client.get('/').status_code == 200\n\n\n" + text[end:])
        tests = diff_working_tree(work, ["examples/tutorial/tests/test_blog.py"]) + new_file_diff(
            "examples/tutorial/tests/test_extra.py", "def test_feature(client):\n    assert b'No posts' in client.get('/?q=zz').data\n")
        report = self.check(dataclasses.replace(self.pkg, solution_diff=solution, tests_diff=tests), guardrails=False)
        self.assertTrue(report.environment["solution_only_suite_run"])
        self.assertFalse(report.valid)
        self.assertIn("tests.test_blog::test_index", report.grading["regressions_solution_only"])

    def test_the_container_has_no_network(self):
        probe = "python -c \"import socket; socket.create_connection(('1.1.1.1', 443), 3)\""
        result = self.sandbox.run(RECIPE.image_tag, self.workspace, probe, 30)
        self.assertNotEqual(result.exit_code, 0)


if __name__ == "__main__":
    unittest.main()
