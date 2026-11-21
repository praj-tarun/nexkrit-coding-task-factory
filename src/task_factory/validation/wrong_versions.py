"""The wrong-version grid: does a task's test set tell a correct solution from a wrong one?

The three-state check shows that the tests pass with the reference and fail with nothing built. It says
nothing about everything in between. This module builds wrong versions of the reference and runs the new
tests against each one:

    partial    the reference with one of its hunks left out (the feature built in only some places)
    operator   one small change to a line the reference added (a comparison, a limit, a condition, a result)
    model      a wrong implementation written by a model that was told which requirement to break and has
               not seen the tests: a sample of plausible faults
    targeted   the same, written by a model that has read the tests and aims at what they never try: an
               attack, so fewer of these are caught at first
    reviewer   wrong versions supplied from outside (a human or a reviewer agent)

A wrong version is *caught* when at least one new test that passes with the reference does not pass with
it, and *survives* when they all still pass. A version that cannot be run at all (it does not build, the
run is killed) is *discarded* and counts for nothing. Some survivors are harmless: a change with no
observable effect cannot be caught by any test. So the result is a rate with every survivor listed, not a
proof.
"""

from __future__ import annotations

import ast
import hashlib
import re
import shlex
import shutil
from dataclasses import asdict, dataclass, field
from pathlib import Path

from ..repo.git import apply_diff
from ..repo.loader import fresh_copy
from ..results.junit import TestOutcome
from ..sandbox.container import Sandbox
from ..sandbox.recipe import Recipe
from .pertest import run_tests, runnable_tests

# Which set of small changes fits a file: "python", "script" (JavaScript and relatives) or "typed"
# (compiled C-like languages, where a bare `return;` would not build).
CODE_SUFFIXES = {".py": "python", ".js": "script", ".jsx": "script", ".ts": "script", ".tsx": "script",
                 ".mjs": "script", ".cjs": "script", ".php": "script",
                 ".java": "typed", ".kt": "typed", ".go": "typed", ".cs": "typed"}


@dataclass
class WrongVersion:
    id: str
    kind: str  # partial, operator, model, targeted or reviewer
    change: str  # what was changed, mechanically (file, line, before and after)
    files: dict[str, str | None] = field(default_factory=dict)  # path -> whole content; None removes the file
    description: str = ""  # the wrong behaviour in the ticket's words, where a role has written it
    requirement: str = ""  # the requirement it breaks, where stated
    operator: str = ""
    outcome: str = ""  # caught, survived or discarded
    caught_by: list[str] = field(default_factory=list)
    note: str = ""
    judged_unobservable: bool = False  # a role judged that no test through the ticket's interface could catch it

    def to_dict(self) -> dict:
        d = asdict(self)
        d.pop("files")
        return d


# -- reading the reference ---------------------------------------------------------------------

_HUNK = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")


@dataclass
class Hunk:
    old_start: int
    old_len: int
    lines: list[str]  # with their leading " ", "+" or "-"

    @property
    def added(self) -> list[str]:
        return [line[1:] for line in self.lines if line.startswith("+")]


def parse_diff(diff_text: str) -> dict[str, list[Hunk]]:
    """path -> hunks, for the text files in a unified diff. A path of a deleted file maps to its hunks too."""
    files: dict[str, list[Hunk]] = {}
    path, hunk = None, None
    old_path = None
    for line in diff_text.splitlines():
        if line.startswith("diff --git"):
            path, hunk = None, None
        elif line.startswith("--- "):
            old_path = line[4:].strip()
        elif line.startswith("+++ "):
            target = line[4:].strip()
            path = target[2:] if target.startswith("b/") else (old_path[2:] if old_path and old_path.startswith("a/") else None)
            if path:
                files.setdefault(path, [])
            hunk = None
        elif path and (m := _HUNK.match(line)):
            hunk = Hunk(int(m.group(1)), int(m.group(2) or 1), [])
            files[path].append(hunk)
        elif hunk is not None and line[:1] in (" ", "+", "-"):
            hunk.lines.append(line)
        elif hunk is not None and line == "":
            hunk.lines.append(" ")
    return files


