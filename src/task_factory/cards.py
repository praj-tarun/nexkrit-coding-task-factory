"""Evidence cards and the task gallery, generated from what is on disk.

    output/tasks/<id>/CARD.md   one page per accepted task: the ticket in brief, what the reference changes,
                                the three states, the wrong-version grid, cost and time, and how to re-run it
    GALLERY.md                  every accepted task in one table, the funnel (how many candidates, where the
                                rest stopped and why), and cost per accepted task

Every figure comes from the package files or the cost ledger. Nothing is typed by hand, and the factory
workflow rebuilds both after each run.
"""

from __future__ import annotations

import json
import re
import statistics
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

from .ledger import Ledger
from .repo import diff
from .validation.pertest import Grading
from .validation.requirements import requirement_map

KIND_LABEL = {
    "partial": "Reference with one part of the change left out",
    "operator": "Reference with one small change to an added line",
    "model": "Written by a model that had not seen the tests",
    "targeted": "Written by a model that had read the tests (gap hunter)",
    "reviewer": "Written by a reviewer",
}
STAGE_LABEL = {"propose": "ticket", "implement": "reference", "write_tests": "tests", "validate": "three-state check",
               "wrong_versions": "wrong-version grid", "accepted": "accepted"}


def _json(path: Path) -> dict:
    try:
        return json.loads(path.read_text())
    except (FileNotFoundError, ValueError):
        return {}


def read_toml(path: Path) -> dict:
    try:
        return tomllib.loads(path.read_text())
    except (FileNotFoundError, tomllib.TOMLDecodeError):
        return {}


def cell(text: object) -> str:
    return " ".join(str(text).split()).replace("|", "\\|")


def short(text: str, limit: int) -> str:
    text = " ".join(str(text).split())
    return text if len(text) <= limit else text[: limit - 1].rstrip() + "…"


def _minutes(seconds: float) -> str:
    return f"{seconds / 60:.1f} min" if seconds >= 60 else f"{seconds:.0f} s"


def _test_name(test_id: str) -> str:
    return test_id.rsplit("::", 1)[-1]


def recipes(root: Path) -> dict[str, dict]:
    return {data["name"]: data for path in sorted((root / "recipes").glob("*.toml"))
            if (data := read_toml(path)).get("name")}


def recipe_of(task_id: str, known: dict[str, dict]) -> str:
    matches = [name for name in known if task_id.startswith(name + "-")]
    return max(matches, key=len) if matches else "?"


def task_totals(events: list[dict]) -> dict[str, dict]:
    """Model cost and time per task folder, over every run that worked on it (generation and each re-check)."""
    owner = {e["task_id"]: e["generated_task"] for e in events
             if e.get("kind") in ("attempt", "harden") and e.get("generated_task")}
    totals: dict[str, dict] = {}
    for e in events:
        task = owner.get(e.get("task_id", ""))
        if not task:
            continue
        t = totals.setdefault(task, {"cost_usd": 0.0, "model_seconds": 0.0, "container_seconds": 0.0, "runs": set()})
        t["runs"].add(e["task_id"])
        if e["kind"] in ("model_call", "model_failure"):
            t["cost_usd"] += e.get("cost_usd", 0.0)
            t["model_seconds"] += e.get("seconds", 0.0)
        elif e["kind"] == "container_run":
            t["container_seconds"] += e.get("seconds", 0.0)
    return totals


def summary_of(instruction: str) -> str:
    """The first sentence of the ticket's opening paragraph."""
    for block in instruction.split("\n\n"):
        block = block.strip()
        if block and not block.startswith("#"):
            first = re.split(r"(?<=[.!?])\s+", " ".join(block.split()), maxsplit=1)[0]
            return first
    return ""


def requirement_count(instruction: str) -> int:
    part = instruction.split("## Requirements", 1)[-1].split("\n## ", 1)[0]
    return len(re.findall(r"^\s*\d+\.\s", part, re.MULTILINE))


def judged(grid: dict) -> int:
    """Wrong versions that count towards the caught rate. Older evidence files do not store the figure."""
    if "judged" in grid:
        return grid["judged"]
    return grid.get("caught", 0) + grid.get("survived", 0) - grid.get("survivors_judged_unobservable", 0)


