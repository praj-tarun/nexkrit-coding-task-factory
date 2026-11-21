"""The mandatory 3-state validation matrix.

| # | State             | Applied                | Command run              | Expected |
|---|-------------------|------------------------|--------------------------|----------|
| 1 | baseline          | nothing                | regression (existing)    | PASS     |
| 2 | reference_applied | solution + tests       | feature + regression     | PASS     |
| 3 | feature_removed   | tests only             | feature                  | FAIL     |

Each state runs in its own fresh clone of the pristine base commit, so states can't
contaminate each other.
"""

from __future__ import annotations

import shutil
from pathlib import Path

from ..models import StateOutcome, StateResult, TaskPackage, ValidationReport
from ..repo.git import apply_diff, run
from ..repo.loader import fresh_copy

LOG_TAIL_CHARS = 4000


ENV_ERROR_CODES = {126, 127}  # shell: not executable / command not found


def _outcome(exit_code: int | None) -> StateOutcome:
    # Guardrail: an environment problem must never count as the "expected FAIL" of state 3.
    if exit_code is None or exit_code in ENV_ERROR_CODES:
        return StateOutcome.ERROR
    return StateOutcome.PASS if exit_code == 0 else StateOutcome.FAIL


def _run_state(
    name: str,
    expected: StateOutcome,
    pkg: TaskPackage,
    base: Path,
    workspace: Path,
    diffs: list[str],
    commands: list[str],
    timeout: int,
    keep: bool,
) -> StateResult:
    work = fresh_copy(base, pkg.repo.commit, workspace, f"{pkg.spec.task_id}-{name}")
    try:
        for d in diffs:
            res = apply_diff(work, d)
            if res.exit_code != 0:
                return StateResult(name, expected, StateOutcome.ERROR, res.exit_code, res.duration_s,
                                   f"[patch failed]\n{res.output[-LOG_TAIL_CHARS:]}")
        logs, total, last_code = [], 0.0, 0
        for cmd in commands:
            res = run(cmd, cwd=work, timeout=timeout, shell=True)
            logs.append(f"$ {cmd}\n{res.output}")
            total += res.duration_s
            last_code = res.exit_code
            if res.exit_code != 0:
                break  # first failing command decides the state
        return StateResult(name, expected, _outcome(last_code), last_code, round(total, 2),
                           "\n".join(logs)[-LOG_TAIL_CHARS:])
    finally:
        if not keep:
            shutil.rmtree(work, ignore_errors=True)


def validate_package(pkg: TaskPackage, base: Path, workspace: Path,
                     timeout: int = 600, keep_workdirs: bool = False) -> ValidationReport:
    regression = pkg.regression_command or pkg.repo.test_command
    if not regression:
        raise ValueError("No regression/test command known for this repository")
    feature = pkg.test_command
    args = dict(pkg=pkg, base=base, workspace=workspace, timeout=timeout, keep=keep_workdirs)

    states = [
        _run_state("baseline", StateOutcome.PASS, diffs=[], commands=[regression], **args),
        _run_state("reference_applied", StateOutcome.PASS,
                   diffs=[pkg.solution_diff, pkg.tests_diff], commands=[feature, regression], **args),
        _run_state("feature_removed", StateOutcome.FAIL,
                   diffs=[pkg.tests_diff], commands=[feature], **args),
    ]
    return ValidationReport(task_id=pkg.spec.task_id, base_commit=pkg.repo.commit, states=states)
