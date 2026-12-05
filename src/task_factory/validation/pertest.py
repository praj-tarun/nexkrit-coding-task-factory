"""The three-state check, graded per test and run inside containers.

| # | State             | Applied          | Run                    | What it establishes                       |
|---|-------------------|------------------|------------------------|-------------------------------------------|
| 1 | baseline          | nothing          | whole suite, N times   | which existing tests pass reliably        |
| 2 | reference_applied | solution + tests | new tests, whole suite | new tests pass, existing ones still pass  |
| 3 | feature_removed   | tests only       | new tests, N times     | new tests fail without the feature        |
| 4 | stub_applied      | tests + stub     | new tests              | they fail on behaviour, not missing names |

A test is identified as "classname::name". The verdict is built from these result sets:

- fail-to-pass: new tests that pass in state 2, fail or raise in every run of state 3, and do not
  pass against the stub (state 4, see stub.py). A test that is skipped in state 3 does not count: it
  could never fail. One that passes in some runs of state 3 is unstable and does not count either.
- regressions: tests that passed in every baseline run and do not pass in state 2.
- when the tests diff changes anything other than brand-new test files, the suite also runs
  with the solution alone, so that an edited test or fixture cannot hide a regression.

State 2 is the control for state 3: both run the same command in the same image, so a
failure in state 3 comes from the missing feature. A run that says nothing about the tests
(time-out, killed process, container error, no report where one is required) is an ERROR,
never a FAIL.
"""

from __future__ import annotations

import json
import re
import shutil
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path

from ..models import StateOutcome, StateResult, TaskPackage, ValidationReport
from ..repo import diff
from ..repo.git import CmdResult, apply_diff, run
from ..repo.loader import fresh_copy
from ..results.junit import TestOutcome, read_reports, summarise
from ..sandbox.container import ENV_ERROR_CODES, Sandbox
from ..sandbox.recipe import Recipe
from .guardrails import gitlink_problems, package_problems
from .stub import stub_files

LOG_TAIL_CHARS = 4000
Results = dict[str, TestOutcome]


# -- pure grading ------------------------------------------------------------------------------