def load_task(folder: Path, known: dict[str, dict], totals: dict[str, dict]) -> dict:
    meta = read_toml(folder / "task.toml")
    evidence = _json(folder / "validation" / "evidence.json")
    record = _json(folder / "generation.json") or _json(folder / "rejection.json")
    instruction = (folder / "instruction.md").read_text() if (folder / "instruction.md").exists() else ""
    solution = (folder / "solution" / "solution.diff").read_text() if (folder / "solution" / "solution.diff").exists() else ""
    tests = (folder / "tests" / "tests.diff").read_text() if (folder / "tests" / "tests.diff").exists() else ""
    name = recipe_of(folder.name, known)
    hardening = _json(folder / "hardening.json")
    return {"id": folder.name, "folder": folder, "meta": meta, "evidence": evidence, "record": record,
            "hardening": hardening, "instruction": instruction, "solution": solution,
            "tests": tests, "recipe": name, "recipe_data": known.get(name, {}),
            "title": (meta.get("task") or {}).get("title") or record.get("title") or folder.name,
            "totals": totals.get(folder.name, {
                "cost_usd": float(record.get("cost_usd") or 0) + float(hardening.get("cost_usd") or 0),
                "model_seconds": 0.0, "container_seconds": 0.0, "runs": set()})}


@dataclass
class Loaded:
    """Everything the cards, the gallery and the dashboard are built from, read once."""
    recipes: dict[str, dict]
    ledger: Ledger
    tasks: list[dict]  # every folder under output/tasks, whatever its latest verdict
    rejected: list[dict]
    not_shipped: list[dict] = field(default_factory=list)  # accepted, kept in examples/*-not-shipped/tasks

    @property
    def accepted(self) -> list[dict]:
        return [t for t in self.tasks if is_accepted(t)]

    @property
    def failed_recheck(self) -> list[dict]:
        """Tasks that were accepted when made and failed a later re-check: still shipped as folders, not counted."""
        return [t for t in self.tasks if not is_accepted(t)]


def is_accepted(task: dict) -> bool:
    ev = task["evidence"]
    return bool(ev.get("valid")) and (ev.get("wrong_versions") or {}).get("passed", True)


def load_all(root: Path) -> Loaded:
    known, ledger = recipes(root), Ledger(root / "ledger" / "ledger.jsonl")
    totals = task_totals(ledger.events)
    folders = lambda kind: [f for f in sorted((root / "output" / kind).glob("*")) if f.is_dir()]
    unshipped = [f for f in sorted((root / "examples").glob("*-not-shipped/tasks/*")) if f.is_dir()]
    return Loaded(known, ledger, [load_task(f, known, totals) for f in folders("tasks")],
                  [load_task(f, known, totals) for f in folders("rejected")],
                  [load_task(f, known, totals) for f in unshipped])


def card_for(folder: Path, ledger_path: Path, root: Path = Path(".")) -> str:
    """The evidence card of one task folder, with its cost from the given ledger."""
    return card(load_task(folder, recipes(root), task_totals(Ledger(ledger_path).events)))


# -- the card ----------------------------------------------------------------------------------------

