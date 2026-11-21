"""Generation pipeline: propose a feature, build the reference, write the tests, check, keep or reject.

Three roles, each an agent with its own working copy and its own permissions:

    proposer      reads the repository, writes the instruction (the only thing it may write)
    implementer   builds the reference solution from the instruction; may not write test files
    test writer   writes the tests from the instruction alone, in a copy that never held the reference

The candidate then goes through the three-state check. If the reference and the tests disagree, each side
gets a limited number of repair rounds, the implementer first. Both are held to the ticket: the implementer
may bring its code in line with the ticket and must leave the code alone where a test asks for something
the ticket does not say; the test writer may correct a test that is wrong or goes beyond the ticket, and
must keep a test that checks the ticket correctly. The test writer never works in a copy that holds the
reference. In a repair round it is given the names of its failing tests and the first line of each failure
message, with no traceback and no free text from the implementer. Every candidate ends as an accepted
package or as a rejection with a recorded reason.
"""

from __future__ import annotations

import json
import re
import shutil
import time
import uuid
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Sequence

from ..agents.loop import AgentResult, run_agent
from ..agents.tools import Toolbox
from ..ledger import Budget, Ledger
from ..llm.client import ModelClient
from ..models import TaskPackage, TaskSpec, TaskType, ValidationReport
from ..packaging.writer import write_evidence, write_package
from ..repo.analyzer import analyze_repo
from ..repo.git import apply_diff, run
from ..repo.loader import fresh_copy
from ..sandbox.container import Sandbox
from ..sandbox.recipe import Recipe
from ..validation.pertest import Run, files_in_diff, run_tests, test_files_in_diff, validate_in_container

INSTRUCTION_FILE = ".tf/instruction.md"

PROPOSER = """\
You are a product owner who knows this codebase well. Invent ONE new feature for it and write it up as a
ticket that a developer could implement and a tester could verify, each without talking to the other.

Read the code first (about 10 to 15 tool calls). Then write the ticket to `{instruction_file}` and call `finish`.

What makes a good feature here:
- It changes how existing code in `{focus}` behaves: at least one existing source file must change. A new
  stand-alone module that nothing existing calls is not acceptable.
- It is a real product rule with decisions in it (limits, ordering, eligibility, validation, edge cases),
  not a renamed label or a new constant.
- It is reachable in the product as it ships: something a user or an existing caller already does (a page,
  a URL, a command, a method that existing code calls) behaves differently. A new optional argument that
  nothing in the repository passes is not enough on its own; say in the ticket who uses it and from where.
- Every number you introduce (a limit, a length, a count) has a reason given in the ticket.
- It is not already present, and it does not alter anything the existing tests check: it is additive, or
  it is switched on by new input.
- A competent developer needs roughly 20 to 120 changed lines for it. No new third-party packages, no
  network access, no changes to build or test configuration.
- Every requirement can be observed by an automated test through a public entry point (a URL, a public
  function or method, a command), in the test set-up this repository already has. Check how the existing
  tests reach the area you pick: if they cannot see a difference there (a stubbed backend, an external
  service), pick another area.
- At least half of the requirements describe behaviour that does not exist today, so a test of it fails
  on the current code.

The ticket must use exactly this structure:

    # <short title>

    <one paragraph: what the user needs and why>

    ## Requirements
    1. <one observable rule per item; give exact values: status codes, texts, ordering, limits>
    ...

    ## Interface
    <every name a caller depends on, spelled exactly: URLs and parameters, function or method names with
    their arguments and return values, setting names, and the exact wording of any user-visible text>

    ## Out of scope
    <what the developer should not build>

Rules for the ticket:
- Include at least two requirements about edge cases (empty, invalid or boundary input).
- The developer and the tester work separately from this text alone. Anything one of them would have to
  guess (a name, a message, a status code, an ordering) must be stated.
- Where the new rule can apply together with an existing rule (two validation errors in one request, two
  discounts on one order), say which one wins or how they combine.
- Define every unit and comparison you use: what is counted, whether input is trimmed first, whether a
  comparison is case-sensitive, and on which side of a limit the boundary value falls.
- Where a requirement names a type ("a list of strings"), say whether subclasses and look-alikes count.
  Name existing functions and methods exactly instead of describing them.
- A requirement that only restates what the application already does must say so ("unchanged: ...").
- "Out of scope" must not contradict a requirement. Do not repeat requirements in the Interface section.
- Say what must happen, never how to code it. No solution code. Do not mention tests.
{avoid}
About this repository:
{hints}
"""

