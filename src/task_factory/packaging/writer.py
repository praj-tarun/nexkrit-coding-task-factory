"""Write and read task packages on disk.

NOTE: the layout below follows the explainer-session description. Once the organisers
publish the official "task interface", adjust TASK_LAYOUT and `_task_toml` to match it.

<task-id>/
├── task.toml
├── instruction.md
├── solution/solution.diff
├── tests/tests.diff
└── validation/evidence.json
"""

from __future__ import annotations

import json
import tomllib
from datetime import datetime, timezone
from pathlib import Path

from ..models import RepoProfile, TaskPackage, TaskSpec, TaskType, ValidationReport
from ..validation.requirements import requirement_map

TASK_LAYOUT = {
    "metadata": "task.toml",
    "instruction": "instruction.md",
    "solution": "solution/solution.diff",
    "tests": "tests/tests.diff",
    "evidence": "validation/evidence.json",
}


def _toml_value(v) -> str:
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return str(v)
    if isinstance(v, list):
        return "[" + ", ".join(_toml_value(x) for x in v) + "]"
    return json.dumps(str(v))  # JSON string escaping is valid TOML basic-string escaping


def _dump_toml(data: dict[str, dict]) -> str:
    lines: list[str] = []
    for section, values in data.items():
        lines.append(f"[{section}]")
        for k, v in values.items():
            if v is not None:
                lines.append(f"{k} = {_toml_value(v)}")
        lines.append("")
    return "\n".join(lines)


def _task_toml(pkg: TaskPackage) -> str:
    s, r = pkg.spec, pkg.repo
    return _dump_toml(
        {
            "task": {
                "id": s.task_id,
                "title": s.title,
                "type": s.task_type.value,
                "difficulty": s.difficulty,
                "tags": s.tags,
                "created_at": s.created_at or datetime.now(timezone.utc).isoformat(timespec="seconds"),
            },
            "repository": {
                "source": r.source,
                "base_commit": r.commit,
                "language": r.language,
                "framework": r.framework,
            },
            "tests": {
                "feature_command": pkg.test_command,
                "regression_command": pkg.regression_command,
                # How a candidate solution is graded. The tests that fail without the feature are listed in
                # validation/evidence.json; the rest of the new tests are guard tests and count as well.
                "must_pass": "every test run by feature_command, and every test of regression_command "
                             "that passed before the change",
            },
            **({"generation": pkg.provenance} if pkg.provenance else {}),
        }
    )


def write_package(pkg: TaskPackage, output_dir: Path) -> Path:
    root = output_dir / pkg.spec.task_id
    files = {
        TASK_LAYOUT["metadata"]: _task_toml(pkg),
        TASK_LAYOUT["instruction"]: pkg.spec.instruction.rstrip() + "\n",
        TASK_LAYOUT["solution"]: pkg.solution_diff,
        TASK_LAYOUT["tests"]: pkg.tests_diff,
    }
    for rel, content in files.items():
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content)
    return root


def write_evidence(report: ValidationReport, package_dir: Path) -> Path:
    p = package_dir / TASK_LAYOUT["evidence"]
    p.parent.mkdir(parents=True, exist_ok=True)
    data = report.to_dict()
    instruction = package_dir / TASK_LAYOUT["instruction"]
    if report.wrong_versions and instruction.exists():
        data["requirement_map"] = requirement_map(instruction.read_text(), report.wrong_versions)
    p.write_text(json.dumps(data, indent=2) + "\n")
    return p


def read_package(package_dir: Path, repo_path: Path | None = None) -> TaskPackage:
    meta = tomllib.loads((package_dir / TASK_LAYOUT["metadata"]).read_text())
    t, r, tests = meta["task"], meta["repository"], meta.get("tests", {})
    spec = TaskSpec(
        task_id=t["id"],
        task_type=TaskType(t["type"]),
        title=t.get("title", ""),
        instruction=(package_dir / TASK_LAYOUT["instruction"]).read_text(),
        difficulty=t.get("difficulty", "medium"),
        tags=t.get("tags", []),
        created_at=t.get("created_at"),
    )
    repo = RepoProfile(
        path=repo_path or Path(r["source"]),
        source=r["source"],
        commit=r["base_commit"],
        language=r.get("language", "unknown"),
        framework=r.get("framework"),
    )
    return TaskPackage(
        provenance=meta.get("generation"),
        spec=spec,
        repo=repo,
        solution_diff=(package_dir / TASK_LAYOUT["solution"]).read_text(),
        tests_diff=(package_dir / TASK_LAYOUT["tests"]).read_text(),
        test_command=tests["feature_command"],
        regression_command=tests.get("regression_command"),
    )
