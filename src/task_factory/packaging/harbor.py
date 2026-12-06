"""Make a checked task package runnable by Harbor 0.25 (the organisers' task interface).

The package keeps its own files (instruction.md, solution/solution.diff, tests/tests.diff, validation/) and gains:

<task-id>/
├── task.toml                    + Harbor's [task] name, [metadata], [verifier], [agent] and [environment]
├── environment/Dockerfile       the repository at the base commit, set up as the recipe says
├── solution/solve.sh            applies solution/solution.diff (Harbor's oracle agent runs it)
└── tests/
    ├── test.sh                  applies the tests, runs the suite, writes /logs/verifier/reward.txt
    ├── fail_to_pass.json        new tests that fail at the base commit and pass with the reference
    └── pass_to_pass.json        tests that pass before and after: the existing suite plus guard tests

Reward, as the organisers define it: 0.0 if any pass-to-pass test does not pass; otherwise the share of
fail-to-pass tests that pass. No report at all is an environment failure: no reward is written.
The lists come from the factory's own per-test check (validation/evidence.json), so `harbor run -a nop`
should give 0.0 and `harbor run -a oracle` 1.0; `task-factory harbor-check` runs both.
"""

from __future__ import annotations

import json
import shlex
import tomllib
from pathlib import Path

from ..repo import diff as diffs
from ..sandbox.recipe import Recipe
from .writer import _dump_toml

WORKDIR = "/app"
ORG = "nexkrit"


class HarborExportError(ValueError):
    pass


def harbor_lists(grading: dict) -> tuple[list[str], list[str]]:
    """(fail_to_pass, pass_to_pass) for Harbor, from the factory's grading.

    Fail-to-pass: tests that fail without the feature and also fail against an empty stub, the same list
    the factory counts. Tests that pass against the stub are left out: the reward is the share of
    fail-to-pass tests that pass, and a solution that only adds the new names must not earn part of it.
    Pass-to-pass: the stable existing tests, plus new tests that pass with and without the feature (guard
    tests). Tests that were flaky or skipped without the feature are in neither list."""
    if "pass_to_pass_tests" not in grading:
        raise HarborExportError("the evidence has no pass-to-pass list; run `task-factory validate` on the package first")
    stub = set(grading.get("passes_against_stub") or [])
    f2p = sorted(set(grading.get("fail_to_pass", [])) - stub)
    p2p = sorted({*grading["pass_to_pass_tests"], *grading.get("new_passing_without_feature", [])})
    if not f2p:
        raise HarborExportError("no fail-to-pass test: the package is not a valid task")
    return f2p, p2p


def dockerfile(recipe: Recipe) -> str:
    env = "".join(f"ENV {k}={json.dumps(v)}\n" for k, v in sorted(recipe.env.items()))
    setup = "".join(f"RUN {cmd}\n" for cmd in recipe.setup)
    return (
        f"# {recipe.name} at its base commit, set up as recipes/{recipe.name}.toml says. Written by task-factory.\n"
        f"FROM {recipe.image}\n"
        "RUN command -v git >/dev/null 2>&1 || (apt-get update && apt-get install -y --no-install-recommends git "
        "ca-certificates && rm -rf /var/lib/apt/lists/*)\n"
        f"WORKDIR {WORKDIR}\n"
        # Only the base commit is fetched: nothing from after it can be read inside the container.
        f"RUN git init -q . && git fetch -q --depth 1 {shlex.quote(recipe.source)} {recipe.commit} "
        "&& git -c advice.detachedHead=false checkout -q FETCH_HEAD && git config --global --add safe.directory '*'\n"
        f"{env}{setup}"
        'CMD ["/bin/bash"]\n'
    )


SOLVE = f"""#!/bin/bash
# Harbor oracle: apply the reference solution. Written by task-factory.
set -euo pipefail
cd {WORKDIR}
git apply --whitespace=nowarn /solution/solution.diff
"""

# Reads the JUnit reports the same way the factory does (results/junit.py: the id is "classname::name", and a
# test reported more than once keeps its worst outcome), then applies the organisers' reward rule.
GRADE = r'''
import glob, json, sys, xml.etree.ElementTree as ET
SEVERITY = {"passed": 0, "skipped": 1, "failed": 2, "error": 3}
reports = [p for pattern in json.loads(sys.argv[1]) for p in glob.glob(pattern)]
results = {}
for path in reports:
    try:
        root = ET.parse(path).getroot()
    except ET.ParseError:
        continue
    for case in root.iter():
        if case.tag.rsplit("}", 1)[-1] != "testcase":
            continue
        tags = {c.tag.rsplit("}", 1)[-1] for c in case}
        outcome = ("error" if "error" in tags else "failed" if "failure" in tags
                   else "skipped" if "skipped" in tags else "passed")
        cls, name = (case.get("classname") or "").strip(), (case.get("name") or "").strip()
        tid = f"{cls}::{name}" if cls else name
        if tid not in results or SEVERITY[outcome] > SEVERITY[results[tid]]:
            results[tid] = outcome
if not results:
    print("[verifier] no test report: environment failure, no reward written")
    sys.exit(4)
f2p = json.load(open("/tests/fail_to_pass.json"))
p2p = json.load(open("/tests/pass_to_pass.json"))
passing = {t for t, o in results.items() if o == "passed"}
broken = [t for t in p2p if t not in passing]
f2p_passing = [t for t in f2p if t in passing]
reward = 0.0 if broken else len(f2p_passing) / len(f2p)
with open("/logs/verifier/reward.txt", "w") as out:
    out.write(f"{round(reward, 4)}\n")
with open("/logs/verifier/grading.json", "w") as out:
    json.dump({"reward": reward, "fail_to_pass_passing": len(f2p_passing), "fail_to_pass": len(f2p),
               "pass_to_pass_broken": broken, "pass_to_pass": len(p2p),
               "fail_to_pass_not_passing": [t for t in f2p if t not in passing]}, out, indent=2)
print(f"[verifier] fail-to-pass {len(f2p_passing)}/{len(f2p)}; pass-to-pass broken {len(broken)}/{len(p2p)}; reward {reward}")
'''


