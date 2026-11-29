"""Recording the baseline: a run that was killed or timed out is repeated once. No docker: a fake sandbox."""

from __future__ import annotations

import dataclasses
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from task_factory.repo.git import CmdResult
from task_factory.sandbox.recipe import load_recipe
from task_factory.validation.pertest import baseline

ROOT = Path(__file__).resolve().parent.parent
REPORT = '<testsuite><testcase classname="t" name="ok"/></testsuite>'


class FakeSandbox:
    """Hangs on the runs listed in `hang_on` (counted from 1), passes one test otherwise."""

    def __init__(self, hang_on: set[int]):
        self.hang_on, self.calls = hang_on, 0

    def image_id(self, tag: str) -> str:
        return "sha256:fake"

    def run(self, image, workdir: Path, command, timeout, env=None) -> CmdResult:
        self.calls += 1
        if self.calls in self.hang_on:
            return CmdResult(None, "bringing up nodes...\n[timeout]", 900.0)
        (workdir / "report.xml").write_text(REPORT)
        return CmdResult(0, "1 passed", 2.0)


class BaselineRepeatTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        base = self.root / "base"
        base.mkdir()
        for args in (["init", "-q"], ["config", "user.email", "t@example.com"], ["config", "user.name", "t"]):
            subprocess.run(["git", *args], cwd=base, check=True)
        (base / "app.py").write_text("x = 1\n")
        subprocess.run(["git", "add", "-A"], cwd=base, check=True)
        subprocess.run(["git", "commit", "-qm", "base"], cwd=base, check=True)
        commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=base, capture_output=True, text=True).stdout.strip()
        self.base = base
        self.recipe = dataclasses.replace(load_recipe(ROOT / "recipes" / "flaskr.toml"), commit=commit,
                                          junit=("report.xml",), name="fake")

    def record(self, sandbox: FakeSandbox, runs: int) -> dict:
        return baseline(sandbox, self.recipe, "img", self.base, self.root / "ws", runs)

    def test_a_run_that_hangs_once_is_repeated(self):
        sandbox = FakeSandbox(hang_on={2})  # the second baseline run hangs the first time
        stored = self.record(sandbox, runs=2)
        self.assertEqual(len(stored["runs"]), 2)
        self.assertEqual(stored["repeated_runs"], [2])
        self.assertEqual(sandbox.calls, 3)

    def test_a_run_that_hangs_twice_stops_the_baseline(self):
        with self.assertRaisesRegex(RuntimeError, "baseline run 1 for fake produced no passing test"):
            self.record(FakeSandbox(hang_on={1, 2}), runs=2)

    def test_runs_that_do_not_hang_are_not_repeated(self):
        sandbox = FakeSandbox(hang_on=set())
        stored = self.record(sandbox, runs=2)
        self.assertNotIn("repeated_runs", stored)
        self.assertEqual(sandbox.calls, 2)


if __name__ == "__main__":
    unittest.main()
