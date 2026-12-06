"""Harbor 0.25 export: the files a checked package gains, and the verifier's reward rule."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

from task_factory.packaging.harbor import GRADE, HarborExportError, export_harbor, harbor_lists
from task_factory.sandbox.recipe import Recipe

RECIPE = Recipe(name="cli", source="https://example.com/cli", commit="a" * 40, image="python:3.12-slim",
                setup=("pip install -e . pytest",), test_command="python -m pytest -q --junitxml=.tf/junit.xml",
                targeted_command="python -m pytest -q --junitxml=.tf/junit.xml {targets}", junit=(".tf/junit.xml",),
                timeout_s=600, test_paths=("tests/*",), license="BSD-3-Clause")

TESTS_DIFF = """diff --git a/tests/test_new.py b/tests/test_new.py
new file mode 100644
--- /dev/null
+++ b/tests/test_new.py
@@ -0,0 +1,2 @@
+def test_a():
+    assert True
"""

GRADING = {"fail_to_pass": ["tests.test_new::test_a", "tests.test_new::test_s"],
           "passes_against_stub": ["tests.test_new::test_s"],
           "new_passing_without_feature": ["tests.test_new::test_guard"],
           "pass_to_pass_tests": ["tests.test_old::test_x", "tests.test_old::test_y"], "pass_to_pass": 2}


class HarborListsTests(unittest.TestCase):
    def test_lists(self):
        f2p, p2p = harbor_lists(GRADING)
        self.assertEqual(f2p, ["tests.test_new::test_a"])  # a test the stub passes earns no reward
        self.assertEqual(p2p, ["tests.test_new::test_guard", "tests.test_old::test_x", "tests.test_old::test_y"])

    def test_old_evidence_without_pass_to_pass_list_is_refused(self):
        with self.assertRaises(HarborExportError):
            harbor_lists({"fail_to_pass": ["t"], "pass_to_pass": 3})

    def test_no_fail_to_pass_is_refused(self):
        with self.assertRaises(HarborExportError):
            harbor_lists({"fail_to_pass": [], "pass_to_pass_tests": ["t"]})


class ExportTests(unittest.TestCase):
    def setUp(self):
        self.pkg = Path(tempfile.mkdtemp()) / "cli-new-flag"
        (self.pkg / "tests").mkdir(parents=True)
        (self.pkg / "solution").mkdir()
        (self.pkg / "validation").mkdir()
        (self.pkg / "task.toml").write_text(
            '[task]\nid = "cli-new-flag"\ntitle = "New flag"\ntype = "new_feature"\ndifficulty = "easy"\n\n'
            f'[repository]\nsource = "https://example.com/cli"\nbase_commit = "{"a" * 40}"\nlanguage = "python"\n\n'
            '[tests]\nfeature_command = "pytest tests/test_new.py"\n')
        (self.pkg / "tests" / "tests.diff").write_text(TESTS_DIFF)
        (self.pkg / "solution" / "solution.diff").write_text("")
        (self.pkg / "validation" / "evidence.json").write_text(
            json.dumps({"base_commit": "a" * 40, "valid": True, "grading": GRADING}))

    def test_files_and_task_toml(self):
        done = export_harbor(self.pkg, RECIPE)
        self.assertEqual((done["fail_to_pass"], done["pass_to_pass"]), (1, 3))
        for rel in ("environment/Dockerfile", "solution/solve.sh", "tests/test.sh",
                    "tests/fail_to_pass.json", "tests/pass_to_pass.json"):
            self.assertTrue((self.pkg / rel).is_file(), rel)
        meta = tomllib.loads((self.pkg / "task.toml").read_text())
        self.assertEqual(meta["schema_version"], "1.4")
        self.assertEqual(meta["task"]["name"], "nexkrit/cli-new-flag")
        self.assertEqual(meta["task"]["id"], "cli-new-flag")  # the factory's own fields stay
        self.assertEqual(meta["metadata"]["base_commit"], "a" * 40)
        self.assertEqual(meta["metadata"]["license"], "BSD-3-Clause")
        self.assertIn("timeout_sec", meta["verifier"])
        dockerfile = (self.pkg / "environment" / "Dockerfile").read_text()
        self.assertIn("a" * 40, dockerfile)
        self.assertIn("RUN pip install -e . pytest", dockerfile)
        test_sh = (self.pkg / "tests" / "test.sh").read_text()
        self.assertIn("git checkout -q \"$BASE\" -- tests", test_sh)
        self.assertIn("git clean -fdxq -- tests || {", test_sh)  # a failed reset writes no reward
        self.assertIn("git apply --whitespace=nowarn /tests/tests.diff", test_sh)
        self.assertIn("tests/test_new.py", test_sh)

    @unittest.skipUnless(shutil.which("bash") and shutil.which("git"), "needs bash and git")
    def test_a_failed_reset_stops_the_verifier(self):
        # A solver that deletes .git must not get graded on the tree it left behind.
        export_harbor(self.pkg, RECIPE)
        script = (self.pkg / "tests" / "test.sh").read_text().replace("cd /app", f"cd {self.pkg.as_posix()}")
        script = script.replace("mkdir -p /logs/verifier", "true")
        run = subprocess.run(["bash", "-c", script], capture_output=True, text=True)
        self.assertEqual(run.returncode, 2, run.stdout + run.stderr)
        self.assertIn("could not reset tests", run.stdout)

    def test_export_twice_gives_the_same_files(self):
        export_harbor(self.pkg, RECIPE)
        first = (self.pkg / "task.toml").read_text()
        export_harbor(self.pkg, RECIPE)
        self.assertEqual((self.pkg / "task.toml").read_text(), first)

    def test_evidence_from_another_commit_is_refused(self):
        (self.pkg / "validation" / "evidence.json").write_text(
            json.dumps({"base_commit": "b" * 40, "grading": GRADING}))
        with self.assertRaises(HarborExportError):
            export_harbor(self.pkg, RECIPE)


def junit(cases: dict[str, str]) -> str:
    body = []
    for tid, outcome in cases.items():
        cls, name = tid.split("::")
        inner = {"passed": "", "failed": "<failure message='x'/>", "error": "<error message='x'/>",
                 "skipped": "<skipped/>"}[outcome]
        body.append(f'<testcase classname="{cls}" name="{name}">{inner}</testcase>')
    return f'<testsuites><testsuite>{"".join(body)}</testsuite></testsuites>'


class RewardTests(unittest.TestCase):
    """The grading script from test.sh, run with its fixed paths pointed at a temporary folder."""

    def reward(self, cases: dict[str, str] | None) -> float | None:
        root = Path(tempfile.mkdtemp())
        (root / "tests").mkdir()
        (root / "logs").mkdir()
        (root / "tests" / "fail_to_pass.json").write_text(json.dumps(["t.new::a", "t.new::b"]))
        (root / "tests" / "pass_to_pass.json").write_text(json.dumps(["t.old::x"]))
        report = root / "junit.xml"
        if cases is not None:
            report.write_text(junit(cases))
        script = GRADE.replace("/tests/", f"{root.as_posix()}/tests/").replace("/logs/verifier/", f"{root.as_posix()}/logs/")
        subprocess.run([sys.executable, "-c", script, json.dumps([report.as_posix()])], capture_output=True, text=True)
        out = root / "logs" / "reward.txt"
        return float(out.read_text()) if out.exists() else None

    def test_nop_like_run_gives_zero(self):
        self.assertEqual(self.reward({"t.old::x": "passed", "t.new::a": "failed", "t.new::b": "error"}), 0.0)

    def test_oracle_like_run_gives_one(self):
        self.assertEqual(self.reward({"t.old::x": "passed", "t.new::a": "passed", "t.new::b": "passed"}), 1.0)

    def test_partial_credit(self):
        self.assertEqual(self.reward({"t.old::x": "passed", "t.new::a": "passed", "t.new::b": "failed"}), 0.5)

    def test_a_broken_regression_test_gives_zero(self):
        self.assertEqual(self.reward({"t.old::x": "failed", "t.new::a": "passed", "t.new::b": "passed"}), 0.0)

    def test_a_missing_regression_test_gives_zero(self):
        self.assertEqual(self.reward({"t.new::a": "passed", "t.new::b": "passed"}), 0.0)

    def test_no_report_writes_no_reward(self):
        self.assertIsNone(self.reward(None))


if __name__ == "__main__":
    unittest.main()