def test_sh(recipe: Recipe, tests_diff: str) -> str:
    touched = " ".join(shlex.quote(p) for p in diffs.files(tests_diff))
    # The test folders as a whole go back to the base commit, so a solver cannot plant a conftest.py there.
    # If the reset fails (a solver deleted .git, say), no reward is written: grading on an unchecked tree
    # would trust whatever the solver left. -x also removes ignored files, such as stale .pyc caches.
    folders = sorted({p.split("*", 1)[0].rstrip("/") for p in recipe.test_paths} - {""})
    reset = "".join(f'git checkout -q "$BASE" -- {shlex.quote(d)} && git clean -fdxq -- {shlex.quote(d)} '
                    f'|| {{ echo "[verifier] could not reset {d} to the base commit; no reward"; exit 2; }}\n'
                    for d in folders)
    reports = " ".join(shlex.quote(p) for p in recipe.junit)
    return f"""#!/bin/bash
# Harbor verifier. Written by task-factory from recipes/{recipe.name}.toml.
set -uo pipefail
mkdir -p /logs/verifier
cd {WORKDIR} || exit 2
BASE={recipe.commit}

# 1. Put the test folders and every file the hidden tests touch back to the base commit, then apply the tests.
{reset}for f in {touched}; do
    git checkout -q "$BASE" -- "$f" 2>/dev/null || rm -rf -- "$f"
done
if ! git apply --whitespace=nowarn /tests/tests.diff; then
    echo "[verifier] the tests patch does not apply"
    exit 3
fi

# 2. Run the whole suite once; every test is graded from the JUnit report.
rm -f {reports}
{recipe.test_command}
echo "[verifier] test command exit code: $?"

# 3. Reward: 0.0 if any pass-to-pass test fails, else the share of fail-to-pass tests that pass.
python3 - {shlex.quote(json.dumps(list(recipe.junit)))} <<'PY'
{GRADE.strip()}
PY
"""


def task_toml(package_dir: Path, recipe: Recipe, f2p: int, p2p: int) -> str:
    data = tomllib.loads((package_dir / "task.toml").read_text())
    data.pop("schema_version", None)  # written again below; a re-export must not nest it
    task = data.setdefault("task", {})
    task_id = task.get("id", package_dir.name)
    task["name"] = f"{ORG}/{task_id}"
    task.setdefault("description", task.get("title", ""))
    repo = data.get("repository", {})
    data["metadata"] = {
        "repository": repo.get("source", recipe.source),
        "base_commit": repo.get("base_commit", recipe.commit),
        "license": recipe.license or None,
        "category": "feature_request",
        "language": repo.get("language", "python"),
        "difficulty": task.get("difficulty"),
        "fail_to_pass_tests": f2p,
        "pass_to_pass_tests": p2p,
        "generated_by": "task-factory (Coding Task Factory, team NEXKRIT)",
    }
    data["verifier"] = {"timeout_sec": float(max(600, 2 * recipe.timeout_s))}
    data["agent"] = {"timeout_sec": 3600.0}
    data["environment"] = {"build_timeout_sec": 1800.0, "cpus": 2, "memory_mb": 4096, "storage_mb": 10240}
    order = ["task", "metadata", "repository", "tests", "verifier", "agent", "environment"]
    ordered = {k: data[k] for k in order if k in data} | {k: v for k, v in data.items() if k not in order}
    return 'schema_version = "1.4"\n\n' + _dump_toml(ordered)


def export_harbor(package_dir: Path, recipe: Recipe) -> dict:
    """Add the Harbor files to a checked package. Returns a summary; raises HarborExportError."""
    package_dir = Path(package_dir)
    try:
        evidence = json.loads((package_dir / "validation" / "evidence.json").read_text())
    except (OSError, ValueError) as exc:
        raise HarborExportError(f"{package_dir.name}: no readable validation/evidence.json") from exc
    if evidence.get("base_commit") not in (None, recipe.commit):
        raise HarborExportError(f"{package_dir.name}: checked at {evidence.get('base_commit')}, "
                                f"but the recipe is at {recipe.commit}")
    f2p, p2p = harbor_lists(evidence.get("grading") or {})
    tests_diff = (package_dir / "tests" / "tests.diff").read_text()
    files = {
        "environment/Dockerfile": dockerfile(recipe),
        "solution/solve.sh": SOLVE,
        "tests/test.sh": test_sh(recipe, tests_diff),
        "tests/fail_to_pass.json": json.dumps(f2p, indent=2) + "\n",
        "tests/pass_to_pass.json": json.dumps(p2p, indent=2) + "\n",
    }
    toml_text = task_toml(package_dir, recipe, len(f2p), len(p2p))
    for rel, content in files.items():
        path = package_dir / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, newline="\n")
        if rel.endswith(".sh"):
            path.chmod(0o755)
    (package_dir / "task.toml").write_text(toml_text, newline="\n")
    return {"package": package_dir.name, "fail_to_pass": len(f2p), "pass_to_pass": len(p2p)}