@dataclass
class Grading:
    # The lists that together hold every new test that passes with the reference (each is in exactly one),
    # and the lists of new tests that fail with the reference: what a repair round may work on.
    NEW_TEST_KEYS = ("fail_to_pass", "new_passing_without_feature", "new_skipped_without_feature",
                     "new_flaky_without_feature", "passes_against_stub")
    REFERENCE_FAILURE_KEYS = ("new_not_passing", "new_not_passing_in_suite")

    fail_to_pass: list[str] = field(default_factory=list)
    # How each fail-to-pass test failed without the feature: "failed" (an assertion), "error" (it
    # raised), "missing" (its file could not be collected) or "build" (the tests did not compile).
    fail_kinds: dict[str, int] = field(default_factory=dict)
    new_passing_without_feature: list[str] = field(default_factory=list)
    new_skipped_without_feature: list[str] = field(default_factory=list)
    new_not_passing: list[str] = field(default_factory=list)
    new_skipped_with_reference: list[str] = field(default_factory=list)
    new_not_passing_in_suite: list[str] = field(default_factory=list)
    pass_to_pass: int = 0
    # The existing tests counted in pass_to_pass, by id: what a Harbor verifier checks for regressions.
    pass_to_pass_tests: list[str] = field(default_factory=list)
    regressions: list[str] = field(default_factory=list)
    # Existing tests that stop passing with the solution alone. None: that run was not needed.
    regressions_solution_only: list[str] | None = None
    # Existing tests that failed in one suite run with the reference and passed when the suite was
    # run again: unstable tests, not regressions. Kept on the record.
    regressions_not_confirmed: list[str] = field(default_factory=list)
    baseline_not_passing: list[str] = field(default_factory=list)
    baseline_flaky: list[str] = field(default_factory=list)
    # New tests that failed in some runs without the feature and passed in others: not fail-to-pass.
    new_flaky_without_feature: list[str] = field(default_factory=list)
    removed_runs: int = 1
    # Tests that fail without the feature but pass against a stub that only defines the new names: they
    # check that the names exist, not what they do. Not fail-to-pass. None: the stub control did not run.
    passes_against_stub: list[str] | None = None

    @property
    def problems(self) -> list[str]:
        out = []
        if not self.fail_to_pass:
            out.append("no new test fails on behaviour without the feature: every one that fails passes against "
                       "a stub that only defines the new names" if self.passes_against_stub
                       else "no new test fails without the feature")
        if self.new_skipped_without_feature:
            out.append(f"{len(self.new_skipped_without_feature)} new test(s) are skipped without the feature, "
                       "so they can never fail")
        if self.new_not_passing:
            out.append(f"{len(self.new_not_passing)} new test(s) do not pass with the reference solution")
        if self.new_skipped_with_reference:
            out.append(f"{len(self.new_skipped_with_reference)} new test(s) are skipped with the reference solution, "
                       "so they check nothing")
        if self.new_not_passing_in_suite:
            out.append(f"{len(self.new_not_passing_in_suite)} new test(s) pass alone but not in the whole suite")
        if self.regressions:
            out.append(f"{len(self.regressions)} existing test(s) stop passing")
        if self.regressions_solution_only:
            out.append(f"{len(self.regressions_solution_only)} existing test(s) stop passing with the solution "
                       "alone; the tests diff changes them or their fixtures")
        return out

    @property
    def warnings(self) -> list[str]:
        """Weaknesses that do not reject the task on their own but belong on its record."""
        out = []
        if self.fail_to_pass and not self.fail_kinds.get("failed") and self.passes_against_stub is None:
            out.append("no fail-to-pass test fails on an assertion; a stub that only defines the missing names "
                       "might pass them (needs the stub check)")
        if self.fail_to_pass and self.passes_against_stub:
            out.append(f"{len(self.passes_against_stub)} new test(s) pass against a stub that only defines the new "
                       "names; they are not counted as fail-to-pass")
        if self.new_flaky_without_feature:
            out.append(f"{len(self.new_flaky_without_feature)} new test(s) passed in some runs without the feature "
                       "and failed in others; they are not counted as fail-to-pass")
        new_total = (len(self.fail_to_pass) + len(self.new_passing_without_feature)
                     + len(self.new_skipped_without_feature) + len(self.new_flaky_without_feature)
                     + len(self.passes_against_stub or []))
        if self.fail_to_pass and len(self.fail_to_pass) * 2 < new_total:
            out.append(f"only {len(self.fail_to_pass)} of {new_total} new tests depend on the feature")
        return out

    @property
    def ok(self) -> bool:
        return not self.problems

    def to_dict(self) -> dict:
        return {**asdict(self), "ok": self.ok, "problems": self.problems, "warnings": self.warnings}


def _passed(results: Results) -> set[str]:
    return {t for t, o in results.items() if o == TestOutcome.PASSED}


def stable_and_ever(runs: list[Results]) -> tuple[set[str], set[str]]:
    """(tests that passed in every run, tests that passed in at least one). Outcomes may be stored strings."""
    passed = [_passed(r) for r in runs]
    return set.intersection(*passed), set.union(*passed)


