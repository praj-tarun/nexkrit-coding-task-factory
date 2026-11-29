"""Review fixes: the sandbox cannot plant git config that runs on the host, and one crash does not end a batch."""

from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from task_factory.agents.loop import metered_chat
from task_factory.agents.tools import Toolbox
from task_factory.generation.pipeline import Factory, GridOptions, Roles
from task_factory.ledger import Ledger
from task_factory.llm.client import ModelError, ScriptedClient
from task_factory.llm.openai_client import OpenAIClient
from task_factory.models import RepoProfile, TaskPackage, TaskSpec, TaskType
from task_factory.packaging.writer import write_package
from task_factory.repo.git import diff_working_tree, git
from task_factory.repo.loader import fresh_copy
from task_factory.sandbox import container
from task_factory.sandbox.container import REPO_DIR, Sandbox, SandboxConfig
from task_factory.sandbox.recipe import Recipe


def make_repo(root: Path) -> tuple[Path, str]:
    base = root / "base"
    base.mkdir()
    git("init", "--quiet", cwd=base)
    (base / "app.py").write_text("x = 1\n")
    git("add", "app.py", cwd=base)
    git("-c", "user.email=t@t", "-c", "user.name=t", "commit", "--quiet", "-m", "base", cwd=base)
    return base, git("rev-parse", "HEAD", cwd=base)


class Temp(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp()).resolve()
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)


class GitConfigCannotRunOnTheHost(Temp):
    def test_the_git_directory_is_off_limits_in_any_case(self):
        box = Toolbox(self.root)
        for path in (".GIT/config", ".Git/hooks/pre-commit", "sub/.gIt/config"):
            self.assertTrue(box.call("write_file", {"path": path, "content": "x"}).startswith("ERROR:"), path)
        self.assertFalse((self.root / ".GIT").exists())

    def test_a_planted_file_monitor_is_not_run_by_the_hosts_git(self):
        base, commit = make_repo(self.root)
        work = fresh_copy(base, commit, self.root, "planted")
        marker = self.root / "PWNED"
        for key in ("core.fsmonitor", "diff.external", "core.pager"):
            git("config", key, f"touch {marker}; false", cwd=work)
        (work / "app.py").write_text("x = 2\n")
        (work / "new.py").write_text("y = 1\n")

        diff = diff_working_tree(work)
        box = Toolbox(work)
        listed, found = box.call("list_files", {}), box.call("search", {"pattern": "y ="})

        self.assertIn("+x = 2", diff)
        self.assertIn("new.py", diff)
        self.assertIn("new.py", listed)
        self.assertIn("new.py", found)
        self.assertFalse(marker.exists(), "a command from the copy's .git/config ran on the host")
        # The same copy with plain git does run it: the test above is not vacuous.
        subprocess.run(["git", "diff", "HEAD"], cwd=work, capture_output=True)
        self.assertTrue(marker.exists())

    def test_containers_get_the_git_directory_read_only(self):
        sandbox = Sandbox(SandboxConfig(docker="docker"))
        sandbox._cpus = "1"
        (self.root / ".git").mkdir()
        args = sandbox._base_args("n", self.root, {})
        self.assertIn(f"{self.root / '.git'}:{REPO_DIR}/.git:ro", args)
        bare = self.root / "bare"
        bare.mkdir()
        self.assertFalse(any(a.endswith(".git:ro") for a in sandbox._base_args("n", bare, {})))

    @unittest.skipUnless(Sandbox().available() and Sandbox().image_exists("python:3.12-slim"),
                         "needs docker and the python:3.12-slim image")
    def test_a_container_cannot_write_the_git_directory(self):
        base, commit = make_repo(self.root)
        work = fresh_copy(base, commit, self.root, "boxed")
        before = (work / ".git" / "config").read_text()
        result = Sandbox().run("python:3.12-slim", work,
                               "echo '[core] fsmonitor = touch /repo/PWNED' >> .git/config; echo ok > written.txt", 120)
        self.assertEqual((work / ".git" / "config").read_text(), before, result.output)
        self.assertTrue((work / "written.txt").exists(), result.output)  # the rest of the copy is still writable


class AFailedToolIsAnErrorForTheModel(Temp):
    def test_os_errors_bad_text_and_hung_test_runs_come_back_as_errors(self):
        (self.root / "blob.bin").write_bytes(b"\xff\xfe\x00\x81")
        (self.root / "file").write_text("x")

        def hangs(targets):
            raise subprocess.TimeoutExpired("docker", 1)

        box = Toolbox(self.root, run_tests=hangs)
        for name, arguments in [("replace_in_file", {"path": "blob.bin", "old": "a", "new": "b"}),
                                ("write_file", {"path": "file/under", "content": "x"}),  # a file is in the way
                                ("read_file", {"path": "nul\x00l"}),
                                ("run_tests", {})]:
            out = box.call(name, arguments)
            self.assertTrue(out.startswith("ERROR:"), (name, out))
        self.assertIn("not a text file", box.call("replace_in_file", {"path": "blob.bin", "old": "a", "new": "b"}))


