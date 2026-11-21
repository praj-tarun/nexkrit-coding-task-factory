"""Model roles around the wrong-version grid.

    wrong-version writer   sees the ticket and the reference; writes wrong implementations, each breaking one
                           stated requirement, and says in the ticket's words what each one does wrong
    gap hunter             the same, but it also reads the tests and aims at what they never try. Its versions
                           are an attack, not a sample: whether one really gets past is settled by running it
    survivor judge         the same role, asked about mechanical changes that got past the tests: is the
                           difference observable through the ticket's interface, and if so, what is it?
    test writer            (in pipeline.py) is then told which wrong behaviours its tests let through. It sees
                           those sentences only: no code, no diff.

The sentences are written by a role that has read the reference, so they are the one place where knowledge of
the reference can reach the test writer. They are required to describe behaviour in the ticket's vocabulary,
and every one of them is stored in the package's evidence.
"""

from __future__ import annotations

from ..agents.loop import metered_chat
from ..ledger import Budget, Ledger
from ..llm.client import ModelClient, ToolSpec
from ..validation.wrong_versions import WrongVersion

WRITER = """\
You help check the tests of a coding task. Below are the task's ticket and its reference solution. Write {n}
WRONG implementations of the ticket: each is the reference with one deliberate fault, the kind a capable but
hurried developer would ship.

Rules for each wrong version:
- It breaks exactly one numbered requirement of the ticket and gets everything else right.
- The fault is observable through the entry points named in the ticket: some input gives a different result,
  response or stored state than the ticket demands.
- The code still loads and runs. No syntax errors, no missing names.
- Spread them over different requirements. Prefer faults that sloppy tests miss: a limit that is off by one on
  either side; a limit enforced at one value but not beyond it; matching that is looser than stated (prefix,
  letter case, surrounding spaces); a rule applied in one of the places it belongs but not the other; the wrong
  one of two rules winning; something reported as done but not stored; one accepted kind of input mishandled.
- Give each as exact-text replacements in the reference files: `old` must occur exactly once in the file as
  shown below, and be as short as will stay unique.
- `description`: one sentence saying what this version does wrong, in the ticket's own words, as an input and
  the wrong outcome. Do not mention code, variable names or how it is implemented.
- `requirement`: the number of the requirement it breaks.

Call `submit_wrong_versions` once with all of them.
"""

HUNTER = """\
You are attacking the tests of a coding task. Below are the task's ticket, its reference solution and the
tests that will grade solutions. Write {n} WRONG implementations of the ticket that you expect to PASS every
one of these tests. Each will be run against the tests, so only real gaps count.

How to find gaps: go through the requirements one by one and read which inputs the tests actually send.
- A limit tested at one value past it only: enforce the limit at exactly that value and nowhere beyond.
- "Exact" matching tested only with clearly different values: match by prefix, by substring, ignoring case
  or surrounding spaces, in a way the tested values do not reveal.
- A rule tested with one kind of input (one container type, one character, one length): mishandle the others.
- A rule tested through one entry point or in one of the places it applies: break it in the other.
- Rejection tested without checking what was stored, or success tested without checking the stored state.
- Texts checked by pattern or by a fragment: change the part that is not compared.
- Combinations the tests never send together (two rules at once, an edge value with another option).

Rules for each version:
- It breaks a numbered requirement of the ticket, observably through the entry points the ticket names.
- The code still loads and runs.
- Exact-text replacements in the reference files: `old` must occur exactly once in the file as shown below.
- `description`: one sentence saying what this version does wrong, in the ticket's own words, as an input and
  the wrong outcome. Do not mention code, variable names, the tests or how it is implemented.
- `requirement`: the number of the requirement it breaks.

Call `submit_wrong_versions` once with all of them.
"""

JUDGE = """\
You help check the tests of a coding task. Below are the task's ticket, its reference solution, and a list of
small mechanical changes to the reference. Every change in the list gets past all of the task's tests.

For each change decide whether it makes the behaviour differ from what the ticket requires, in a way that can
be observed through the entry points named in the ticket.
- If it does: `observable` is true. `description`: one sentence saying what goes wrong, in the ticket's own
  words, as an input and the wrong outcome; no code, no variable names. `requirement`: the number it breaks.
- If it does not (the changed code cannot be reached, the change has no effect, or the ticket leaves that
  behaviour open): `observable` is false, and `description` says why in one sentence.

Be strict: say false only when you can explain why no input through the ticket's interface shows a difference.
Call `submit_judgements` once, with one entry per change.
"""

