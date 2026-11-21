"""Core data models shared across the pipeline."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from enum import Enum
from pathlib import Path


class TaskType(str, Enum):
    NEW_FEATURE = "new_feature"
    FEATURE_MODIFICATION = "feature_modification"
    BUG_FIX = "bug_fix"
    REFACTOR_PERF = "refactor_performance"


@dataclass
class RepoProfile:
    """What the analyzer learned about the target repository."""

    path: Path
    source: str  # URL or local path the repo came from
    commit: str  # exact base commit SHA (the "starting repository version")
    language: str = "unknown"
    framework: str | None = None
    test_command: str | None = None
    source_files: list[str] = field(default_factory=list)
    test_files: list[str] = field(default_factory=list)


@dataclass
class TaskSpec:
    """A proposed task before it is implemented and validated."""

    task_id: str
    task_type: TaskType
    title: str
    instruction: str  # full markdown body for instruction.md
    target_files: list[str] = field(default_factory=list)
    difficulty: str = "medium"
    tags: list[str] = field(default_factory=list)
    created_at: str | None = None  # kept when a package is read and written again


@dataclass
class TaskPackage:
    """A complete task package: spec, reference solution and tests."""

    spec: TaskSpec
    repo: RepoProfile
    solution_diff: str  # original repo -> solved state (source changes only)
    tests_diff: str  # new or updated tests that verify the feature
    test_command: str  # command that runs the new feature tests
    regression_command: str | None = None  # command that runs the existing suite
    provenance: dict | None = None  # how a generated package was made (models, repair rounds, cost)


class StateOutcome(str, Enum):
    PASS = "pass"
    FAIL = "fail"
    ERROR = "error"  # couldn't run at all (patch didn't apply, timeout, ...)


@dataclass
class StateResult:
    name: str
    expected: StateOutcome
    actual: StateOutcome
    exit_code: int | None
    duration_s: float
    log_tail: str = ""
    counts: dict[str, int] | None = None  # per-test totals, when the run produced a report

    @property
    def ok(self) -> bool:
        return self.expected == self.actual


@dataclass
class ValidationReport:
    task_id: str
    base_commit: str
    states: list[StateResult]
    grading: dict | None = None  # per-test verdict (validation/pertest.py), when available
    environment: dict | None = None  # image and commands the states ran with
    wrong_versions: dict | None = None  # the wrong-version grid (validation/wrong_versions.py), when it ran

    @property
    def valid(self) -> bool:
        names = {s.name for s in self.states}
        complete = {"baseline", "reference_applied", "feature_removed"} <= names
        graded = self.grading is None or bool(self.grading.get("ok"))
        return complete and graded and all(s.ok for s in self.states)

    def to_dict(self) -> dict:
        data = {
            "task_id": self.task_id,
            "base_commit": self.base_commit,
            "valid": self.valid,
            "states": [{**asdict(s), "ok": s.ok} for s in self.states],
        }
        if self.grading is not None:
            data["grading"] = self.grading
        if self.environment is not None:
            data["environment"] = self.environment
        if self.wrong_versions is not None:
            data["wrong_versions"] = self.wrong_versions
        return data
