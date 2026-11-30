"""Per-test grading of the three states (pure logic, no containers)."""

from __future__ import annotations

import unittest
from pathlib import Path

from task_factory.results.junit import TestOutcome as O
from task_factory.sandbox.recipe import Recipe
from task_factory.models import RepoProfile, TaskPackage, TaskSpec, TaskType
from task_factory.validation.pertest import files_in_diff, grade, runnable_tests, validate_in_container

BASE = {"old::a": O.PASSED, "old::b": O.PASSED, "old::broken": O.FAILED}


class GradeTests(unittest.TestCase):
    def test_good_task(self):
        ref_new = {"new::x": O.PASSED, "new::y": O.PASSED}
        g = grade([BASE], {**BASE, **ref_new}, ref_new, {"new::x": O.FAILED, "new::y": O.ERROR})
        self.assertTrue(g.ok, g.problems)
        self.assertEqual(g.fail_to_pass, ["new::x", "new::y"])
        self.assertEqual(g.fail_kinds, {"failed": 1, "error": 1})
        self.assertEqual(g.pass_to_pass, 2)
        self.assertEqual(g.baseline_not_passing, ["old::broken"])

    def test_new_tests_that_pass_without_the_feature_are_not_fail_to_pass(self):
        ref_new = {"new::x": O.PASSED}
        g = grade([BASE], {**BASE, **ref_new}, ref_new, {"new::x": O.PASSED})
        self.assertFalse(g.ok)
        self.assertEqual(g.new_passing_without_feature, ["new::x"])

    def test_uncollectable_file_counts_as_missing_and_is_flagged(self):
        ref_new = {"new::x": O.PASSED}
        g = grade([BASE], {**BASE, **ref_new}, ref_new, {"::tests/test_new.py": O.ERROR})
        self.assertEqual(g.fail_kinds, {"missing": 1})
        self.assertTrue(g.ok)
        self.assertIn("no fail-to-pass test fails on an assertion", g.warnings[0])

    def test_a_test_skipped_without_the_feature_is_not_fail_to_pass(self):
        ref_new = {"new::x": O.PASSED, "new::y": O.PASSED}
        g = grade([BASE], {**BASE, **ref_new}, ref_new, {"new::x": O.FAILED, "new::y": O.SKIPPED})
        self.assertEqual(g.fail_to_pass, ["new::x"])
        self.assertEqual(g.new_skipped_without_feature, ["new::y"])
        self.assertFalse(g.ok)

    def test_a_test_skipped_with_the_reference_is_a_problem(self):
        ref_new = {"new::x": O.PASSED, "new::y": O.SKIPPED}
        g = grade([BASE], {**BASE, **ref_new}, ref_new, {"new::x": O.FAILED, "new::y": O.FAILED})
        self.assertEqual(g.fail_to_pass, ["new::x"])
        self.assertEqual(g.new_skipped_with_reference, ["new::y"])
        self.assertIn("1 new test(s) are skipped with the reference solution, so they check nothing", g.problems)

    def test_a_new_test_must_also_pass_inside_the_whole_suite(self):
        ref_new = {"new::x": O.PASSED}
        g = grade([BASE], {**BASE, "new::x": O.FAILED}, ref_new, {"new::x": O.FAILED})
        self.assertEqual(g.new_not_passing_in_suite, ["new::x"])
        self.assertFalse(g.ok)
        g = grade([BASE], dict(BASE), ref_new, {"new::x": O.FAILED})  # the suite never ran it
        self.assertEqual(g.new_not_passing_in_suite, ["new::x"])

    def test_regression_hidden_by_an_edited_test_shows_in_the_solution_only_run(self):
        ref_new = {"new::x": O.PASSED}
        full = {**BASE, **ref_new}  # the tests diff rewrote old::b, so it still passes
        g = grade([BASE], full, ref_new, {"new::x": O.FAILED}, solution_only={**BASE, "old::b": O.FAILED})
        self.assertEqual(g.regressions, [])
        self.assertEqual(g.regressions_solution_only, ["old::b"])
        self.assertFalse(g.ok)

    def test_few_feature_dependent_tests_is_a_warning(self):
        ref_new = {f"new::{i}": O.PASSED for i in range(5)}
        removed = {**ref_new, "new::0": O.FAILED}
        g = grade([BASE], {**BASE, **ref_new}, ref_new, removed)
        self.assertTrue(g.ok)
        self.assertIn("only 1 of 5 new tests depend on the feature", g.warnings)

    def test_a_regression_must_fail_in_both_suite_runs(self):
        ref_new = {"new::x": O.PASSED}
        first = {"old::a": O.FAILED, "old::b": O.FAILED, **ref_new}
        second = {"old::a": O.PASSED, "old::b": O.FAILED, **ref_new}
        g = grade([BASE], first, ref_new, {"new::x": O.FAILED}, reference_rerun=second)
        self.assertEqual(g.regressions, ["old::b"])
        self.assertEqual(g.regressions_not_confirmed, ["old::a"])
        # a new test that fails in either suite run is not accepted
        g = grade([BASE], {**BASE, **ref_new}, ref_new, {"new::x": O.FAILED}, reference_rerun={**BASE, "new::x": O.FAILED})
        self.assertEqual(g.new_not_passing_in_suite, ["new::x"])

    def test_build_failure_kind(self):
        ref_new = {"new::x": O.PASSED}
        g = grade([BASE], {**BASE, **ref_new}, ref_new, {}, absent_kind="build")
        self.assertEqual(g.fail_kinds, {"build": 1})

    def test_regression_is_caught(self):
        ref_new = {"new::x": O.PASSED}
        g = grade([BASE], {"old::a": O.PASSED, "old::b": O.FAILED, **ref_new}, ref_new, {"new::x": O.FAILED})
        self.assertEqual(g.regressions, ["old::b"])
        self.assertFalse(g.ok)

    def test_a_removed_existing_test_is_a_regression(self):
        ref_new = {"new::x": O.PASSED}
        g = grade([BASE], {"old::a": O.PASSED, **ref_new}, ref_new, {"new::x": O.FAILED})
        self.assertEqual(g.regressions, ["old::b"])

    def test_flaky_baseline_tests_are_left_out_of_the_regression_set(self):
        second = {**BASE, "old::b": O.FAILED}
        ref_new = {"new::x": O.PASSED}
        g = grade([BASE, second], {"old::a": O.PASSED, "old::b": O.FAILED, **ref_new}, ref_new, {"new::x": O.FAILED})
        self.assertEqual(g.baseline_flaky, ["old::b"])
        self.assertEqual(g.regressions, [])
        self.assertTrue(g.ok)

    def test_new_test_failing_with_the_reference(self):
        ref_new = {"new::x": O.PASSED, "new::y": O.FAILED}
        g = grade([BASE], {**BASE, **ref_new}, ref_new, {"new::x": O.FAILED, "new::y": O.FAILED})
        self.assertEqual(g.new_not_passing, ["new::y"])
        self.assertFalse(g.ok)