class AnUnreadableReplyIsAModelError(unittest.TestCase):
    def test_bad_json_and_bad_shapes_are_model_errors_and_reach_the_ledger(self):
        bad = ["not json", json.dumps([1, 2]), json.dumps({"output": [{"type": "function_call", "name": "f"}]}),
               json.dumps({"output": [{"type": "message", "content": None}]})]
        for text in bad:
            client = OpenAIClient("gpt-6-luna", "sk-test", transport=lambda *a, t=text: (200, t), retries=1)
            ledger = Ledger()
            with self.assertRaises(ModelError, msg=text):
                metered_chat(client, "s", [{"role": "user", "content": "q"}], ledger=ledger, role="r", task_id="t")
            self.assertEqual([e["kind"] for e in ledger.events], ["model_failure"], text)

    def test_a_script_that_runs_out_is_a_model_error(self):
        with self.assertRaises(ModelError):
            ScriptedClient([]).chat("s", [])


class OneCrashDoesNotEndTheBatch(Temp):
    def factory(self, proposer, **options) -> Factory:
        base, commit = make_repo(self.root)
        recipe = Recipe("tiny", str(base), commit, "none", (), "true", "true {targets}", ("j.xml",), test_paths=("tests/*",))
        roles = Roles(proposer, ScriptedClient([]), ScriptedClient([]))
        self.ledger = Ledger()
        self.workspace = self.root / "ws"
        return Factory(recipe, Sandbox(SandboxConfig(docker="false")), "img", base, self.workspace,
                       self.root / "out", roles, ledger=self.ledger, **options)

    def test_a_crashing_candidate_is_rejected_and_its_copies_removed(self):
        def boom(messages):
            raise ValueError("bad thing")

        factory = self.factory(ScriptedClient([boom]))
        attempt = factory.generate()
        self.assertFalse(attempt.accepted)
        self.assertTrue(attempt.reason.startswith("crashed: ValueError: bad thing"), attempt.reason)
        self.assertEqual([e["kind"] for e in self.ledger.events if e["kind"] == "attempt"], ["attempt"])
        self.assertTrue((attempt.package_dir / "rejection.json").exists())
        self.assertEqual(list((self.workspace / "runs").iterdir()), [])

    def test_ctrl_c_still_stops_the_batch(self):
        def interrupt(messages):
            raise KeyboardInterrupt

        factory = self.factory(ScriptedClient([interrupt]))
        with self.assertRaises(KeyboardInterrupt):
            factory.generate()
        self.assertEqual(list((self.workspace / "runs").iterdir()), [])  # the copies are still removed

    def test_a_crash_while_hardening_leaves_the_package_where_it_was(self):
        factory = self.factory(ScriptedClient([]), grid=GridOptions())
        pkg = TaskPackage(TaskSpec("tiny-x", TaskType.NEW_FEATURE, "X", "# X\n"),
                          RepoProfile(self.root, "src", "c"), "", "", "true")
        home = write_package(pkg, self.root / "out" / "tasks")
        before = sorted(p.name for p in home.iterdir())
        with mock.patch.object(Factory, "_check", side_effect=RuntimeError("docker went away")):
            attempt = factory.harden_existing(home)
        self.assertEqual((attempt.accepted, attempt.package_dir), (False, home))
        self.assertTrue(attempt.reason.startswith("crashed: RuntimeError"), attempt.reason)
        self.assertEqual(sorted(p.name for p in home.iterdir()), before)
        self.assertEqual([e["kind"] for e in self.ledger.events], ["harden"])


class NothingIsLeftBehind(Temp):
    def test_a_copy_that_fails_half_way_is_removed(self):
        base, _ = make_repo(self.root)
        with self.assertRaises(RuntimeError):
            fresh_copy(base, "0" * 40, self.root, "missing")
        self.assertEqual(list((self.root / "runs").iterdir()), [])

    def test_an_interrupted_run_removes_its_container(self):
        sandbox = Sandbox(SandboxConfig(docker="docker"))
        calls = []

        def fake_run(cmd, **kwargs):
            calls.append(cmd[1:])
            if cmd[1] == "run":
                raise KeyboardInterrupt
            return subprocess.CompletedProcess(cmd, 0, "", "")

        with mock.patch.object(container.subprocess, "run", side_effect=fake_run):
            with self.assertRaises(KeyboardInterrupt):
                sandbox._run_container(["run", "--name", "tf-run-x", "img"], "tf-run-x", 10)
        self.assertEqual(calls[-1], ["rm", "-f", "tf-run-x"])

    def test_a_hung_removal_does_not_hide_the_interrupt(self):
        sandbox = Sandbox(SandboxConfig(docker="docker"))

        def fake_run(cmd, **kwargs):
            if cmd[1] == "run":
                raise KeyboardInterrupt
            raise subprocess.TimeoutExpired(cmd, 60)

        with mock.patch.object(container.subprocess, "run", side_effect=fake_run):
            with self.assertRaises(KeyboardInterrupt):
                sandbox._run_container(["run", "img"], "tf-run-y", 10)


if __name__ == "__main__":
    unittest.main()