def card(task: dict) -> str:
    meta, ev, rec = task["meta"], task["evidence"], task["record"]
    gen = meta.get("generation") or {}
    repo = meta.get("repository") or {}
    grading, env, grid = ev.get("grading") or {}, ev.get("environment") or {}, ev.get("wrong_versions") or {}
    r = task["recipe_data"]
    source, commit = repo.get("source", r.get("source", "")), repo.get("base_commit", "")
    sol_files, sol_add, sol_del = diff.size(task["solution"])
    test_files = diff.files(task["tests"])
    new_tests = sum(len(grading.get(k) or []) for k in Grading.NEW_TEST_KEYS)
    stub = env.get("stub_control")
    stub_row = (f"| Fail without the feature but pass against a stub that only defines the new names (not counted) | "
                f"{len(grading.get('passes_against_stub') or [])} |" if stub == "ran" else
                f"| Stub control | not run: {cell(stub)} |" if stub and stub != "off" else
                "| Stub control | not run (checked before it existed) |")
    models = sorted({v for k, v in gen.items() if k.endswith("_model")})
    t = task["totals"]

    lines = [f"# {task['title']}", "",
             f"*Evidence card for `{task['id']}`, generated from the files in this folder and the cost ledger. "
             "Do not edit: it is rebuilt after every factory run.*", "",
             "| | |", "|---|---|",
             f"| Repository | [{source.rstrip('/').split('github.com/')[-1]}]({source.rstrip('/')}/tree/{commit}) at "
             f"`{commit[:12]}` ({cell(r.get('stack', repo.get('language', '')))}) |",
             f"| Verdict | **{'Accepted' if is_accepted(task) else 'Not accepted'}** |",
             f"| Made by | {', '.join(f'`{m}`' for m in models) or 'unknown'}; manual edits: "
             f"**{gen.get('manual_edits', 'not recorded')}** |",
             f"| Rounds | reference repaired {gen.get('repair_rounds', 0)}×, tests repaired {gen.get('test_repair_rounds', 0)}×, "
             f"tests strengthened after the grid {grid.get('strengthening_rounds', gen.get('strengthening_rounds', 0))}× |",
             f"| Model cost | **${t['cost_usd']:.3f}** over {max(1, len(t['runs']))} run(s), "
             f"{_minutes(t['model_seconds'])} of model time |",
             f"| Container time | {_minutes(t['container_seconds'])} |", ""]

    lines += ["## The task", "", f"> {summary_of(task['instruction'])}", "",
              f"{requirement_count(task['instruction'])} numbered requirements. Full ticket: [instruction.md](instruction.md).", "",
              "## What the reference solution changes", "",
              f"{len(sol_files)} file(s), {sol_add} lines added and {sol_del} removed "
              f"([solution.diff](solution/solution.diff)), in existing code:", ""]
    lines += [f"- `{f}`" for f in sol_files]

    lines += ["", "## The tests", "",
              f"{new_tests} new tests in {len(test_files)} new file(s) ([tests.diff](tests/tests.diff)):", ""]
    lines += [f"- `{f}`" for f in test_files]
    kinds = ", ".join(f"{n} {k}" for k, n in sorted((grading.get("fail_kinds") or {}).items()))
    lines += ["", "| | |", "|---|---|",
              f"| Fail without the feature, pass with it | **{len(grading.get('fail_to_pass') or [])}** ({kinds or 'none'})"
              f"{'; failed in each of ' + str(env['feature_removed_runs']) + ' runs' if env.get('feature_removed_runs', 1) > 1 else ''} |",
              stub_row,
              f"| Pass either way (guard tests: they pin down behaviour that must not change) | "
              f"{len(grading.get('new_passing_without_feature') or [])} |",
              f"| Existing tests that keep passing | **{grading.get('pass_to_pass', '?')}** |",
              f"| Existing tests that stop passing | **{len(grading.get('regressions') or [])}** |",
              f"| Existing tests left out of the check because they were unstable or always failed before the change | "
              f"{len(grading.get('baseline_flaky') or [])} unstable, {len(grading.get('baseline_not_passing') or [])} always failing |", ""]

    lines += ["## The three-state check", "",
              "Each state ran in a fresh container with the network switched off.", "",
              "| State | What runs | Expected | Result | Time |", "|---|---|---|---|---|"]
    what = {"baseline": "the existing suite, untouched", "reference_applied": "new tests and the whole suite, with the reference",
            "feature_removed": "the new tests, without the reference",
            "stub_applied": "the new tests, against a stub of the reference that defines its names and does nothing"}
    for s in ev.get("states") or []:
        mark = "✅" if s.get("expected") == s.get("actual") else "❌"
        lines.append(f"| {s['name'].replace('_', ' ')} | {what.get(s['name'], '')} | {s['expected']} | {mark} {s['actual']} | "
                     f"{_minutes(s.get('duration_s', 0))} |")
    if grading.get("warnings"):
        lines += ["", "Warnings recorded by the check:", ""] + [f"- {cell(w)}" for w in grading["warnings"]]

    if grid:
        lines += ["", "## Wrong versions: do the tests tell a correct solution from a wrong one?", "",
                  f"The tests catch **{grid['caught']} of {judged(grid)}** wrong versions of the reference "
                  f"(required: {grid.get('required_caught_rate', 0.8):.0%} overall and per kind). "
                  f"{grid.get('discarded', 0)} more could not be run and do not count.", "",
                  "| Kind | Caught | Got past the tests | Could not be run |", "|---|---|---|---|"]
        before = (grid.get("before_strengthening") or {}).get("by_kind") or {}
        for kind, k in sorted((grid.get("by_kind") or {}).items()):
            was = before.get(kind)
            first = (f" (before strengthening: {was.get('caught', 0)})"
                     if was and was.get("caught", 0) != k.get("caught", 0) else "")
            lines.append(f"| {KIND_LABEL.get(kind, kind)} | {k.get('caught', 0)}{first} | {k.get('survived', 0)} | "
                         f"{k.get('discarded', 0)} |")
        written = [v for v in grid.get("versions") or [] if v.get("description")]
        if written:
            lines += ["", "The wrong behaviours the models wrote, in the ticket's words:", "",
                      "| Wrong behaviour | Requirement | Result |", "|---|---|---|"]
            for v in written:
                result = ("caught by `" + short(_test_name(v["caught_by"][0]), 70) + "`" if v["outcome"] == "caught" and v.get("caught_by")
                          else {"survived": "**got past the tests**", "discarded": "could not be run"}.get(v["outcome"], v["outcome"]))
                if v["outcome"] == "survived" and v.get("judged_unobservable"):
                    result += " (judged unobservable)"
                lines.append(f"| {cell(v['description'])} | {cell(v.get('requirement') or '-')} | {result} |")
        survivors = [v for v in grid.get("versions") or [] if v["outcome"] == "survived" and not v.get("description")]
        if survivors:
            lines += ["", "Mechanical changes that got past the tests:", ""]
            lines += [f"- `{short(v['change'], 160)}`" for v in survivors]

    lines += requirement_section(task["instruction"], grid, ev.get("requirement_map"))

    notes = rec.get("notes") or []
    if notes:
        lines += ["", "## Statements by the model roles", "",
                  "Recorded as the roles wrote them; not verified.", ""] + [f"- {cell(n)}" for n in notes]
    if (task["folder"] / "review" / "panel.md").exists():
        lines += ["", "## Reviewer brief", "",
                  "A panel of reviewer agents looked at an earlier state of this task: [review/panel.md](review/panel.md). "
                  "It predates the wrong-version grid and the strengthened tests."]

    name = task["recipe"]
    lines += ["", "## Re-run the evidence", "",
              "No model key is needed to repeat the three-state check:", "", "```bash",
              f"task-factory env recipes/{name}.toml",
              f"task-factory validate output/tasks/{task['id']} --recipe recipes/{name}.toml", "```", "",
              "Environment: image built from "
              f"`{env.get('base_image', r.get('image', '?'))}`, network `{env.get('network', 'none')}`. "
              f"New tests: `{short(env.get('new_tests_command', ''), 160)}`. Whole suite: `{env.get('suite_command', '')}`.", ""]
    return "\n".join(lines)