def apply_hunks(base_text: str | None, hunks: list[Hunk], skip: int | None = None) -> str | None:
    """`base_text` with the hunks applied, optionally all but one. None when the result is no file at all."""
    if base_text is None and all(i == skip for i in range(len(hunks))):
        return None
    lines = base_text.split("\n") if base_text else []
    trailing = bool(base_text) and base_text.endswith("\n")
    if trailing:
        lines.pop()
    out, cursor = [], 0
    for i, h in enumerate(hunks):
        start = max(h.old_start - 1, 0) if h.old_len else h.old_start
        out += lines[cursor:start]
        cursor = start
        if i == skip:
            continue
        for line in h.lines:
            if line.startswith("+"):
                out.append(line[1:])
            elif line.startswith("-"):
                cursor += 1
            else:
                out.append(lines[cursor] if cursor < len(lines) else line[1:])
                cursor += 1
    out += lines[cursor:]
    return "\n".join(out) + ("\n" if out and (trailing or base_text is None) else "")


def is_code_line(line: str) -> bool:
    s = line.strip()
    return bool(s) and not s.startswith(("#", "//", "*", "/*", '"""', "'''", "<!--", "{#"))


# -- operator changes ----------------------------------------------------------------------------

def _first(pattern: str, repl: str, line: str) -> str | None:
    """`line` with the first match outside quotes replaced, or None."""
    for m in re.finditer(pattern, line):
        before = line[: m.start()]
        if before.count('"') % 2 or before.count("'") % 2 or before.count("`") % 2:
            continue  # inside a string
        new = line[: m.start()] + m.expand(repl) + line[m.end():]
        return new if new != line else None
    return None


def _bump(line: str, delta: int) -> str | None:
    for m in re.finditer(r"(?<![\w.])(\d+)(?![\w.])", line):
        before = line[: m.start()]
        if before.count('"') % 2 or before.count("'") % 2:
            continue
        value = int(m.group(1)) + delta
        if value < 0:
            continue
        return line[: m.start()] + str(value) + line[m.end():]
    return None


def line_changes(line: str, language: str) -> list[tuple[str, str]]:
    """(operator, changed line) for every single small change this line allows."""
    out: list[tuple[str, str | None]] = []
    if language == "script":
        out += [("comparison", _first(r"===", "!==", line)), ("comparison", _first(r"!==", "===", line))]
    out += [
        ("boundary", _first(r"(?<![<>=!-])>=(?!=)", ">", line)),
        ("boundary", _first(r"(?<![<>=!])<=(?!=)", "<", line)),
        ("boundary", _first(r" > (?!=)", " >= ", line)),
        ("boundary", _first(r" < (?!=)", " <= ", line)),
        ("comparison", _first(r"(?<![=!<>])==(?!=)", "!=", line)),
        ("comparison", _first(r"(?<![=!<>])!=(?!=)", "==", line)),
        ("limit", _bump(line, +1)),
        ("limit", _bump(line, -1)),
    ]
    stripped = line.strip()
    indent = line[: len(line) - len(line.lstrip())]
    if language == "python":
        out += [
            ("logic", _first(r"\band\b", "or", line)),
            ("logic", _first(r"\bor\b", "and", line)),
            ("negation", _first(r"\bnot\s+in\b", "in", line) or _first(r"\bis\s+not\b", "is", line)
             or _first(r"\bnot\s+", "", line)),
            ("constant", _first(r"\bTrue\b", "False", line)),
            ("constant", _first(r"\bFalse\b", "True", line)),
        ]
        m = re.match(r"(if|elif|while)\s+(.+):\s*$", stripped)
        if m and not m.group(2).startswith("not ") and not re.search(r"[=!]=", m.group(2)):  # else a duplicate
            out.append(("condition", f"{indent}{m.group(1)} not ({m.group(2)}):"))
        if stripped.startswith("raise "):
            out.append(("result", f"{indent}pass"))
        if re.match(r"return\s+\S", stripped) and stripped != "return None":
            out.append(("result", f"{indent}return None"))
        if re.match(r"(continue|break)$", stripped):
            out.append(("result", f"{indent}pass"))
    else:
        out += [
            ("logic", _first(r"&&", "||", line)),
            ("logic", _first(r"\|\|", "&&", line)),
            ("constant", _first(r"\btrue\b", "false", line)),
            ("constant", _first(r"\bfalse\b", "true", line)),
            ("negation", _first(r"!(?=[A-Za-z_(])", "", line)),
        ]
        m = re.match(r"((?:\}\s*else\s+)?if)\s*\((.+)\)\s*(\{?)\s*$", stripped)
        if m and not m.group(2).startswith("!") and not re.search(r"[=!]=", m.group(2)):
            out.append(("condition", f"{indent}{m.group(1)} (!({m.group(2)})) {m.group(3)}".rstrip()))
        if re.match(r"throw\b.*;\s*$", stripped):
            out.append(("result", f"{indent};"))
        if language == "script" and re.match(r"return\s+[^;]+;\s*$", stripped):
            out.append(("result", f"{indent}return;"))
    seen, result = {line}, []
    for name, new in out:
        if new and new not in seen:
            seen.add(new)
            result.append((name, new))
    return result