DIFF = """\
diff --git a/tests/test_new.py b/tests/test_new.py
new file mode 100644
--- /dev/null
+++ b/tests/test_new.py
@@ -0,0 +1 @@
+x = 1
diff --git a/tests/data.sql b/tests/data.sql
--- a/tests/data.sql
+++ b/tests/data.sql
@@ -1 +1 @@
-a
+b
diff --git a/src/test/java/shop/CartTests.java b/src/test/java/shop/CartTests.java
--- a/src/test/java/shop/CartTests.java
+++ b/src/test/java/shop/CartTests.java
@@ -1 +1 @@
-a
+b
"""


DELETE_CONFTEST = """\
diff --git a/conftest.py b/conftest.py
deleted file mode 100644
--- a/conftest.py
+++ /dev/null
@@ -1,2 +0,0 @@
-import pytest
--- a/this line is code, not a header
"""
DELETE_SOURCE = """\
diff --git a/src/app.py b/src/app.py
deleted file mode 100644
--- a/src/app.py
+++ /dev/null
@@ -1 +0,0 @@
-x = 1
diff --git a/tests/test_new.py b/tests/test_new.py
new file mode 100644
--- /dev/null
+++ b/tests/test_new.py
@@ -0,0 +1 @@
+x = 1
"""
RENAME = """\
diff --git a/src/old.py b/src/new.py
similarity index 100%
rename from src/old.py
rename to src/new.py
"""


