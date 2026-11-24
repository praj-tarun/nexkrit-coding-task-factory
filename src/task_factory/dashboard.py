"""The progress page: DASHBOARD.md, generated from what is on disk.

Nothing on the page is typed by hand. Tasks and rejections come from output/, costs from the ledger, and the
roadmap, the owner's open items and the open problems from docs/roadmap.toml. The factory workflow rebuilds
the page after every run, so it shows the state of the branch it is read on.
"""

from __future__ import annotations

import json
import tomllib
from datetime import date, datetime, timezone
from pathlib import Path

STATE_MARK = {"done": "✅ done", "in_progress": "🔄 in progress", "todo": "⬜ to do", "blocked": "⛔ blocked"}


def _json(path: Path) -> dict:
    try:
        return json.loads(path.read_text())
    except (FileNotFoundError, ValueError):
        return {}


def _toml(path: Path) -> dict:
    try:
        return tomllib.loads(path.read_text())
    except (FileNotFoundError, tomllib.TOMLDecodeError):
        return {}


def _money(value: float) -> str:
    return f"${value:.2f}"


def _cell(text: object) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ").strip()


def _short(text: str, limit: int = 150) -> str:
    text = " ".join(str(text).split())
    return text if len(text) <= limit else text[: limit - 1].rstrip() + "…"


def _recipes(root: Path) -> dict[str, dict]:
    return {data["name"]: data for path in sorted((root / "recipes").glob("*.toml"))
            if (data := _toml(path)).get("name")}


def _recipe_of(task_id: str, recipes: dict[str, dict]) -> str:
    matches = [name for name in recipes if task_id.startswith(name + "-")]
    return max(matches, key=len) if matches else "?"


def _task(folder: Path, recipes: dict[str, dict], totals: dict | None = None) -> dict:
    meta, evidence = _toml(folder / "task.toml"), _json(folder / "validation" / "evidence.json")
    made, hardened = _json(folder / "generation.json") or _json(folder / "rejection.json"), _json(folder / "hardening.json")
    grading, grid = evidence.get("grading") or {}, evidence.get("wrong_versions") or {}
    before = ((grid.get("before_strengthening") or {}).get("by_kind") or {}).get("targeted") or {}
    after = (grid.get("by_kind") or {}).get("targeted") or {}
    judged = (grid.get("caught", 0) + grid.get("survived", 0) - grid.get("survivors_judged_unobservable", 0)) if grid else 0
    return {
        "id": folder.name,
        "title": (meta.get("task") or {}).get("title") or made.get("title") or folder.name,
        "recipe": _recipe_of(folder.name, recipes),
        "fail_to_pass": len(grading.get("fail_to_pass") or []),
        "pass_to_pass": grading.get("pass_to_pass"),
        "grid": f"{grid['caught']} of {judged}" if grid else "not run",
        "hunter": (f"{before.get('caught', 0)} → {after.get('caught', 0)} of {after.get('caught', 0) + after.get('survived', 0)}"
                   if after else "not run"),
        "strengthened": "yes" if grid.get("strengthening_rounds") else "no",
        "cost": (totals or {}).get(folder.name, {}).get("cost_usd",
                                                       float(made.get("cost_usd") or 0) + float(hardened.get("cost_usd") or 0)),
        "stage": hardened.get("stage") or made.get("stage") or "",
        "reason": hardened.get("reason") or made.get("reason") or "",
        "models": sorted(set((made.get("models") or {}).values())),
    }


