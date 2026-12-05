"""The reviewer panel inside the pipeline (decision 4), on a model family other than the generator's.

Four reviewers read each accepted package, and a fifth reads the set:

    product owner       instruction.md and the repository files the feature concerns
    test engineer       instruction.md, the tests and a summary of the evidence; never the reference solution
    repo maintainer     instruction.md, the reference solution and the repository files it changes
    benchmark auditor   everything in the package
    variation curator   every task's instruction and the size and place of its change

Their instructions are the persona files in .claude/agents/, the same ones the Claude Code panel used, so one
definition serves two model families. The panel advises: it writes review/panel.md and review/panel.json in each
package and never moves, edits, accepts or rejects one. Every call is priced and counted against the spending cap.
"""

from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path

from ..agents.loop import metered_chat
from ..llm.client import ModelClient, ToolSpec
from ..repo import diff as diffs

PERSONAS = ("task-product-owner", "task-test-engineer", "task-repo-maintainer", "task-benchmark-auditor")
CURATOR = "task-variation-curator"
TITLES = {"task-product-owner": "Product owner", "task-test-engineer": "Test engineer",
          "task-repo-maintainer": "Repository maintainer", "task-benchmark-auditor": "Benchmark auditor",
          CURATOR: "Variation curator"}
VERDICTS = ["no concerns", "minor concerns", "serious concerns", "cannot judge"]
FILE_LIMIT = 40_000  # characters of one repository file given to a reviewer
_STR = {"type": "string"}

RUN_NOTE = """

## How this review runs

You are one reviewer of an automated panel inside the task factory. You cannot open files or run anything in this
run: everything you may read is in the message, and nothing else. Do not ask for more. Write "not checked" for
what the material does not let you judge. Report once, through the submit_review tool."""

SUBMIT_REVIEW = ToolSpec("submit_review", "Submit your review of the task package.", {
    "type": "object", "required": ["verdict", "findings", "not_checked"],
    "properties": {
        "verdict": {"type": "string", "enum": VERDICTS},
        "findings": {"type": "array", "maxItems": 7, "items": {
            "type": "object", "required": ["finding", "citation", "why", "fix", "basis"],
            "properties": {"finding": _STR, "citation": _STR, "why": _STR, "fix": _STR,
                           "basis": {"type": "string", "enum": ["observed", "inferred"]}}}},
        "not_checked": _STR,
        "for_other_reviewers": {"type": "array", "items": _STR}}})

SUBMIT_SET_REVIEW = ToolSpec("submit_review", "Submit your review of the task set.", {
    "type": "object", "required": ["verdict", "tasks", "too_similar", "missing", "summary"],
    "properties": {
        "verdict": {"type": "string", "enum": VERDICTS},
        "tasks": {"type": "array", "items": {"type": "object", "required": ["task", "behaviour", "closest"],
                                             "properties": {"task": _STR, "behaviour": _STR, "area": _STR,
                                                            "closest": _STR}}},
        "too_similar": {"type": "array", "items": _STR},
        "missing": {"type": "array", "items": _STR},
        "summary": _STR}})


def persona(name: str, agents_dir: Path) -> str:
    """The persona's instructions: its .claude/agents file without the front matter."""
    text = (agents_dir / f"{name}.md").read_text(encoding="utf-8")
    text = re.sub(r"\A---\n.*?\n---\n", "", text.replace("\r\n", "\n"), count=1, flags=re.S)
    return text.strip() + RUN_NOTE


def _read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def _repo_files(repo: Path | None, paths: list[str]) -> str:
    """The base commit's version of each path, as far as the reviewer may see it."""
    if repo is None:
        return "(repository files not provided)"
    out = []
    for rel in paths:
        text = _read(repo / rel)
        if not text:
            out.append(f"=== {rel} === (not in the base commit: a new file)")
            continue
        cut = f"\n[... cut at {FILE_LIMIT} characters]" if len(text) > FILE_LIMIT else ""
        out.append(f"=== {rel} (base commit) ===\n{text[:FILE_LIMIT]}{cut}")
    return "\n\n".join(out)


