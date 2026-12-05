"""The progress page: DASHBOARD.md, generated from what is on disk.

Nothing on the page is typed by hand. Tasks and rejections come from output/, costs from the ledger, and the
roadmap, the owner's open items and the open problems from docs/roadmap.toml. The factory workflow rebuilds
the page after every run, so it shows the state of the branch it is read on.
"""

from __future__ import annotations

from datetime import date, datetime, timezone
from pathlib import Path

from .cards import Loaded, cell, judged, load_all, read_toml, short, write_all

STATE_MARK = {"done": "✅ done", "in_progress": "🔄 in progress", "todo": "⬜ to do", "blocked": "⛔ blocked"}


def _money(value: float) -> str:
    return f"${value:.2f}"


def _row(t: dict) -> dict:
    """The dashboard's figures for one task, from the dict cards.load_task builds."""
    grading, grid = t["evidence"].get("grading") or {}, t["evidence"].get("wrong_versions") or {}
    before = ((grid.get("before_strengthening") or {}).get("by_kind") or {}).get("targeted") or {}
    after = (grid.get("by_kind") or {}).get("targeted") or {}
    made, hardened = t["record"], t["hardening"]
    return {
        "id": t["id"], "title": t["title"], "recipe": t["recipe"],
        "fail_to_pass": len(grading.get("fail_to_pass") or []),
        "pass_to_pass": grading.get("pass_to_pass"),
        "grid": f"{grid['caught']} of {judged(grid)}" if grid else "not run",
        "hunter": (f"{before.get('caught', 0)} → {after.get('caught', 0)} of {after.get('caught', 0) + after.get('survived', 0)}"
                   if after else "not run"),
        "cost": t["totals"]["cost_usd"],
        "stage": hardened.get("stage") or made.get("stage") or "",
        "reason": hardened.get("reason") or made.get("reason") or "",
    }