_STR = {"type": "string"}
SUBMIT_VERSIONS = ToolSpec("submit_wrong_versions", "Hand in the wrong implementations.", {
    "type": "object", "required": ["versions"], "additionalProperties": False,
    "properties": {"versions": {"type": "array", "items": {
        "type": "object", "required": ["requirement", "description", "edits"], "additionalProperties": False,
        "properties": {"requirement": _STR, "description": _STR, "edits": {"type": "array", "items": {
            "type": "object", "required": ["path", "old", "new"], "additionalProperties": False,
            "properties": {"path": _STR, "old": _STR, "new": _STR}}}}}}}})
SUBMIT_JUDGEMENTS = ToolSpec("submit_judgements", "Hand in one judgement per change.", {
    "type": "object", "required": ["judgements"], "additionalProperties": False,
    "properties": {"judgements": {"type": "array", "items": {
        "type": "object", "required": ["id", "observable", "description"], "additionalProperties": False,
        "properties": {"id": _STR, "observable": {"type": "boolean"}, "description": _STR, "requirement": _STR}}}}})


def _material(instruction: str, solution_diff: str, reference: dict[str, str | None]) -> str:
    files = "\n\n".join(f"=== {path} (with the reference applied) ===\n{text}"
                        for path, text in reference.items() if text is not None)
    return f"The ticket:\n\n{instruction}\n\nThe reference solution as a diff:\n\n{solution_diff}\n\n{files}"


def _one_call(client: ModelClient, system: str, prompt: str, tool: ToolSpec, key: str, *, ledger, budget, role,
              task_id, max_tokens) -> list[dict]:
    reply = metered_chat(client, system, [{"role": "user", "content": prompt}], [tool], max_tokens,
                         ledger=ledger, budget=budget, role=role, task_id=task_id)
    for call in reply.tool_calls:
        if call.name == tool.name and isinstance(call.arguments.get(key), list):
            return [item for item in call.arguments[key] if isinstance(item, dict)]
    return []


def write_wrong_versions(client: ModelClient, instruction: str, solution_diff: str, reference: dict[str, str | None],
                         n: int = 10, *, ledger: Ledger | None = None, budget: Budget | None = None,
                         task_id: str = "", max_tokens: int = 12000) -> list[dict]:
    """Proposals for `versions_from_edits`. Raises BudgetExceeded or ModelError like any model call."""
    return _one_call(client, WRITER.format(n=n), _material(instruction, solution_diff, reference), SUBMIT_VERSIONS,
                     "versions", ledger=ledger, budget=budget, role="wrong_version_writer", task_id=task_id,
                     max_tokens=max_tokens)[: n + 5]


def hunt_gaps(client: ModelClient, instruction: str, solution_diff: str, reference: dict[str, str | None],
              tests_diff: str, n: int = 10, *, ledger: Ledger | None = None, budget: Budget | None = None,
              task_id: str = "", max_tokens: int = 12000) -> list[dict]:
    """Proposals for wrong versions aimed at what the tests leave untried."""
    prompt = _material(instruction, solution_diff, reference) + f"\n\nThe task's tests, as a diff:\n\n{tests_diff}"
    return _one_call(client, HUNTER.format(n=n), prompt, SUBMIT_VERSIONS, "versions", ledger=ledger, budget=budget,
                     role="gap_hunter", task_id=task_id, max_tokens=max_tokens)[: n + 5]


def judge_survivors(client: ModelClient, instruction: str, solution_diff: str, reference: dict[str, str | None],
                    survivors: list[WrongVersion], *, ledger: Ledger | None = None, budget: Budget | None = None,
                    task_id: str = "", max_tokens: int = 8000) -> None:
    """Fill in `description`, `requirement` and `judged_unobservable` for mechanical survivors, in place."""
    if not survivors:
        return
    listing = "\n".join(f"- id {v.id}: {v.change}" for v in survivors)
    prompt = _material(instruction, solution_diff, reference) + "\n\nChanges that get past every test:\n" + listing
    by_id = {v.id: v for v in survivors}
    for j in _one_call(client, JUDGE, prompt, SUBMIT_JUDGEMENTS, "judgements", ledger=ledger, budget=budget,
                       role="survivor_judge", task_id=task_id, max_tokens=max_tokens):
        v = by_id.get(str(j.get("id", "")).strip())
        if v is None:
            continue
        v.description = str(j.get("description", "")).strip()
        v.requirement = str(j.get("requirement", "") or "").strip()
        v.judged_unobservable = j.get("observable") is False