def evidence_summary(evidence: dict, with_reference: bool) -> str:
    """The evidence as a reviewer needs it. Without the reference: no wrong-version `change` fields, since
    they quote the reference's code."""
    g = evidence.get("grading") or {}
    states = [f"- {s.get('name')}: expected {s.get('expected')}, got {s.get('actual')}, counts {s.get('counts')}"
              for s in evidence.get("states", [])]
    lines = ["Three-state check (each state in a fresh container, network off, graded per test):", *states,
             f"Fail-to-pass tests ({len(g.get('fail_to_pass', []))}): " + ", ".join(g.get("fail_to_pass", [])[:60]),
             f"New tests that pass with and without the feature (guard tests): "
             f"{len(g.get('new_passing_without_feature', []))}",
             f"Existing tests that keep passing: {g.get('pass_to_pass')}",
             f"Regressions: {g.get('regressions')}", f"Warnings: {g.get('warnings')}"]
    wv = evidence.get("wrong_versions") or {}
    if wv:
        lines.append(f"Wrong-version grid: {wv.get('caught')} of {(wv.get('caught') or 0) + (wv.get('survived') or 0)} "
                     f"caught; by kind {json.dumps(wv.get('by_kind'))}")
        for v in wv.get("versions", []):
            if v.get("outcome") != "survived":
                continue
            item = f"- survivor {v.get('id')} ({v.get('kind')}): {v.get('description') or ''}"
            if with_reference:
                item += f"; change: {v.get('change')}"
            lines.append(item)
    return "\n".join(lines)


def material(name: str, pkg: Path, repo: Path | None) -> str:
    instruction = _read(pkg / "instruction.md")
    solution = _read(pkg / "solution" / "solution.diff")
    tests = _read(pkg / "tests" / "tests.diff")
    evidence = json.loads(_read(pkg / "validation" / "evidence.json") or "{}")
    parts = [f"Task package: {pkg.name}", f"instruction.md:\n\n{instruction}"]
    if name == "task-product-owner":
        parts.append("Repository files the feature concerns:\n\n" + _repo_files(repo, diffs.files(solution)))
    elif name == "task-test-engineer":
        parts += [f"tests/tests.diff:\n\n{tests}", "validation/evidence.json, summarised:\n\n" + evidence_summary(evidence, False),
                  "Existing test files the new tests change or sit beside:\n\n" + _repo_files(repo, diffs.files(tests))]
    elif name == "task-repo-maintainer":
        parts += [f"solution/solution.diff:\n\n{solution}",
                  "Repository files the solution changes:\n\n" + _repo_files(repo, diffs.files(solution))]
    else:  # benchmark auditor: everything
        parts += [f"solution/solution.diff:\n\n{solution}", f"tests/tests.diff:\n\n{tests}",
                  "validation/evidence.json, summarised:\n\n" + evidence_summary(evidence, True),
                  "Repository files the solution changes:\n\n" + _repo_files(repo, diffs.files(solution))]
    return "\n\n---\n\n".join(parts)


def _one(client: ModelClient, system: str, prompt: str, tool: ToolSpec, *, budget, role: str, task_id: str,
         max_tokens: int) -> dict:
    reply = metered_chat(client, system, [{"role": "user", "content": prompt}], [tool], max_tokens,
                         budget=budget, role=role, task_id=task_id)
    for call in reply.tool_calls:
        if call.name == tool.name and isinstance(call.arguments, dict):
            return {**call.arguments, "model": client.model, "cost_usd": reply.usage.cost_usd}
    return {"verdict": "cannot judge", "findings": [], "not_checked": "the reviewer gave no structured report",
            "reply": reply.text[:1500], "model": client.model, "cost_usd": reply.usage.cost_usd}


