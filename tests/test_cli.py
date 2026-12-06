"""The command line: `demo` refuses a bad request before it builds anything (no docker, network or key), and
`validate` repeats a check whose run was killed."""

from __future__ import annotations

import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from task_factory.cli import main
from task_factory.models import StateOutcome, StateResult, ValidationReport
from task_factory.sandbox.recipe import load_recipe

RECIPE = Path(__file__).resolve().parent.parent / "recipes" / "flaskr.toml"



class MissingPathsAreNamed(unittest.TestCase):
    """A missing recipe or package gets a one-line error and exit code 2, before docker or a model is tried."""

    def run_cli(self, argv):
        import contextlib, io
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            code = main(argv)
        return code, err.getvalue()

    def test_missing_recipe(self):
        code, err = self.run_cli(["env", "recipes/no-such-recipe.toml"])
        self.assertEqual(code, 2)
        self.assertIn("recipe not found: recipes/no-such-recipe.toml", err)

    def test_missing_package(self):
        code, err = self.run_cli(["harbor", "output/tasks/no-such-task", "--recipe", "recipes/click.toml"])
        self.assertEqual(code, 2)
        self.assertIn("package not found: output/tasks/no-such-task", err)

class DemoChecks(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.config = self.tmp / "factory.toml"
        self.config.write_text(f'[factory]\nworkspace_dir = "{self.tmp / "workspace"}"\n')
        self.recording = self.tmp / "recording"
        self.recording.mkdir()
        # a package from an earlier demo, which a refused request must leave alone
        self.earlier = self.tmp / "workspace" / "demo" / "output" / "earlier"
        self.earlier.mkdir(parents=True)

    def demo(self, *extra: str) -> str:
        with self.assertRaises(SystemExit) as stop:
            main(["--config", str(self.config), "demo", "--recipe", str(RECIPE), "--recording", str(self.recording), *extra])
        self.assertTrue(self.earlier.exists())
        return str(stop.exception)

    def test_record_and_replay_together_are_refused(self):
        self.assertIn("choose --record or --replay, not both", self.demo("--record", "--replay"))

    def test_replay_without_a_recording_is_refused(self):
        self.assertIn(f"no recording in {self.recording}", self.demo("--replay"))

    def test_replay_of_a_recording_for_another_recipe_or_commit_is_refused(self):
        commit = load_recipe(RECIPE).commit
        for recipe, at in (("express", commit), ("flaskr", "0" * 40)):
            (self.recording / "meta.json").write_text(json.dumps({"recipe": recipe, "commit": at}))
            self.assertIn(f"was made for {recipe} at {at[:12]}, not flaskr at {commit[:12]}", self.demo("--replay"))

    def test_a_live_demo_needs_a_model(self):
        self.assertIn("a live demo needs --model", self.demo())


class ValidateRepeatsAKilledRun(unittest.TestCase):
    """A re-check whose run hung says nothing about the task: it is repeated once, as in generation."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.config = self.tmp / "factory.toml"
        self.config.write_text(f'[factory]\nworkspace_dir = "{self.tmp / "workspace"}"\n')

    def validate(self, *reports: ValidationReport) -> tuple[int, mock.Mock, mock.Mock]:
        with mock.patch("task_factory.cli._environment", return_value=(None, None, "img", None)), \
                mock.patch("task_factory.cli.read_package"), \
                mock.patch("task_factory.cli.validate_in_container", side_effect=list(reports)) as check, \
                mock.patch("task_factory.cli.write_evidence") as write:
            code = main(["--config", str(self.config), "validate", str(self.tmp), "--recipe", str(RECIPE)])
        return code, check, write

    @staticmethod
    def report(reference: StateResult) -> ValidationReport:
        P, F = StateOutcome.PASS, StateOutcome.FAIL
        return ValidationReport("t", "c", [StateResult("baseline", P, P, 0, 1.0), reference,
                                           StateResult("feature_removed", F, F, 1, 1.0)][:3 if reference.ok else 2])

    def test_a_killed_run_is_repeated_once_and_noted_in_the_evidence(self):
        P, E = StateOutcome.PASS, StateOutcome.ERROR
        hung, fine = StateResult("reference_applied", P, E, None, 903.0), StateResult("reference_applied", P, P, 0, 9.0)
        code, check, write = self.validate(self.report(hung), self.report(fine))
        self.assertEqual((code, check.call_count), (0, 2))
        evidence = write.call_args[0][0]
        self.assertTrue(evidence.valid)
        self.assertEqual(evidence.environment["check_repeated"],
                         "the reference_applied run was killed or timed out after 903 s")

    def test_a_run_killed_twice_fails_and_a_refusal_is_not_repeated(self):
        P, E = StateOutcome.PASS, StateOutcome.ERROR
        hung = StateResult("reference_applied", P, E, None, 903.0)
        self.assertEqual(self.validate(self.report(hung), self.report(hung))[0], 1)
        refused = StateResult("reference_applied", P, E, None, 0.0)  # a guardrail: nothing ran
        code, check, _ = self.validate(self.report(refused))
        self.assertEqual((code, check.call_count), (1, 1))


if __name__ == "__main__":
    unittest.main()