IMPLEMENTER = """\
You are a senior developer on this repository. Implement the feature described in the ticket below.

- Follow the ticket exactly, including every name, value and text in its Interface section. Acceptance tests
  are being written separately by someone who has only the ticket, so a detail you change will fail them.
- Make the smallest change that fully implements it, in the style of the surrounding code. No unrelated
  clean-up, no new third-party packages.
- You may not create or change test files ({test_paths}) or files that configure the test runner
  (conftest.py, pytest or build settings). Use `run_tests` on existing test files near your change to check
  you have not broken anything.
- When the work is complete call `finish` with a two-line summary.

About this repository:
{hints}
"""

TEST_WRITER = """\
You are a test engineer. Write the acceptance tests for a feature that has NOT been built yet. You have the
ticket below and the repository as it is today; you will not see the implementation.

- Read a few existing tests first and follow their conventions, helpers and fixtures.
- Put the tests in one or more NEW files under {test_paths}. Do not change any existing file.
- Cover every numbered requirement with at least one test, edge cases included. Name each test after the
  rule it checks.
- Test only through the entry points and names in the ticket's Interface section. Assert only what the
  ticket states: exact wording only where the ticket quotes it, and nothing about how the code is built.
- Do not pin down how the code under test talks to its collaborators (exact mock call arguments, argument
  style, number of internal calls) unless the ticket states it. Check results and effects instead.
- Where the ticket gives a signature, call it both by position and by keyword.
- Wherever a rule says "exactly", "only" or sets a limit, include a near miss that a looser implementation
  would let through: a value that differs by a prefix, by case or by surrounding spaces; a value one past
  the limit and one far past it; each kind of input the ticket rejects, in each container it accepts.
- Compare exact texts with equality, not with a pattern.
- The tests must fail today because the feature is missing, and for no other reason. Run them with
  `run_tests`: they must be collected, and each failure must come from the missing behaviour, not from a
  mistake in the test. Where a test needs a name that does not exist yet, import it inside the test
  function, so one missing name does not stop the whole file from loading.
- At least a few tests must fail on an assertion about behaviour, not only on a missing name.
- For each rule, think of the two or three most likely wrong implementations (limit off by one, wrong unit,
  rule applied in only one of the places it belongs, a change reported but not stored, the wrong one of two
  rules winning) and make sure a test fails for each. Where the ticket says something is saved, changed
  or left alone, assert the stored state, not only the response.
- Tests must be deterministic: no network, no sleeping, no dependence on test order or on today's date.
- Do not call `finish` while you know a test is wrong: correct it first.
- When the tests are complete call `finish` with a two-line summary.

About this repository:
{hints}
"""

REPAIR = """\
Acceptance tests were written independently, from the ticket alone, and run against your implementation.
They are now in your working copy (read-only). These did not pass:

{failures}

Run them with `run_tests` to see the details. For each failure decide who is right:
- If your implementation departs from the ticket, fix the implementation.
- If the test asks for something the ticket does not state, or contradicts the ticket, do NOT change the
  code to satisfy it. Report it in your `finish` summary on its own line starting with `UNFAIR:`.
Then call `finish`.
"""

TEST_REPAIR = """Your tests were run against an implementation that another developer built from the same ticket. You still
cannot see that implementation. These tests did not pass:

{failures}

(Each line is a test and the first line of its failure message.)

For each failure decide who is right, judging only by the ticket:
- If the test has a mistake, or asserts something the ticket does not state, correct the test in the file:
  saying so is not enough. Keep the requirement covered: do not delete a check or loosen it until it
  passes for any implementation.
- If the test checks the ticket correctly and the implementation must be wrong, leave the test as it is and
  report it in your `finish` summary on its own line starting with `IMPLEMENTATION:`.
The tests are in your working copy, which still does not contain the feature. So `run_tests` here runs them
WITHOUT the feature: every feature-dependent test fails there, and that says nothing about the other
developer's implementation. Judge the implementation only from the list above. Then call `finish`.
"""


