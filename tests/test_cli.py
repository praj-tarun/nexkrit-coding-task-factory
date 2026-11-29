"""`task-factory demo` refuses a bad request before it builds anything: no docker, no network, no key."""

from __future__ import annotations

import json
import shutil
import tempfile
import unittest
from pathlib import Path

from task_factory.cli import main
from task_factory.sandbox.recipe import load_recipe

RECIPE = Path(__file__).resolve().parent.parent / "recipes" / "flaskr.toml"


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


if __name__ == "__main__":
    unittest.main()