def _parses(path: str, content: str) -> bool:
    if path.endswith(".py"):
        try:
            ast.parse(content)
        except SyntaxError:
            return False
    return True


def _spread(candidates: list[WrongVersion], limit: int, seed: str) -> list[WrongVersion]:
    """At most `limit` versions, taken in turn from each kind of change so no kind crowds out the others.
    The order depends only on the seed, so a rerun picks the same ones."""
    def key(v: WrongVersion) -> str:
        return hashlib.sha256(f"{seed}|{v.change}".encode()).hexdigest()

    groups: dict[str, list[WrongVersion]] = {}
    for v in sorted(candidates, key=key):
        groups.setdefault(v.operator, []).append(v)
    picked: list[WrongVersion] = []
    while len(picked) < limit and any(groups.values()):
        for name in sorted(groups):
            if groups[name] and len(picked) < limit:
                picked.append(groups[name].pop(0))
    return picked


def mechanical_versions(base_files: dict[str, str | None], solution_diff: str, limit: int = 24,
                        seed: str = "", reference: dict[str, str | None] | None = None) -> list[WrongVersion]:
    """Partial and operator versions of the reference.

    `base_files`: content at the base commit of every file the solution touches (None for a file the
    solution creates). `reference`: the same files with the solution applied, when the caller has read them
    from a real working copy; otherwise they are rebuilt from the diff.
    """
    hunks_by_file = parse_diff(solution_diff)
    reference = reference or {path: apply_hunks(base_files.get(path), hunks) for path, hunks in hunks_by_file.items()}
    versions: list[WrongVersion] = []

    # The feature built in only some of its places: leave one hunk out.
    places = [(path, i) for path, hunks in hunks_by_file.items() for i, h in enumerate(hunks)
              if any(is_code_line(line) for line in h.added) or not h.added]
    if len(places) > 1:
        for path, i in places:
            content = apply_hunks(base_files.get(path), hunks_by_file[path], skip=i)
            if content is not None and not _parses(path, content):
                continue
            h = hunks_by_file[path][i]
            versions.append(WrongVersion("", "partial", f"{path}: the change at line {h.old_start} is left out "
                                         f"({len(h.added)} added line(s))", {path: content}, operator="partial"))
    partial = versions[: max(1, limit // 4)] if versions else []

    # One small change to one added line.
    candidates: list[WrongVersion] = []
    for path, hunks in hunks_by_file.items():
        language = CODE_SUFFIXES.get(Path(path).suffix)
        content = reference[path]
        if not language or content is None:
            continue
        lines = content.split("\n")
        for h in hunks:
            # where this hunk's lines sit in the reference file
            offset = sum(len(x.added) - sum(1 for l in x.lines if l.startswith("-"))
                         for x in hunks if x.old_start < h.old_start)
            position = (max(h.old_start - 1, 0) if h.old_len else h.old_start) + offset
            for line in h.lines:
                if line.startswith("-"):
                    continue
                if line.startswith("+") and position < len(lines) and lines[position] == line[1:] and is_code_line(line[1:]):
                    for name, new in line_changes(line[1:], language):
                        changed = lines[:position] + [new] + lines[position + 1:]
                        text = "\n".join(changed)
                        if not _parses(path, text):
                            continue
                        candidates.append(WrongVersion(
                            "", "operator", f"{path}:{position + 1}: `{line[1:].strip()}` -> `{new.strip()}`",
                            {path: text}, operator=name))
                position += 1
    picked = partial + _spread(candidates, max(0, limit - len(partial)), seed)
    for n, v in enumerate(picked, 1):
        v.id = f"{'part' if v.kind == 'partial' else 'op'}-{n:02d}"
    return picked


def versions_from_edits(reference: dict[str, str], proposals: list[dict], kind: str = "model") -> list[WrongVersion]:
    """Wrong versions described as exact-text replacements in the reference files.

    Each proposal: {"description", "requirement", "edits": [{"path", "old", "new"}]}. A proposal whose
    `old` text does not occur exactly once is kept on the record as discarded.
    """
    out = []
    for n, p in enumerate(proposals, 1):
        v = WrongVersion(f"{kind}-{n:02d}", kind, "", description=str(p.get("description", "")).strip(),
                         requirement=str(p.get("requirement", "")).strip(), operator=kind)
        files = dict(reference)
        changes, problem = [], ""
        for e in p.get("edits") or []:
            path, old, new = e.get("path", ""), e.get("old", ""), e.get("new", "")
            if path not in files or files[path] is None:
                problem = f"{path} is not a file of the reference"
            elif not old or files[path].count(old) != 1:
                problem = f"the text to replace occurs {files[path].count(old) if old else 0} times in {path}"
            elif old == new:
                problem = "the replacement changes nothing"
            else:
                files[path] = files[path].replace(old, new)
                changes.append(f"{path}: `{old.strip()[:80]}` -> `{new.strip()[:80]}`")
                continue
            break
        if not problem and not changes:
            problem = "no edits"
        if not problem:
            bad = [path for path, text in files.items() if text != reference[path] and not _parses(path, text)]
            problem = f"{bad[0]} no longer parses" if bad else ""
        v.change = "; ".join(changes)
        if problem:
            v.outcome, v.note = "discarded", problem
        else:
            v.files = {path: text for path, text in files.items() if text != reference[path]}
        out.append(v)
    return out


# -- running ---------------------------------------------------------------------------------------

def base_contents(base: Path, commit: str, paths: list[str]) -> dict[str, str | None]:
    import subprocess

    out: dict[str, str | None] = {}
    for path in paths:
        proc = subprocess.run(["git", "show", f"{commit}:{path}"], cwd=base, capture_output=True)
        out[path] = proc.stdout.decode("utf-8", "replace") if proc.returncode == 0 else None
    return out


def _read(work: Path, paths) -> dict[str, str | None]:
    return {path: (work / path).read_text() if (work / path).is_file() else None for path in paths}


def reference_contents(base: Path, commit: str, solution_diff: str, workspace: Path) -> tuple[dict, dict]:
    """(content at the base commit, content with the reference applied) for every file the solution touches,
    read from a working copy so they are exactly what the tests will run against."""
    paths = list(parse_diff(solution_diff))
    work = fresh_copy(base, commit, workspace, "reference-files")
    try:
        before = _read(work, paths)
        res = apply_diff(work, solution_diff)
        if res.exit_code != 0:
            raise RuntimeError(f"the solution diff does not apply:\n{res.output}")
        return before, _read(work, paths)
    finally:
        shutil.rmtree(work, ignore_errors=True)


def run_grid(sandbox: Sandbox, recipe: Recipe, image: str, base: Path, workspace: Path, solution_diff: str,
             tests_diff: str, versions: list[WrongVersion], label: str = "grid", on_run=None,
             suite_stable: set[str] | None = None) -> dict:
    """Run the new tests against every wrong version. Fills in each version's outcome; returns the summary.

    One working copy holds the reference and the tests; each version's files are written over it, the new
    tests run, and the reference files are put back.

    A solution is graded on the existing suite as well as on the new tests. Where `suite_stable` is given
    (the tests that pass in every baseline run), a version that gets past the new tests is also run against
    the whole suite, and counts as caught if a stable test stops passing. Callers leave it out where one
    suite run takes minutes; the summary then says so.
    """
    command = recipe.targeted(runnable_tests(recipe, tests_diff))
    env = {"PYTHONDONTWRITEBYTECODE": "1"}  # no stale compiled files between versions
    work = fresh_copy(base, recipe.commit, workspace, label)
    try:
        for diff in (solution_diff, tests_diff):
            res = apply_diff(work, diff)
            if res.exit_code != 0:
                raise RuntimeError(f"a diff does not apply:\n{res.output}")
        touched = sorted(set(parse_diff(solution_diff)) | {path for v in versions for path in v.files})
        reference = _read(work, touched)

        first = run_tests(sandbox, recipe, image, work, command, env)
        if on_run:
            on_run("grid: reference", first)
        if first.errored or first.tests is None:
            raise RuntimeError("the new tests did not run with the reference:\n" + first.result.output[-2000:])
        passing = {t for t, o in first.tests.items() if o is TestOutcome.PASSED}
        if not passing:
            raise RuntimeError("no new test passes with the reference")

        # Files are never rewritten from this side between runs. A container started straight after such a
        # write can still be shown the previous content (seen with a VM-based docker, whose file sharing
        # caches for about a second). Instead every version is written once to its own staging folder, and
        # each run begins, inside the container, by putting the reference back and copying its version in.
        stage = work / ".tf" / "grid"

        def staged(folder: str, files: dict[str, str | None]) -> str:
            """Write `files` under the staging folder; return the shell steps that put them in place."""
            steps = []
            for n, path in enumerate(touched):
                if path not in files:
                    continue
                if files[path] is None:
                    steps.append(f"rm -f {shlex.quote(path)}")
                    continue
                copy = stage / folder / str(n)
                copy.parent.mkdir(parents=True, exist_ok=True)
                copy.write_text(files[path])
                parent = str(Path(path).parent)
                steps.append(f"mkdir -p {shlex.quote(parent)} && cp -f {shlex.quote(f'.tf/grid/{folder}/{n}')} {shlex.quote(path)}")
            return " && ".join(steps) or "true"

        restore = staged("reference", reference)
        for number, v in enumerate(versions):
            if v.outcome == "discarded" and not v.files:
                continue
            v.outcome, v.caught_by, v.note = "", [], ""
            place = f"{restore} && {staged(f'v{number}', v.files)}"
            suite_run = None
            run_ = run_tests(sandbox, recipe, image, work, f"{place} && {command}", env)
            still_passing = run_.tests is not None and not run_.errored and \
                all(run_.tests.get(t) is TestOutcome.PASSED for t in passing)
            if still_passing and suite_stable:
                suite_run = run_tests(sandbox, recipe, image, work, f"{place} && {recipe.test_command}", env)
            if on_run:
                on_run(f"grid: {v.id}", run_)
            if run_.errored:
                v.outcome, v.note = "discarded", "the run was killed or timed out"
            elif run_.tests is None:
                built = recipe.build_failure_pattern and re.search(recipe.build_failure_pattern, run_.result.output)
                v.outcome, v.note = "discarded", "it does not build" if built else "the run wrote no report"
            else:
                failing = sorted(t for t in passing if run_.tests.get(t) is not TestOutcome.PASSED)
                # No new test ran to its own first line: none was collected, or (where the runner tells a
                # failed set-up from a failed test, which Maven's does not) every one stopped in set-up.
                # Then the code does not load, which is not a wrong behaviour.
                unloadable = (None,) if recipe.target_style == "maven" else (None, TestOutcome.ERROR)
                if failing and all(run_.tests.get(t) in unloadable for t in passing):
                    v.outcome, v.note = "discarded", "the code does not load with this change"
                elif failing:
                    v.outcome, v.caught_by = "caught", failing[:5]
                    v.note = f"{len(failing)} test(s) fail" if len(failing) > 5 else ""
                else:
                    v.outcome = "survived"
                    if suite_run is not None and suite_run.tests is not None and not suite_run.errored:
                        if on_run:
                            on_run(f"grid: {v.id}, existing suite", suite_run)
                        broken = sorted(t for t in suite_stable if suite_run.tests.get(t) is not TestOutcome.PASSED)
                        if broken:
                            v.outcome, v.caught_by = "caught", broken[:5]
                            v.note = "caught by the existing suite, not by the new tests"
    finally:
        shutil.rmtree(work, ignore_errors=True)
    return {**summarise(versions), "existing_suite_run_against_survivors": bool(suite_stable)}


def summarise(versions: list[WrongVersion]) -> dict:
    def count(items) -> dict:
        caught = sum(v.outcome == "caught" for v in items)
        survived = sum(v.outcome == "survived" for v in items)
        excused = sum(v.outcome == "survived" and v.judged_unobservable for v in items)
        judged = caught + survived - excused
        return {"versions": len(items), "caught": caught, "survived": survived,
                "discarded": sum(v.outcome == "discarded" for v in items),
                "survivors_judged_unobservable": excused,
                "caught_rate_raw": round(caught / (caught + survived), 3) if caught + survived else None,
                "caught_rate": round(caught / judged, 3) if judged else None}

    out = count(versions)
    out["by_kind"] = {kind: count([v for v in versions if v.kind == kind])
                      for kind in sorted({v.kind for v in versions})}
    return out