@dataclass
class Roles:
    proposer: ModelClient
    implementer: ModelClient
    test_writer: ModelClient

    @classmethod
    def all(cls, client: ModelClient) -> "Roles":
        return cls(client, client, client)

    def models(self) -> dict[str, str]:
        return {"proposer": self.proposer.model, "implementer": self.implementer.model,
                "test_writer": self.test_writer.model}


@dataclass
class Attempt:
    attempt: str  # id used in the ledger
    accepted: bool
    stage: str  # where the candidate ended: propose, implement, write_tests, validate or accepted
    reason: str
    task_id: str = ""
    title: str = ""
    package_dir: Path | None = None
    repair_rounds: int = 0  # rounds in which the implementer revised the reference
    test_repair_rounds: int = 0  # rounds in which the test writer revised the tests
    tests_removed_in_repair: list[str] = field(default_factory=list)  # test ids that a repair round dropped
    notes: list[str] = field(default_factory=list)
    cost_usd: float = 0.0
    model_seconds: float = 0.0
    container_seconds: float = 0.0
    out_of_budget: bool = False
    report: ValidationReport | None = None
    instruction: str = ""
    package: TaskPackage | None = None

    def to_dict(self) -> dict:
        skip = ("report", "instruction", "package", "package_dir")
        d = {k: getattr(self, k) for k in self.__dataclass_fields__ if k not in skip}
        d["package_dir"] = str(self.package_dir) if self.package_dir else None
        return d


def describe_run(run_: Run, limit: int = 6000) -> str:
    """What an agent is told about a test run."""
    code = run_.result.exit_code
    lines = ["the run timed out" if code is None else f"exit code {code}"]
    if run_.tests is None:
        lines.append("no test report was written (the tests may not have been collected)")
    else:
        counts: dict[str, int] = {}
        for outcome in run_.tests.values():
            counts[outcome.value] = counts.get(outcome.value, 0) + 1
        lines.append(", ".join(f"{n} {k}" for k, n in sorted(counts.items())) or "no tests ran")
        bad = sorted(t for t, o in run_.tests.items() if o.value in ("failed", "error"))
        lines += [f"  {run_.tests[t].value}: {t}" for t in bad[:40]]
        if len(bad) > 40:
            lines.append(f"  ... and {len(bad) - 40} more")
    return "\n".join(lines) + "\n--- end of output ---\n" + run_.result.output[-limit:]


def _slug(text: str, limit: int = 48) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:limit].strip("-") or "task"


def _title(instruction: str) -> str:
    for line in instruction.splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return ""


def size_label(solution_diff: str) -> str:
    """A rough difficulty label from the size of the reference: changed lines and files. Not a measurement."""
    lines = sum(1 for line in solution_diff.splitlines()
                if line[:1] in "+-" and not line.startswith(("+++", "---")))
    files = len(files_in_diff(solution_diff))
    if lines <= 15 and files <= 1:
        return "easy"
    return "medium" if lines <= 80 and files <= 4 else "hard"


def instruction_problems(instruction: str) -> list[str]:
    """Cheap format checks on a ticket, before any money is spent building it."""
    problems = []
    if not _title(instruction):
        problems.append("no title line")
    for heading in ("## Requirements", "## Interface"):
        if heading not in instruction:
            problems.append(f"no '{heading}' section")
    if len(re.findall(r"^\s*\d+\.\s", instruction, re.MULTILINE)) < 3:
        problems.append("fewer than three numbered requirements")
    if "```" in instruction and re.search(r"```[a-z]*\n(.*\n){8,}?```", instruction):
        problems.append("contains a long code block")
    return problems