def build(root: Path, today: date | None = None, stamp: str | None = None, loaded: Loaded | None = None) -> str:
    """The whole page as Markdown."""
    today = today or datetime.now(timezone.utc).date()
    stamp = stamp or datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    plan = read_toml(root / "docs" / "roadmap.toml")
    project = plan.get("project") or {}
    loaded = loaded or load_all(root)
    recipes, events, spent = loaded.recipes, loaded.ledger.events, loaded.ledger.spent()
    accepted, rejected = [_row(t) for t in loaded.accepted], [_row(t) for t in loaded.rejected]
    failed = [_row(t) for t in loaded.failed_recheck]
    by_model: dict[str, float] = {}
    for e in events:
        if e.get("kind") in ("model_call", "model_failure"):
            by_model[e.get("model", "?")] = by_model.get(e.get("model", "?"), 0.0) + e.get("cost_usd", 0.0)
    container_hours = sum(e.get("seconds", 0.0) for e in events if e.get("kind") == "container_run") / 3600

    cap, target = float(project.get("budget_usd") or 0), int(project.get("target_tasks") or 0)
    lines = [f"# {project.get('name', 'Project')}: progress", "",
             f"*Generated {stamp} by `task-factory dashboard`. Do not edit this page: it is rebuilt from `output/`, "
             "`ledger/` and `docs/roadmap.toml` after every factory run.*", "", "## At a glance", "", "| | |", "|---|---|"]
    if project.get("deadline"):
        deadline = date.fromisoformat(str(project["deadline"]))
        lines.append(f"| Days to the deadline ({deadline.day} {deadline.strftime('%b')}) | **{(deadline - today).days}** |")
    stacks = sorted({t["recipe"] for t in accepted})
    main = [name for name, r in recipes.items() if r.get("role") == "main"]
    missing = [name for name in main if name not in stacks]
    lines += [
        f"| Accepted tasks | **{len(accepted)}**" + (f" of {target} wanted" if target else "") + " |",
        f"| Repositories with an accepted task | {len(stacks)} of {len(recipes)}: {', '.join(stacks) or 'none'}"
        + (f". **None yet on the main repository ({', '.join(missing)})**" if missing else "") + " |",
        f"| Candidates so far | {len(accepted) + len(rejected) + len(failed)}: {len(accepted)} accepted, "
        + (f"{len(failed)} failed a later re-check, " if failed else "") + f"{len(rejected)} rejected |",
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
        lines += [f"| [{cell(t['title'])}](output/tasks/{t['id']}/CARD.md) | {t['recipe']} | {t['fail_to_pass']} | "
                  f"{t['pass_to_pass']} | {t['grid']} | {t['hunter']} | {_money(t['cost'])} |" for t in accepted]
    else:
        lines.append("None yet.")
    if failed:
        lines += ["", "Not counted: " + ", ".join(f"[{cell(t['title'])}](output/tasks/{t['id']}/CARD.md)" for t in failed)
                  + ". Accepted when made, then a later re-check failed; the card says why."]
    lines += ["", "## Rejected candidates", ""]
    if rejected:
        lines += ["| Candidate | Repository | Stopped at | Why |", "|---|---|---|---|"]
        lines += [f"| {cell(t['title'])} | {t['recipe']} | {cell(t['stage'].replace('_', ' '))} | {cell(short(t['reason'], 150))} |"
                  for t in rejected]
    else:
        lines.append("None.")

    lines += ["", "## By repository", "", "| Repository | Stack | Role | Candidates | Accepted | Model cost |", "|---|---|---|---|---|---|"]
    for name, r in recipes.items():
        mine = [t for t in accepted + rejected + failed if t["recipe"] == name]
        lines.append(f"| {name} | {cell(r.get('stack', ''))} | {cell(r.get('role', ''))} | {len(mine)} | "
                     f"{sum(t in accepted for t in mine)} | {_money(sum(t['cost'] for t in mine))} |")
    if by_model:
        lines += ["", "Spend by model: " + "; ".join(f"`{m}` {_money(v)}" for m, v in sorted(by_model.items(), key=lambda kv: -kv[1])) + "."]

    milestones = plan.get("milestone") or []
    if milestones:
        done = sum(m.get("state") == "done" for m in milestones)
        lines += ["", "## Roadmap", "", f"{done} of {len(milestones)} milestones done.", "",
                  "| By | Milestone | State | Note |", "|---|---|---|---|"]
        lines += [f"| {cell(m.get('due', ''))} | {cell(m.get('name', ''))} | {STATE_MARK.get(m.get('state'), m.get('state', ''))} | "
                  f"{cell(m.get('note', ''))} |" for m in milestones]
    waiting = [i for i in plan.get("owner_item") or [] if i.get("state") != "done"]
    lines += ["", "## Waiting on the owner", ""]
    lines += [f"- **{cell(i.get('item', ''))}**" + (f" (by {i['due']})" if i.get("due") else "") for i in waiting] or ["Nothing."]
    problems = plan.get("problem") or []
    lines += ["", "## Open problems", ""]
    lines += [f"- {cell(p.get('text', ''))}" for p in problems] or ["None recorded."]
    lines += ["", "## Where to look", "",
              "- Every accepted task with its evidence card, and the funnel: [GALLERY.md](GALLERY.md)",
              "- Detail and reasoning: [docs/STATUS.md](docs/STATUS.md) · decisions: [docs/DECISIONS.md](docs/DECISIONS.md)",
              "- Each task's evidence: `output/tasks/<id>/validation/evidence.json`",
              "- Every model call and its cost: [ledger/ledger.jsonl](ledger/ledger.jsonl)",
              "- To start a run: the repository's **Actions** tab → **Task factory** → **Run workflow**", ""]
    return "\n".join(lines)


def write(root: Path, out: Path | None = None) -> Path:
    """The dashboard, the gallery and every evidence card."""
    loaded = load_all(root)
    write_all(root, loaded)
    out = out or root / "DASHBOARD.md"
    out.write_text(build(root, loaded=loaded))
    return out