def _requirement_rows(instruction: str, grid: dict, rows: list[dict] | None) -> list[dict]:
    """The map stored in evidence.json (packaging/writer.py), or built here for packages written before it was."""
    if not grid:
        return []
    return rows if rows is not None else requirement_map(instruction, grid)


def _covered(task: dict) -> str:
    ev = task["evidence"]
    rows = _requirement_rows(task["instruction"], ev.get("wrong_versions") or {}, ev.get("requirement_map"))
    return f"{sum(r['status'] == 'covered' for r in rows)} of {len(rows)}" if rows else "-"


def requirement_section(instruction: str, grid: dict, rows: list[dict] | None = None) -> list[str]:
    rows = _requirement_rows(instruction, grid, rows)
    if not rows:
        return []
    counts = {s: sum(r["status"] == s for r in rows) for s in ("covered", "partly covered", "gap", "no evidence")}
    lines = ["", "## Requirements and the tests shown to check them", "",
             "From the wrong-version grid: each model-written wrong version was told which requirement to break, and "
             "the tests that failed against it are the tests shown to check that requirement. "
             f"**{counts['covered']} of {len(rows)}** requirements covered"
             + "".join(f", {n} {s}" for s, n in counts.items() if n and s != "covered") + ".", "",
             "| # | Requirement | Wrong versions aimed at it | Caught by | Status |", "|---|---|---|---|---|"]
    for r in rows:
        aimed = f"{r['caught']} of {r['versions']} caught" if r["versions"] else "none"
        if r["judged_unobservable"]:
            aimed += f" ({r['judged_unobservable']} judged unobservable)"
        tests = r["tests"]
        caught_by = (f"`{short(_test_name(tests[0]), 60)}`" + (f" and {len(tests) - 1} more" if len(tests) > 1 else "")
                     if tests else "-")
        status = r["status"] if r["status"] == "covered" else f"**{r['status']}**"
        lines.append(f"| {r['n']} | {cell(short(r['text'], 110))} | {aimed} | {caught_by} | {status} |")
    return lines


# -- the gallery --------------------------------------------------------------------------------------