def grade(baseline_runs: list[Results], reference_full: Results, reference_new: Results,
          removed_new: Results, solution_only: Results | None = None, absent_kind: str = "missing",
          reference_rerun: Results | None = None, removed_reruns: list[Results] | None = None,
          stub_new: Results | None = None) -> Grading:
    """Compare the result sets of the three states. Pure: no I/O.

    `absent_kind` names why a new test has no result without the feature: "missing" (not
    collected) or "build" (the tests did not compile).
    `reference_rerun` is a second whole-suite run with the reference. An existing test counts as
    a regression only if it fails in both; a new test must pass in both.
    `removed_reruns` are further runs of the new tests without the feature: a fail-to-pass test must
    fail in every one. `stub_new` is the run of the new tests against the stub: a fail-to-pass test that
    passes there checks only that the new names exist.
    """
    if not baseline_runs:
        raise ValueError("at least one baseline run is required")
    stable, ever_passed = stable_and_ever(baseline_runs)
    seen = set().union(*[set(r) for r in baseline_runs])

    g = Grading(removed_runs=1 + len(removed_reruns or []), passes_against_stub=[] if stub_new is not None else None)
    g.baseline_flaky = sorted(ever_passed - stable)
    g.baseline_not_passing = sorted(
        t for t in seen - ever_passed if any(r.get(t) in (TestOutcome.FAILED, TestOutcome.ERROR) for r in baseline_runs))

    first = _passed(reference_full)
    again = _passed(reference_rerun) if reference_rerun is not None else first
    still, every_time = first | again, first & again
    for test, outcome in sorted(reference_new.items()):
        if outcome is TestOutcome.SKIPPED:
            g.new_skipped_with_reference.append(test)
            continue
        if outcome is not TestOutcome.PASSED:
            g.new_not_passing.append(test)
            continue
        if test not in every_time:
            g.new_not_passing_in_suite.append(test)
        without = removed_new.get(test)
        later = [r.get(test) for r in removed_reruns or []]
        if without is TestOutcome.PASSED and all(o is TestOutcome.PASSED for o in later):
            g.new_passing_without_feature.append(test)
        elif without is TestOutcome.SKIPPED:
            g.new_skipped_without_feature.append(test)
        elif TestOutcome.PASSED in [without, *later]:
            g.new_flaky_without_feature.append(test)
        elif stub_new is not None and stub_new.get(test) is TestOutcome.PASSED:
            g.passes_against_stub.append(test)
        else:
            g.fail_to_pass.append(test)
            kind = without.value if without else absent_kind
            g.fail_kinds[kind] = g.fail_kinds.get(kind, 0) + 1

    g.regressions = sorted(stable - still)
    g.regressions_not_confirmed = sorted((stable & still) - every_time)
    g.pass_to_pass_tests = sorted(stable & still)
    g.pass_to_pass = len(g.pass_to_pass_tests)
    if solution_only is not None:
        g.regressions_solution_only = sorted(stable - _passed(solution_only))
    return g


# -- running the states ------------------------------------------------------------------------

files_in_diff = diff.files  # every path a diff touches, deleted files and rename sources included


def runnable_tests(recipe: Recipe, diff_text: str) -> list[str]:
    """The files in a tests diff that this repository's test runner can be pointed at."""
    return [path for path in diff.targets(diff_text) if recipe.is_runnable_test(path)]


def read_files(work: Path, paths) -> dict[str, str | None]:
    """path -> content in a working copy; None where there is no such file."""
    return {path: (work / path).read_text() if (work / path).is_file() else None for path in paths}


@dataclass
class Run:
    result: CmdResult
    tests: Results | None  # None when no report was produced
    messages: dict[str, str] = field(default_factory=dict)  # test id -> first line of its failure message

    @property
    def errored(self) -> bool:
        return self.result.exit_code is None or self.result.exit_code in ENV_ERROR_CODES


def run_tests(sandbox: Sandbox, recipe: Recipe, image: str, workdir: Path, command: str,
              env: dict[str, str] | None = None) -> Run:
    """Run one test command in a container and read the reports it wrote."""
    # Old reports are removed inside the container. Deleting them from the host and writing the
    # same path again from the container fails on some shared-folder mounts (seen with virtiofs).
    clean = "rm -f " + " ".join(recipe.junit)
    result = sandbox.run(image, workdir, f"{clean}; {command}", recipe.timeout_s, {**recipe.env, **(env or {})})
    reports = sorted(p for pattern in recipe.junit for p in workdir.glob(pattern))
    tests, messages = read_reports(reports) if reports else (None, {})
    return Run(result, tests, messages)


def _prepare(base: Path, commit: str, workspace: Path, label: str, diffs: list[str]) -> tuple[Path, CmdResult | None]:
    work = fresh_copy(base, commit, workspace, label)
    for diff in diffs:
        res = apply_diff(work, diff)
        if res.exit_code != 0:
            return work, res
    return work, None


def _baseline_cache(workspace: Path, recipe: Recipe) -> Path:
    safe = re.sub(r"[^A-Za-z0-9_.-]", "_", recipe.image_tag)
    return workspace.resolve() / "baselines" / f"{safe}.json"