class Factory:
    """Generates candidates for one repository and checks each one."""

    def __init__(self, recipe: Recipe, sandbox: Sandbox, image: str, base: Path, workspace: Path, output_dir: Path,
                 roles: Roles, *, ledger: Ledger | None = None, budget: Budget | None = None, repairs: int = 1,
                 baseline_runs: int = 2, max_tokens: int = 12000, keep: bool = False):
        if not recipe.test_paths:
            raise ValueError(f"recipe {recipe.name} needs test_paths before tasks can be generated for it")
        self.recipe, self.sandbox, self.image, self.base = recipe, sandbox, image, base
        self.workspace, self.output_dir, self.roles = workspace.resolve(), output_dir, roles
        self.budget = budget
        self.ledger = budget.ledger if budget else (ledger or Ledger())
        self.repairs, self.baseline_runs, self.max_tokens, self.keep = repairs, baseline_runs, max_tokens, keep
        self.profile = analyze_repo(base, recipe.source, recipe.commit)

    # -- working copies ------------------------------------------------------------------------

    def _copy(self, attempt: str, label: str, diffs: Sequence[str] = ()) -> Path:
        work = fresh_copy(self.base, self.recipe.commit, self.workspace, f"{attempt}-{label}")
        with (work / ".git" / "info" / "exclude").open("a") as fh:
            fh.write("\n.tf/\n")
        for diff in diffs:
            res = apply_diff(work, diff)
            if res.exit_code != 0:
                raise RuntimeError(f"a diff from an earlier stage does not apply:\n{res.output}")
        return work

    def _diff(self, work: Path, tests: bool) -> str:
        """Changes in the working copy against the base commit: the test files, or everything else."""
        run(["git", "add", "-A", "--intent-to-add"], cwd=work)
        if tests:
            spec = list(self.recipe.test_paths)
        else:
            spec = [".", *(f":(exclude){p}" for p in self.recipe.test_paths)]
        return run(["git", "diff", "HEAD", "--", *spec], cwd=work).output

    def _test_tool(self, attempt: str, work: Path, purpose: str):
        def run_them(targets: list[str]) -> str:
            command = self.recipe.targeted(targets) if targets else self.recipe.test_command
            result = run_tests(self.sandbox, self.recipe, self.image, work, command)
            self.ledger.container_run(attempt, purpose, result.result.duration_s, result.result.exit_code)
            return describe_run(result)
        return run_them

    def _agent(self, attempt: str, role: str, client: ModelClient, system: str, prompt: str, box: Toolbox,
               max_steps: int) -> AgentResult:
        result = run_agent(client, system, prompt, box, max_steps=max_steps, max_tokens=self.max_tokens,
                           ledger=self.ledger, budget=self.budget, role=role, task_id=attempt)
        log = self.workspace / "transcripts" / attempt / f"{role}.json"
        log.parent.mkdir(parents=True, exist_ok=True)
        plain = [{k: ([asdict(c) for c in v] if k == "tool_calls" else v) for k, v in m.items() if k != "raw"}
                 for m in result.messages]
        log.write_text(json.dumps({"stop_reason": result.stop_reason, "steps": result.steps, "system": system,
                                   "messages": plain}, indent=1))
        return result

    # -- one candidate -------------------------------------------------------------------------

    def generate(self, avoid: Sequence[str] = ()) -> Attempt:
        attempt = Attempt(f"a-{uuid.uuid4().hex[:8]}", False, "propose", "")
        started = time.monotonic()
        copies: list[Path] = []
        try:
            self._run(attempt, list(avoid), copies)
        finally:
            totals = self.ledger.totals().get(attempt.attempt, {})
            attempt.cost_usd = totals.get("cost_usd", 0.0)
            attempt.model_seconds = totals.get("model_seconds", 0.0)
            attempt.container_seconds = totals.get("container_seconds", 0.0)
            self.ledger.record("attempt", attempt.attempt, generated_task=attempt.task_id, accepted=attempt.accepted,
                               stage=attempt.stage, reason=attempt.reason, repair_rounds=attempt.repair_rounds,
                               test_repair_rounds=attempt.test_repair_rounds,
                               seconds=round(time.monotonic() - started, 1))
            self._file(attempt)
            if not self.keep:
                for c in copies:
                    shutil.rmtree(c, ignore_errors=True)
        return attempt

    def _stopped(self, attempt: Attempt, result: AgentResult, what: str) -> bool:
        """True when an agent run ended in a way that makes its output unusable."""
        if result.stop_reason == "budget":
            attempt.out_of_budget = True
            attempt.reason = f"the spending cap was reached while {what}"
            return True
        if result.stop_reason == "model_error":
            attempt.reason = f"the model call failed while {what}: {result.summary[:300]}"
            return True
        if not result.finished:
            attempt.reason = f"the agent did not finish {what} ({result.stop_reason})"
            return True
        return False

    def _run(self, attempt: Attempt, avoid: list[str], copies: list[Path]) -> None:
        r, a = self.recipe, attempt.attempt
        hints = r.hints or "(nothing recorded)"
        tests_at = ", ".join(r.test_paths)

        # 1. Proposer: reads the repository, writes the ticket.
        work = self._copy(a, "propose")
        copies.append(work)
        avoid_text = ""
        if avoid:
            avoid_text = "- It must differ in behaviour from these features, which already exist as tasks:\n" + \
                "".join(f"    - {t}\n" for t in avoid)
        system = PROPOSER.format(instruction_file=INSTRUCTION_FILE, focus=r.focus or ".", avoid=avoid_text, hints=hints)
        box = Toolbox(work, writable=(INSTRUCTION_FILE,))
        result = self._agent(a, "proposer", self.roles.proposer, system, "Propose the feature now.", box, 30)
        if self._stopped(attempt, result, "proposing a feature"):
            return
        ticket = work / INSTRUCTION_FILE
        if not ticket.is_file():
            attempt.reason = "the proposer wrote no ticket"
            return
        instruction = ticket.read_text().strip() + "\n"
        attempt.instruction = instruction
        attempt.title = _title(instruction)
        attempt.task_id = self._task_id(attempt.title)
        problems = instruction_problems(instruction)
        if problems:
            attempt.reason = "the ticket is malformed: " + "; ".join(problems)
            return
        ticket_prompt = f"The ticket:\n\n{instruction}"

        # 2. Implementer: builds the reference. Test files are read-only for it.
        attempt.stage = "implement"
        impl = self._copy(a, "implement")
        copies.append(impl)
        system = IMPLEMENTER.format(test_paths=tests_at, hints=hints)
        locked = (*r.test_paths, *r.protected, ".tf/*")  # what the implementer may read but never write
        box = Toolbox(impl, self._test_tool(a, impl, "implementer tests"), read_only=locked)
        result = self._agent(a, "implementer", self.roles.implementer, system, ticket_prompt, box, 40)
        if self._stopped(attempt, result, "implementing the reference"):
            return
        solution = self._diff(impl, tests=False)
        if not solution.strip():
            attempt.reason = "the implementer changed no source file"
            return

        # 3. Test writer: a clean copy that never held the reference; may write test files only.
        attempt.stage = "write_tests"
        clean = self._copy(a, "tests")
        copies.append(clean)
        system = TEST_WRITER.format(test_paths=tests_at, hints=hints)
        box = Toolbox(clean, self._test_tool(a, clean, "test writer tests"), writable=r.test_paths)
        result = self._agent(a, "test_writer", self.roles.test_writer, system, ticket_prompt, box, 40)
        if self._stopped(attempt, result, "writing the tests"):
            return
        tests = self._diff(clean, tests=True)
        if not tests.strip():
            attempt.reason = "the test writer wrote no test file"
            return

        # 4. Check. When the reference fails tests, each side may revise its own work, implementer first.
        attempt.stage = "validate"
        turns = ["implementer", "test_writer"] * self.repairs
        before_test_repair: set[str] | None = None
        implementer_system = IMPLEMENTER.format(test_paths=tests_at, hints=hints)
        while True:
            pkg = self._package(attempt, instruction, solution, tests)
            report = validate_in_container(pkg, r, self.sandbox, self.image, self.base, self.workspace,
                                           self.baseline_runs)
            for state in report.states:
                if state.name != "baseline" or not (report.environment or {}).get("baseline_reused"):
                    self.ledger.container_run(a, f"check: {state.name}", state.duration_s, state.exit_code)
            attempt.report, attempt.package = report, pkg
            now = self._new_tests(report)
            if before_test_repair is not None and report.grading is not None:
                dropped = sorted(before_test_repair - now)
                attempt.tests_removed_in_repair += dropped
                if dropped:
                    attempt.notes.append(f"test writer, repair round {attempt.test_repair_rounds}: removed or renamed "
                                         f"{len(dropped)} test(s)")
                before_test_repair = None
            if report.valid:
                attempt.accepted, attempt.stage, attempt.reason = True, "accepted", "passed the three-state check"
                return
            attempt.reason = self._why(report)
            failing = self._reference_failures(report)
            new_failing = self._reference_failures(report, new_only=True)
            if not failing:
                return  # not a disagreement between reference and tests: nothing a repair round may change
            listed = "\n".join(f"- {t}" for t in failing[:40])
            changed = False
            while turns and not changed:
                turn = turns.pop(0)
                if turn == "implementer":
                    n = attempt.repair_rounds + 1
                    fix = self._copy(a, f"repair{n}", [solution, tests])
                    copies.append(fix)
                    box = Toolbox(fix, self._test_tool(a, fix, "repair tests"), read_only=locked)
                    result = self._agent(a, f"implementer_repair{n}", self.roles.implementer, implementer_system,
                                         ticket_prompt + "\n\n" + REPAIR.format(failures=listed), box, 30)
                    if self._stopped(attempt, result, "repairing the reference"):
                        return
                    attempt.notes += [f"implementer, repair round {n}: {line.strip()}"
                                      for line in result.summary.splitlines() if line.strip().startswith("UNFAIR:")]
                    revised = self._diff(fix, tests=False)
                    if revised.strip() and revised != solution:
                        solution, changed, attempt.repair_rounds = revised, True, n
                elif new_failing:
                    n = attempt.test_repair_rounds + 1
                    seen = self._copy(a, f"observe{n}", [solution, tests])
                    copies.append(seen)
                    observed = run_tests(self.sandbox, r, self.image, seen,
                                         r.targeted(test_files_in_diff(tests, r.target_style)))
                    self.ledger.container_run(a, "new tests against the reference", observed.result.duration_s,
                                              observed.result.exit_code)
                    fix = self._copy(a, f"test-repair{n}", [tests])  # the tests alone: still no reference here
                    copies.append(fix)
                    # Names and first lines only. A traceback would print lines of the reference.
                    failures = "\n".join(f"- {t}: {observed.messages.get(t, '(no message)')}" for t in new_failing[:40])
                    prompt = ticket_prompt + "\n\n" + TEST_REPAIR.format(failures=failures)
                    box = Toolbox(fix, self._test_tool(a, fix, "test repair tests"), writable=r.test_paths)
                    result = self._agent(a, f"test_writer_repair{n}", self.roles.test_writer,
                                         TEST_WRITER.format(test_paths=tests_at, hints=hints), prompt, box, 30)
                    if self._stopped(attempt, result, "repairing the tests"):
                        return
                    attempt.notes += [f"test writer, repair round {n}: {line.strip()}"
                                      for line in result.summary.splitlines() if line.strip().startswith("IMPLEMENTATION:")]
                    revised = self._diff(fix, tests=True)
                    if revised.strip() and revised != tests:
                        tests, changed, attempt.test_repair_rounds = revised, True, n
                        before_test_repair = now
            if not changed:
                attempt.reason += " (repair rounds changed nothing)" if self.repairs else ""
                return

    # -- helpers ---------------------------------------------------------------------------------

    @staticmethod
    def _reference_failures(report: ValidationReport, new_only: bool = False) -> list[str]:
        """Tests that fail with the reference applied: the only kind of problem a repair round may work on."""
        g = report.grading or {}
        keys = ["new_not_passing", "new_not_passing_in_suite"]
        if not new_only:
            keys += ["regressions", "regressions_solution_only"]
        out: list[str] = []
        for key in keys:
            out += [t for t in (g.get(key) or []) if t not in out]
        return out

    @staticmethod
    def _new_tests(report: ValidationReport) -> set[str]:
        g = report.grading or {}
        keys = ("fail_to_pass", "new_passing_without_feature", "new_skipped_without_feature", "new_not_passing",
                "new_skipped_with_reference")
        return {t for key in keys for t in (g.get(key) or [])}

    @staticmethod
    def _why(report: ValidationReport) -> str:
        g = report.grading
        if g and g.get("problems"):
            return "; ".join(g["problems"])
        bad = [s for s in report.states if not s.ok]
        if bad:
            s = bad[0]
            tail = s.log_tail.strip().splitlines()
            return f"{s.name}: expected {s.expected.value}, got {s.actual.value}" + (f" ({tail[0][:200]})" if tail else "")
        return "the check did not complete"

    def _task_id(self, title: str) -> str:
        stem = f"{self.recipe.name}-{_slug(title)}"
        candidate, n = stem, 1
        while any((self.output_dir / kind / candidate).exists() for kind in ("tasks", "rejected")):
            n += 1
            candidate = f"{stem}-{n}"
        return candidate

    def _package(self, attempt: Attempt, instruction: str, solution: str, tests: str) -> TaskPackage:
        targets = test_files_in_diff(tests, self.recipe.target_style)
        spec = TaskSpec(attempt.task_id, TaskType.NEW_FEATURE, attempt.title, instruction,
                        difficulty=size_label(solution), tags=["generated", self.recipe.name])
        return TaskPackage(spec, self.profile, solution, tests,
                           self.recipe.targeted(targets) if targets else "", self.recipe.test_command)

    def _file(self, attempt: Attempt) -> None:
        """Write the candidate to output/tasks or output/rejected, with what happened to it."""
        if not attempt.task_id:
            attempt.task_id = f"{self.recipe.name}-{attempt.attempt}"
        root = self.output_dir / ("tasks" if attempt.accepted else "rejected")
        pkg = attempt.package
        if pkg is not None:
            pkg.provenance = {**{f"{k}_model": v for k, v in self.roles.models().items()},
                              "attempt": attempt.attempt, "repair_rounds": attempt.repair_rounds,
                              "test_repair_rounds": attempt.test_repair_rounds,
                              "tests_removed_in_repair": len(attempt.tests_removed_in_repair), "manual_edits": 0,
                              "model_cost_usd": attempt.cost_usd, "model_seconds": attempt.model_seconds,
                              "container_seconds": attempt.container_seconds}
            out = write_package(pkg, root)
            if attempt.report is not None:
                write_evidence(attempt.report, out)
        else:
            out = root / attempt.task_id
            out.mkdir(parents=True, exist_ok=True)
            if attempt.instruction:
                (out / "instruction.md").write_text(attempt.instruction)
        attempt.package_dir = out
        record = {**attempt.to_dict(), "recipe": self.recipe.name, "models": self.roles.models(),
                  "notes_are": "statements made by the model roles; not verified"}
        if attempt.report is not None and attempt.report.grading:
            record["problems"] = attempt.report.grading.get("problems", [])
        name = "generation.json" if attempt.accepted else "rejection.json"
        (out / name).write_text(json.dumps(record, indent=2) + "\n")