def review_package(client: ModelClient, pkg: Path, repo: Path | None, agents_dir: Path, *, budget,
                   max_tokens: int = 16000) -> dict:
    reviews = {}
    for name in PERSONAS:
        reviews[name] = _one(client, persona(name, agents_dir), material(name, pkg, repo), SUBMIT_REVIEW,
                             budget=budget, role=f"panel:{name}", task_id=pkg.name, max_tokens=max_tokens)
    record = {"task_id": pkg.name, "reviewed_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
              "model": client.model, "advisory_only": True, "reviews": reviews}
    out = pkg / "review"
    out.mkdir(exist_ok=True)
    (out / "panel.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    (out / "panel.md").write_text(panel_markdown(record), encoding="utf-8")
    return record


def panel_markdown(record: dict) -> str:
    cost = sum(r.get("cost_usd", 0) for r in record["reviews"].values())
    lines = [f"# Reviewer panel brief: {record['task_id']}", "",
             f"**Reviewed:** {record['reviewed_at'][:10]}, by four reviewer personas (`.claude/agents/`) running on "
             f"`{record['model']}`, a different model family from the generator. Model cost ${cost:.3f}. "
             "Advisory only: the owner decides. Nothing in the package was changed by the panel.", "",
             "| Reviewer | Verdict |", "|---|---|"]
    lines += [f"| {TITLES[n]} | {r.get('verdict', 'cannot judge')} |" for n, r in record["reviews"].items()]
    for name, r in record["reviews"].items():
        lines += ["", f"## {TITLES[name]}: {r.get('verdict', 'cannot judge')}", ""]
        for i, f in enumerate(r.get("findings") or [], 1):
            lines.append(f"{i}. **{f.get('finding', '').strip()}** ({f.get('basis', '')}) "
                         f"Where: {f.get('citation', '')}. Why: {f.get('why', '')} Fix: {f.get('fix', '')}")
        if not r.get("findings"):
            lines.append("No findings.")
        if r.get("not_checked"):
            lines += ["", f"*Not checked:* {r['not_checked']}"]
        for note in r.get("for_other_reviewers") or []:
            lines.append(f"- For other reviewers: {note}")
        if r.get("reply"):
            lines += ["", f"*Unstructured reply:* {r['reply']}"]
    return "\n".join(lines) + "\n"


def review_set(client: ModelClient, pkgs: list[Path], agents_dir: Path, out: Path, *, budget,
               max_tokens: int = 16000) -> dict:
    blocks = []
    for pkg in pkgs:
        solution = _read(pkg / "solution" / "solution.diff")
        _, added, removed = diffs.size(solution)
        meta = _read(pkg / "task.toml")
        kind = re.search(r'^type = "(.*)"', meta, re.M)
        blocks.append(f"### {pkg.name} (type {kind.group(1) if kind else '?'}; the reference changes "
                      f"{', '.join(diffs.files(solution))}: +{added} -{removed} lines)\n\n{_read(pkg / 'instruction.md')}")
    prompt = f"The set has {len(pkgs)} tasks.\n\n" + "\n\n---\n\n".join(blocks)
    result = _one(client, persona(CURATOR, agents_dir), prompt, SUBMIT_SET_REVIEW, budget=budget,
                  role=f"panel:{CURATOR}", task_id="set", max_tokens=max_tokens)
    record = {"reviewed_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "model": client.model,
              "tasks": [p.name for p in pkgs], "review": result}
    lines = [f"# Variation review of the task set", "",
             f"**Reviewed:** {record['reviewed_at'][:10]} by the variation-curator persona on `{client.model}`. "
             f"Advisory only. **Verdict:** {result.get('verdict')}", "", "| Task | Behaviour | Area | Closest |",
             "|---|---|---|---|"]
    lines += [f"| {t.get('task')} | {t.get('behaviour')} | {t.get('area', '')} | {t.get('closest')} |"
              for t in result.get("tasks") or []]
    lines += ["", "**Too similar:** " + ("; ".join(result.get("too_similar") or []) or "none"), "",
              "**Missing kinds of task:** " + ("; ".join(result.get("missing") or []) or "none named"), "",
              str(result.get("summary", "")), ""]
    out.parent.mkdir(parents=True, exist_ok=True)
    out.with_suffix(".json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    out.write_text("\n".join(lines), encoding="utf-8")
    return record