def baseline(sandbox: Sandbox, recipe: Recipe, image: str, base: Path, workspace: Path,
             runs: int = 2, refresh: bool = False) -> dict:
    """Run the untouched suite `runs` times, or load the result stored for this exact image.

    The returned dict has "reused": True when it came from the store.
    """
    cache = _baseline_cache(workspace, recipe)
    image_id = sandbox.image_id(image)
    if cache.exists() and not refresh:
        stored = json.loads(cache.read_text())
        same = stored.get("image_id") == image_id and stored["command"] == recipe.test_command
        usable = all(r["counts"]["passed"] > 0 for r in stored["runs"])
        if same and usable and len(stored["runs"]) >= runs:
            return {**stored, "reused": True}
    out = {"image": image, "image_id": image_id, "commit": recipe.commit, "command": recipe.test_command,
           "recorded_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "runs": []}
    for i in range(runs):
        # A run that was killed or timed out says nothing about the suite (django-oscar's hangs now and then):
        # repeat it once, as the check does for the other states.
        for tries_left in (1, 0):
            work, _ = _prepare(base, recipe.commit, workspace, f"{recipe.name}-baseline{i + 1}", [])
            try:
                run_ = run_tests(sandbox, recipe, image, work, recipe.test_command)
            finally:
                shutil.rmtree(work, ignore_errors=True)
            if not run_.errored or not tries_left:
                break
            out.setdefault("repeated_runs", []).append(i + 1)
        # An empty or all-failing baseline means the environment is broken, not that the suite is.
        if run_.errored or run_.tests is None or TestOutcome.PASSED not in run_.tests.values():
            raise RuntimeError(f"baseline run {i + 1} for {recipe.name} produced no passing test "
                               f"(exit {run_.result.exit_code}):\n{run_.result.output[-LOG_TAIL_CHARS:]}")
        out["runs"].append({"exit_code": run_.result.exit_code, "duration_s": round(run_.result.duration_s, 1),
                            "counts": summarise(run_.tests),
                            "tests": {t: o.value for t, o in sorted(run_.tests.items())}})
    cache.parent.mkdir(parents=True, exist_ok=True)
    cache.write_text(json.dumps(out, indent=1))
    return {**out, "reused": False}


def _baseline_summary(runs: list[Results]) -> str:
    """Why a baseline counts as passed although its last run may have failures: only stable tests are used."""
    stable, ever = stable_and_ever(runs)
    never = set().union(*[set(r) for r in runs]) - ever
    return (f"{len(stable)} tests pass in every run and form the regression set; {len(ever - stable)} pass in "
            f"some runs only and {len(never)} in none (both left out). Exit code and counts are those of the last run.")


def masking_files(base: Path, commit: str, tests_diff: str, recipe: Recipe) -> list[str]:
    """Files in a tests diff that could hide a regression: anything that existed before, and
    anything that is not a plain new test file (a new conftest.py, a fixture, a data file)."""
    new_tests = set(runnable_tests(recipe, tests_diff))
    out = []
    for path in files_in_diff(tests_diff):
        existed = run(["git", "cat-file", "-e", f"{commit}:{path}"], cwd=base).exit_code == 0
        if existed or path not in new_tests:
            out.append(path)
    return out


def _state(name: str, expected: StateOutcome, actual: StateOutcome, runs: list[Run], note: str = "") -> StateResult:
    last = runs[-1].result if runs else None
    merged: Results = {}
    for r in runs:
        merged.update(r.tests or {})
    log = "\n".join(r.result.output for r in runs)
    return StateResult(name, expected, actual, last.exit_code if last else None,
                       round(sum(r.result.duration_s for r in runs), 2),
                       (note + "\n" + log if note else log)[-LOG_TAIL_CHARS:],
                       summarise(merged) if merged else None)


def _stub_run(pkg: TaskPackage, recipe: Recipe, sandbox: Sandbox, image: str, command: str,
              prepare) -> tuple[Run | None, str]:
    """Run the new tests against the stub (stub.py). (run, "") or (None, why it did not run)."""
    work, bad = prepare("stub", [pkg.tests_diff])
    if bad is not None:
        return None, "the tests diff did not apply for the stub"
    paths = files_in_diff(pkg.solution_diff)
    before = read_files(work, paths)
    if apply_diff(work, pkg.solution_diff).exit_code != 0:
        return None, "the solution diff did not apply for the stub"
    files, why = stub_files(before, read_files(work, paths))
    if why:
        return None, why
    for path, text in files.items():
        target = work / path
        if text is None:
            target.unlink(missing_ok=True)
        else:
            target.write_text(text)
    return run_tests(sandbox, recipe, image, work, command), ""


def killed_state(report: ValidationReport) -> StateResult | None:
    """The first state whose run was killed or timed out. Such a run says nothing about the task (some suites hang
    now and then), so the check is repeated once. A refusal before anything ran took no time and is not counted."""
    return next((s for s in report.states if s.actual is StateOutcome.ERROR and s.duration_s > 0 and
                 (s.exit_code is None or s.exit_code in ENV_ERROR_CODES)), None)


def validate_in_container(pkg: TaskPackage, recipe: Recipe, sandbox: Sandbox, image: str, base: Path,
                          workspace: Path, baseline_runs: int = 2, keep_workdirs: bool = False,
                          removed_runs: int = 3, stub_control: bool = True, guardrails: bool = True) -> ValidationReport:
    """Run the states for one package and grade them per test.

    `removed_runs`: how many times the new tests run without the feature. `stub_control`: run them against
    the stub as well, where one can be built (Python). `guardrails`: refuse a leaked or trivial reference
    (guardrails.py); only the checker's own tests turn it off, to run deliberately tiny references."""
    commit, task = pkg.repo.commit, pkg.spec.task_id
    env = {"image": image, "image_id": sandbox.image_id(image), "base_image": recipe.image, "network": "none",
           "suite_command": recipe.test_command}
    report = ValidationReport(task, commit, [], None, env)
    P, F, E = StateOutcome.PASS, StateOutcome.FAIL, StateOutcome.ERROR

    def stop(name: str, expected: StateOutcome, note: str, res: CmdResult | None = None) -> ValidationReport:
        report.states.append(StateResult(name, expected, E, res.exit_code if res else None,
                                         res.duration_s if res else 0.0, note[-LOG_TAIL_CHARS:]))
        return report

    if commit != recipe.commit:
        return stop("baseline", P, f"package is for commit {commit}, the environment for {recipe.commit}")
    if not pkg.solution_diff.strip() or not pkg.tests_diff.strip():
        return stop("reference_applied", P, "the package has an empty solution diff or an empty tests diff")
    if recipe.test_paths:
        stray = [f for f in files_in_diff(pkg.solution_diff) if recipe.is_test_path(f)]
        if stray:
            return stop("reference_applied", P, "the solution diff changes test files: " + ", ".join(stray))
        stray = [f for f in files_in_diff(pkg.solution_diff) if recipe.is_protected(f)]
        if stray:  # a conftest.py or runner setting in the solution could make any test pass
            return stop("reference_applied", P, "the solution diff changes test-runner files: " + ", ".join(stray))
        stray = [f for f in files_in_diff(pkg.tests_diff) if not recipe.is_test_path(f)]
        if stray:
            return stop("reference_applied", P, "the tests diff changes files outside the test folders: " + ", ".join(stray))
    problems = (package_problems(pkg.spec.instruction, pkg.solution_diff, pkg.tests_diff) if guardrails
                else gitlink_problems(pkg.solution_diff, pkg.tests_diff))
    if problems:
        return stop("reference_applied", P, "; ".join(problems))
    targets = runnable_tests(recipe, pkg.tests_diff)
    if not targets:
        return stop("reference_applied", P, "the tests diff contains no test file the runner can be pointed at")
    new_command = recipe.targeted(targets)
    env["new_tests_command"] = new_command

    # State 1: baseline (stored per environment image).
    try:
        stored = baseline(sandbox, recipe, image, base, workspace, baseline_runs)
    except RuntimeError as exc:
        return stop("baseline", P, str(exc))
    base_runs = [{t: TestOutcome(o) for t, o in r["tests"].items()} for r in stored["runs"]]
    report.states.append(StateResult(
        "baseline", P, P, stored["runs"][-1]["exit_code"], sum(r["duration_s"] for r in stored["runs"]),
        f"{len(base_runs)} run(s) of the untouched suite, recorded {stored.get('recorded_at', 'earlier')} for this "
        f"image; {'stored result reused' if stored['reused'] else 'run now'}. {_baseline_summary(base_runs)}",
        stored["runs"][-1]["counts"]))
    env["baseline_reused"] = stored["reused"]

    workdirs: list[Path] = []

    def prepare(label: str, diffs: list[str]) -> tuple[Path, CmdResult | None]:
        work, bad = _prepare(base, commit, workspace, f"{task}-{label}", diffs)
        workdirs.append(work)
        return work, bad

    try:
        # State 2: reference solution and tests applied.
        work, bad = prepare("reference", [pkg.solution_diff, pkg.tests_diff])
        if bad is not None:
            return stop("reference_applied", P, f"[patch failed]\n{bad.output}", bad)
        ref_new = run_tests(sandbox, recipe, image, work, new_command)
        ref_full = run_tests(sandbox, recipe, image, work, recipe.test_command)
        ref_runs = [ref_new, ref_full]

        # State 2, solution alone: only when the tests diff could hide a regression.
        masking = masking_files(base, commit, pkg.tests_diff, recipe)
        env["solution_only_suite_run"] = bool(masking)
        env["tests_diff_changes_beyond_new_tests"] = masking
        solution_only = None
        if masking:
            work, bad = prepare("solution-only", [pkg.solution_diff])
            if bad is not None:
                return stop("reference_applied", P, f"[patch failed]\n{bad.output}", bad)
            solution_only = run_tests(sandbox, recipe, image, work, recipe.test_command)
            ref_runs.append(solution_only)
        if any(r.errored or r.tests is None for r in ref_runs):
            report.states.append(_state("reference_applied", P, E, ref_runs, "[a run produced no test results]"))
            return report

        # State 3: tests only.
        work, bad = prepare("removed", [pkg.tests_diff])
        if bad is not None:
            return stop("feature_removed", F, f"[patch failed]\n{bad.output}", bad)
        removed = run_tests(sandbox, recipe, image, work, new_command)
        absent_kind = "missing"
        if removed.tests is None and not removed.errored:
            pattern = recipe.build_failure_pattern
            if pattern and re.search(pattern, removed.result.output):
                absent_kind = "build"  # the new tests do not compile without the feature
        removed_error = removed.errored or (removed.tests is None and absent_kind != "build")
        removed_all = [removed]
        if not removed_error and absent_kind != "build":  # a compile failure is the same every time
            for _ in range(removed_runs - 1):
                again = run_tests(sandbox, recipe, image, work, new_command)
                removed_all.append(again)
                if again.errored or again.tests is None:
                    removed_error = True
                    break
        env["feature_removed_runs"] = len(removed_all)

        # State 4: the tests against a stub that defines the new names and does nothing.
        stub_run: Run | None = None
        env["stub_control"] = "off"
        if stub_control and not removed_error:
            stub_run, why = _stub_run(pkg, recipe, sandbox, image, new_command, prepare)
            env["stub_control"] = why or "ran"

        def graded(rerun: Run | None = None) -> Grading:
            return grade(base_runs, ref_full.tests, ref_new.tests, removed.tests or {},
                         solution_only.tests if solution_only else None, absent_kind,
                         rerun.tests if rerun else None, [r.tests or {} for r in removed_all[1:]],
                         (stub_run.tests or {}) if stub_run and not stub_run.errored else None)

        g = graded()
        env["suite_rerun_to_confirm_regressions"] = False
        if g.regressions:
            # Suites with unstable tests show false regressions. Run it once more: a real one fails twice.
            rerun = run_tests(sandbox, recipe, image, workdirs[0], recipe.test_command)
            ref_runs.append(rerun)
            if rerun.errored or rerun.tests is None:
                report.states.append(_state("reference_applied", P, E, ref_runs, "[the confirming run produced no test results]"))
                return report
            env["suite_rerun_to_confirm_regressions"] = True
            g = graded(rerun)
        ref_ok = not (g.new_not_passing or g.new_not_passing_in_suite or g.regressions or g.regressions_solution_only)
        report.states.append(_state("reference_applied", P, P if ref_ok else F, ref_runs))
        if removed_error:
            report.states.append(_state("feature_removed", F, E, removed_all, "[no test results without the feature]"))
            return report  # no grading: an unreadable run proves nothing
        removed_ok = bool(g.fail_to_pass or g.passes_against_stub) and not g.new_skipped_without_feature
        report.states.append(_state("feature_removed", F, F if removed_ok else P, removed_all))
        if stub_run is not None:
            if stub_run.errored:
                report.states.append(_state("stub_applied", F, E, [stub_run], "[the run against the stub said nothing]"))
            else:
                report.states.append(_state("stub_applied", F, F if g.fail_to_pass else P, [stub_run]))
        report.grading = g.to_dict()
        return report
    finally:
        if not keep_workdirs:
            for w in workdirs:
                shutil.rmtree(w, ignore_errors=True)