def build(root: Path, today: date | None = None, stamp: str | None = None) -> str:
    """The whole page as Markdown."""
    today = today or datetime.now(timezone.utc).date()
    stamp = stamp or datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    plan = _toml(root / "docs" / "roadmap.toml")
    project = plan.get("project") or {}
    recipes = _recipes(root)
    from .cards import ledger_events, task_totals

    events = ledger_events(root)
    totals = task_totals(events)
    accepted = [_task(f, recipes, totals) for f in sorted((root / "output" / "tasks").glob("*")) if f.is_dir()]
    rejected = [_task(f, recipes, totals) for f in sorted((root / "output" / "rejected").glob("*")) if f.is_dir()]
    paid = [e for e in events if e.get("kind") in ("model_call", "model_failure")]
    spent = sum(e.get("cost_usd", 0.0) for e in paid)
    by_model: dict[str, float] = {}
    for e in paid:
        by_model[e.get("model", "?")] = by_model.get(e.get("model", "?"), 0.0) + e.get("cost_usd", 0.0)
    container_hours = sum(e.get("seconds", 0.0) for e in events if e.get("kind") == "container_run") / 3600

    cap, target = float(project.get("budget_usd") or 0), int(project.get("target_tasks") or 0)
    lines = [f"# {project.get('name', 'Project')}: progress", "",
             f"*Generated {stamp} by `task-factory dashboard`. Do not edit this page: it is rebuilt from `output/`, "
             "`ledger/` and `docs/roadmap.toml` after every factory run.*", "", "## At a glance", "", "| | |", "|---|---|"]
    if project.get("deadline"):
        deadline = date.fromisoformat(str(project["deadline"]))
        lines.append(f"| Days to the deadline ({deadline.strftime('%-d %b')}) | **{(deadline - today).days}** |")
    stacks = sorted({t["recipe"] for t in accepted})
    main = [name for name, r in recipes.items() if r.get("role") == "main"]
    missing = [name for name in main if name not in stacks]
    lines += [
        f"| Accepted tasks | **{len(accepted)}**" + (f" of {target} wanted" if target else "") + " |",
        f"| Repositories with an accepted task | {len(stacks)} of {len(recipes)}: {', '.join(stacks) or 'none'}"
        + (f". **None yet on the main repository ({', '.join(missing)})**" if missing else "") + " |",
        f"| Candidates so far | {len(accepted) + len(rejected)}: {len(accepted)} accepted, {len(rejected)} rejected |",
        f"| Model spend | **{_money(spent)}**" + (f" of {_money(cap)} ({spent / cap:.0%})" if cap else "") + " |",
        f"| Container time | {container_hours:.1f} hours |", ""]

    lines += ["## Accepted tasks", "",
              "Each title opens the task's evidence card; [GALLERY.md](GALLERY.md) has all of them with the funnel. "
              "A task is accepted when the three states hold (the new tests pass with the reference, fail without the "
              "feature, and nothing that passed before breaks) and its tests catch at least 80% of deliberately wrong "
              "versions of the reference. \"Hunter\" counts the wrong versions written by a model that had read the "
              "tests: caught at first → caught after the test writer's strengthening round.", ""]
    if accepted:
        lines += ["| Task | Repository | Fail without the feature | Still passing | Wrong versions caught | Hunter | Cost |",
                  "|---|---|---|---|---|---|---|"]
        lines += [f"| [{_cell(t['title'])}](output/tasks/{t['id']}/CARD.md) | {t['recipe']} | {t['fail_to_pass']} | "
                  f"{t['pass_to_pass']} | {t['grid']} | {t['hunter']} | {_money(t['cost'])} |" for t in accepted]
    else:
        lines.append("None yet.")
    lines += ["", "## Rejected candidates", ""]
    if rejected:
        lines += ["| Candidate | Repository | Stopped at | Why |", "|---|---|---|---|"]
        lines += [f"| {_cell(t['title'])} | {t['recipe']} | {_cell(t['stage'].replace('_', ' '))} | {_cell(_short(t['reason']))} |"
                  for t in rejected]
    else:
        lines.append("None.")

    lines += ["", "## By repository", "", "| Repository | Stack | Role | Candidates | Accepted | Model cost |", "|---|---|---|---|---|---|"]
    for name, r in recipes.items():
        mine = [t for t in accepted + rejected if t["recipe"] == name]
        lines.append(f"| {name} | {_cell(r.get('stack', ''))} | {_cell(r.get('role', ''))} | {len(mine)} | "
                     f"{sum(t in accepted for t in mine)} | {_money(sum(t['cost'] for t in mine))} |")
    if by_model:
        lines += ["", "Spend by model: " + "; ".join(f"`{m}` {_money(v)}" for m, v in sorted(by_model.items(), key=lambda kv: -kv[1])) + "."]

    milestones = plan.get("milestone") or []
    if milestones:
        done = sum(m.get("state") == "done" for m in milestones)
        lines += ["", "## Roadmap", "", f"{done} of {len(milestones)} milestones done.", "",
                  "| By | Milestone | State | Note |", "|---|---|---|---|"]
        lines += [f"| {_cell(m.get('due', ''))} | {_cell(m.get('name', ''))} | {STATE_MARK.get(m.get('state'), m.get('state', ''))} | "
                  f"{_cell(m.get('note', ''))} |" for m in milestones]
    waiting = [i for i in plan.get("owner_item") or [] if i.get("state") != "done"]
    lines += ["", "## Waiting on the owner", ""]
    lines += [f"- **{_cell(i.get('item', ''))}**" + (f" (by {i['due']})" if i.get("due") else "") for i in waiting] or ["Nothing."]
    problems = plan.get("problem") or []
    lines += ["", "## Open problems", ""]
    lines += [f"- {_cell(p.get('text', ''))}" for p in problems] or ["None recorded."]
    lines += ["", "## Where to look", "",
              "- Every accepted task with its evidence card, and the funnel: [GALLERY.md](GALLERY.md)",
              "- Detail and reasoning: [docs/STATUS.md](docs/STATUS.md) · decisions: [docs/DECISIONS.md](docs/DECISIONS.md)",
              "- Each task's evidence: `output/tasks/<id>/validation/evidence.json`",
              "- Every model call and its cost: [ledger/ledger.jsonl](ledger/ledger.jsonl)",
              "- To start a run: the repository's **Actions** tab → **Task factory** → **Run workflow**", ""]
    return "\n".join(lines)


def write(root: Path, out: Path | None = None) -> Path:
    """The dashboard, the gallery and every evidence card."""
    from .cards import write_all

    write_all(root)
    out = out or root / "DASHBOARD.md"
    out.write_text(build(root))
    return out