def gallery(loaded: Loaded) -> str:
    known, accepted, rejected, spent = loaded.recipes, loaded.accepted, loaded.rejected, loaded.ledger.spent()
    failed = loaded.failed_recheck
    gen_minutes = [e["seconds"] / 60 for e in loaded.ledger.events if e.get("kind") == "attempt" and e.get("seconds")]
    lines = ["# Task gallery", "",
             "*Generated by `task-factory dashboard` from `output/` and the cost ledger. Each task links to its evidence "
             "card. Do not edit.*", "",
             "## Accepted tasks", "",
             "| Task | Repository | What it asks for | Reference | New tests | Wrong versions caught | Requirements covered | Cost |",
             "|---|---|---|---|---|---|---|---|"]
    for t in accepted:
        files, added, removed = diff.size(t["solution"])
        g, w = t["evidence"].get("grading") or {}, t["evidence"].get("wrong_versions") or {}
        new = sum(len(g.get(k) or []) for k in Grading.NEW_TEST_KEYS)  # counted as the card counts them
        lines.append(f"| [{cell(t['title'])}](output/tasks/{t['id']}/CARD.md) | {t['recipe']} | "
                     f"{cell(short(summary_of(t['instruction']), 140))} | {len(files)} file(s), +{added} −{removed} | {new} | "
                     f"{w['caught']} of {judged(w)} | {_covered(t)} | ${t['totals']['cost_usd']:.2f} |" if w else
                     f"| [{cell(t['title'])}](output/tasks/{t['id']}/CARD.md) | {t['recipe']} | "
                     f"{cell(short(summary_of(t['instruction']), 140))} | {len(files)} file(s), +{added} −{removed} | {new} | not run | - | "
                     f"${t['totals']['cost_usd']:.2f} |")

    if failed:
        lines += ["", "Not counted: " + ", ".join(f"[{cell(t['title'])}](output/tasks/{t['id']}/CARD.md)" for t in failed)
                  + ". Accepted when made, then a later re-check failed; the card says why."]

    unshipped = loaded.not_shipped
    total = len(accepted) + len(rejected) + len(failed) + len(unshipped)
    stops: dict[str, list[dict]] = {"failed a later re-check": failed} if failed else {}
    if unshipped:
        stops["accepted, not shipped (kept in examples/)"] = unshipped
    for t in rejected:
        stops.setdefault(STAGE_LABEL.get(t["record"].get("stage", ""), t["record"].get("stage", "?")), []).append(t)
    lines += ["", "## Funnel", "",
              (f"{total} candidates generated, **{len(accepted) + len(unshipped)} accepted** "
               f"({(len(accepted) + len(unshipped)) / total:.0%})"
               + (f"; {len(accepted)} shipped in `output/tasks/`." if unshipped else ".")) if total else "No candidates yet.", ""]
    if total:
        lines += ["| Stopped at | Candidates |", "|---|---|"]
        lines += [f"| {stage} | {len(items)} |" for stage, items in sorted(stops.items())]
        lines.append(f"| accepted{', shipped' if unshipped else ''} | {len(accepted)} |")
        lines += ["", "| Repository | Candidates | Accepted |", "|---|---|---|"]
        for name in known:
            mine = [t for t in accepted + rejected + failed + unshipped if t["recipe"] == name]
            if mine:
                lines.append(f"| {name} | {len(mine)} | {sum(t in accepted or t in unshipped for t in mine)} |")
        made = sum(t["totals"]["cost_usd"] for t in accepted + rejected + failed + unshipped)
        ok = len(accepted) + len(unshipped)
        lines += ["", f"- Model spend on these {total} candidates, grids and strengthening included: **${made:.2f}**"
                  + (f", or **${made / ok:.2f} per accepted task**." if ok else "."),
                  f"- All model spend in the ledger, earlier repositories, smoke tests and reviewer panels included: ${spent:.2f}."]
        if gen_minutes:
            lines.append(f"- Median time to generate and check one candidate: {statistics.median(gen_minutes):.0f} minutes "
                         f"(range {min(gen_minutes):.0f} to {max(gen_minutes):.0f}); a re-check with the grid adds more.")
    if rejected:
        lines += ["", "## Rejected candidates", "", "| Candidate | Repository | Stopped at | Why |", "|---|---|---|---|"]
        for t in rejected:
            stage = STAGE_LABEL.get(t["record"].get("stage", ""), t["record"].get("stage", "?"))
            lines.append(f"| [{cell(t['title'])}](output/rejected/{t['id']}/) | {t['recipe']} | {stage} | "
                         f"{cell(short(t['record'].get('reason', ''), 170))} |")
    lines.append("")
    return "\n".join(lines)


def write_all(root: Path, loaded: Loaded | None = None) -> list[Path]:
    """Write every card and the gallery. Returns the files written."""
    loaded = loaded or load_all(root)
    written = []
    for t in loaded.tasks:
        path = t["folder"] / "CARD.md"
        path.write_text(card(t))
        written.append(path)
    for t in loaded.rejected:  # a card belongs to an accepted task; one left behind by a task that moved is removed
        (t["folder"] / "CARD.md").unlink(missing_ok=True)
    path = root / "GALLERY.md"
    path.write_text(gallery(loaded))
    written.append(path)
    return written