class DiffAndRecipeTests(unittest.TestCase):
    def test_files_in_diff(self):
        self.assertEqual(files_in_diff(DIFF),
                         ["src/test/java/shop/CartTests.java", "tests/data.sql", "tests/test_new.py"])
        self.assertEqual(runnable_tests(self._recipe(), DIFF), ["tests/test_new.py"])
        self.assertEqual(runnable_tests(self._recipe(target_style="maven"), DIFF), ["src/test/java/shop/CartTests.java"])

    def test_deleted_and_renamed_files_are_in_the_diff(self):
        self.assertEqual(files_in_diff(DELETE_CONFTEST), ["conftest.py"])
        self.assertEqual(files_in_diff(DELETE_SOURCE), ["src/app.py", "tests/test_new.py"])
        self.assertEqual(files_in_diff(RENAME), ["src/new.py", "src/old.py"])
        self.assertEqual(runnable_tests(self._recipe(), DELETE_SOURCE), ["tests/test_new.py"])

    def _refused(self, solution: str, tests: str) -> str:
        """Why validate_in_container stops before anything runs."""
        class NoSandbox:
            def image_id(self, tag):
                return "sha256:fake"

        recipe = self._recipe(test_paths=("tests/*",))
        spec = TaskSpec("t-1", TaskType.NEW_FEATURE, "t", "# t\n")
        pkg = TaskPackage(spec, RepoProfile(Path("."), "s", recipe.commit), solution, tests, "t")
        report = validate_in_container(pkg, recipe, NoSandbox(), "img", Path("."), Path("."))
        self.assertEqual(len(report.states), 1)
        return report.states[0].log_tail

    def test_a_solution_that_deletes_a_runner_file_is_refused(self):
        self.assertIn("the solution diff changes test-runner files: conftest.py",
                      self._refused(DELETE_CONFTEST, "--- /dev/null\n+++ b/tests/test_new.py\n@@ -0,0 +1 @@\n+x = 1\n"))

    def test_a_solution_that_deletes_an_empty_runner_file_is_refused(self):
        # No ---/+++ lines: the path comes from the `diff --git` header.
        empty = "diff --git a/conftest.py b/conftest.py\ndeleted file mode 100644\nindex e69de29..0000000\n"
        solution = "--- a/src/x.py\n+++ b/src/x.py\n@@ -1 +1 @@\n-a = 1\n+a = 2\n" + empty
        self.assertIn("the solution diff changes test-runner files: conftest.py",
                      self._refused(solution, "--- /dev/null\n+++ b/tests/test_new.py\n@@ -0,0 +1 @@\n+x = 1\n"))

    def test_a_tests_diff_that_deletes_a_source_file_is_refused(self):
        solution = "--- a/src/x.py\n+++ b/src/x.py\n@@ -1 +1 @@\n-a = 1\n+a = 2\n"
        self.assertIn("the tests diff changes files outside the test folders: src/app.py",
                      self._refused(solution, DELETE_SOURCE))

    def _recipe(self, **kw):
        args = dict(name="r", source="s", commit="c" * 40, image="img", setup=("a",), test_command="t",
                    targeted_command="run {targets}", junit=("j.xml",))
        args.update(kw)
        return Recipe(**args)

    def test_targeted_commands(self):
        self.assertEqual(self._recipe().targeted(["tests/b.py", "tests/a b.py"]), "run 'tests/a b.py' tests/b.py")
        maven = self._recipe(target_style="maven").targeted(["src/test/java/shop/CartTests.java"])
        self.assertIn("-Dtest=CartTests", maven)

    def test_image_tag_changes_with_setup(self):
        self.assertNotEqual(self._recipe().image_tag, self._recipe(setup=("b",)).image_tag)

    def test_test_runner_files_are_protected(self):
        from task_factory.sandbox.recipe import load_recipe
        from pathlib import Path
        recipes = Path(__file__).resolve().parent.parent / "recipes"
        flaskr = load_recipe(recipes / "flaskr.toml")
        for path in ("conftest.py", "examples/tutorial/conftest.py", "examples/tutorial/Conftest.py", "pytest.ini",
                     "examples/tutorial/pyproject.toml", "src/sitecustomize.py", "hook.pth"):
            self.assertTrue(flaskr.is_protected(path), path)
        self.assertFalse(flaskr.is_protected("examples/tutorial/flaskr/blog.py"))
        petclinic = load_recipe(recipes / "spring-petclinic.toml")
        self.assertTrue(petclinic.is_protected("pom.xml"))
        self.assertFalse(petclinic.is_protected("src/main/java/a/B.java"))

    def test_recipe_requires_placeholder(self):
        with self.assertRaises(ValueError):
            self._recipe(targeted_command="run")



class BaselineGuardTests(unittest.TestCase):
    """A baseline with no passing test means a broken environment, and must not be accepted."""

    def test_empty_baseline_is_refused(self):
        import subprocess
        import tempfile
        from pathlib import Path

        from task_factory.repo.git import CmdResult, head_commit
        from task_factory.validation.pertest import baseline

        tmp = Path(tempfile.mkdtemp())
        origin = tmp / "origin"
        origin.mkdir()
        (origin / "a.txt").write_text("a\n")
        for cmd in (["git", "init", "-q"], ["git", "add", "."],
                    ["git", "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "init"]):
            subprocess.run(cmd, cwd=origin, check=True)

        class NoTestsSandbox:
            def image_id(self, tag):
                return "sha256:fake"

            def run(self, image, workdir, command, timeout, env=None):
                (workdir / "j.xml").write_text('<testsuite tests="0"></testsuite>')
                return CmdResult(5, "no tests ran", 0.1)

        recipe = Recipe(name="r", source=str(origin), commit=head_commit(origin), image="img", setup=(),
                        test_command="t", targeted_command="t {targets}", junit=("j.xml",))
        with self.assertRaisesRegex(RuntimeError, "no passing test"):
            baseline(NoTestsSandbox(), recipe, "img", origin, tmp / "ws", runs=1)
        self.assertFalse((tmp / "ws" / "baselines").exists())


if __name__ == "__main__":
    unittest.main()