def existing_titles(recipe: Recipe, *roots: Path) -> list[str]:
    """Titles of tasks already made for this repository, so the proposer can be told to differ from them."""
    import tomllib

    titles: list[str] = []
    for root in roots:
        if not root.exists():
            continue
        for meta in sorted(root.rglob("task.toml")):
            data = tomllib.loads(meta.read_text())
            if data.get("repository", {}).get("source") == recipe.source and data.get("task", {}).get("title"):
                titles.append(data["task"]["title"])
        for rej in sorted(root.rglob("rejection.json")):
            data = json.loads(rej.read_text())
            if data.get("recipe") == recipe.name and data.get("title"):
                titles.append(data["title"])
    return list(dict.fromkeys(titles))


def funnel(attempts: Sequence[Attempt]) -> str:
    accepted = [a for a in attempts if a.accepted]
    lines = [f"candidates: {len(attempts)}; accepted: {len(accepted)}; rejected: {len(attempts) - len(accepted)}"]
    for a in attempts:
        mark = "accepted" if a.accepted else f"rejected at {a.stage}"
        lines.append(f"  {a.task_id or a.attempt}: {mark}: {a.reason} "
                     f"[${a.cost_usd:.4f}, model {a.model_seconds:.0f} s, containers {a.container_seconds:.0f} s, "
                     f"repairs: reference {a.repair_rounds}, tests {a.test_repair_rounds}]")
    spend = sum(a.cost_usd for a in attempts)
    lines.append(f"model spend: ${spend:.4f}" + (f"; per accepted task: ${spend / len(accepted):.4f}" if accepted else ""))
    return "\n".join(lines)
