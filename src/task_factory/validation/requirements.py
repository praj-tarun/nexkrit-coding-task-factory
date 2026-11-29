"""The requirement-to-test map: which tests are shown to check each numbered requirement of the ticket.

Built from the wrong-version grid, not from test names. A model-written wrong version is told which
requirement to break; the tests that fail against it are the tests shown to check that requirement.
For each requirement:

- covered: every wrong version aimed at it was caught (or judged unobservable through the interface);
- partly covered: some were caught and some got past the tests;
- gap: wrong versions aimed at it got past the tests and none was caught;
- no evidence: no wrong version was aimed at it, so the grid says nothing either way.

Mechanical wrong versions (a hunk left out, a changed operator) name no requirement and are not used.
"""

from __future__ import annotations

import re

_SECTION = re.compile(r"^##\s+Requirements\s*$", re.MULTILINE)
_ITEM = re.compile(r"^\s*(\d+)\.\s+(.*)$")


def requirements(instruction: str) -> list[tuple[int, str]]:
    """The numbered requirements under the ticket's "## Requirements" heading, continuation lines joined."""
    match = _SECTION.search(instruction)
    if not match:
        return []
    part = instruction[match.end():].split("\n## ", 1)[0]
    out: list[tuple[int, str]] = []
    for line in part.splitlines():
        item = _ITEM.match(line)
        if item:
            out.append((int(item.group(1)), item.group(2).strip()))
        elif out and line.strip():
            n, text = out[-1]
            out[-1] = (n, f"{text} {line.strip()}")
    return out


def _numbers(label: str, known: set[int]) -> set[int]:
    """The requirement numbers a wrong version names: "2", "Requirement 2", "2 and 3"; never "5,000"."""
    return {int(n) for n in re.findall(r"(?<![\d,.])\d+(?![\d,.]\d)", label or "") if int(n) in known}


def requirement_map(instruction: str, grid: dict | None) -> list[dict]:
    reqs = requirements(instruction)
    known = {n for n, _ in reqs}
    rows = {n: {"n": n, "text": text, "versions": 0, "caught": 0, "got_past": 0, "judged_unobservable": 0,
                "tests": set()} for n, text in reqs}
    for v in (grid or {}).get("versions") or []:
        if v.get("outcome") not in ("caught", "survived"):
            continue  # a version that could not be run says nothing
        for n in _numbers(v.get("requirement", ""), known):
            row = rows[n]
            row["versions"] += 1
            if v["outcome"] == "caught":
                row["caught"] += 1
                row["tests"].update(v.get("caught_by") or [])
            elif v.get("judged_unobservable"):
                row["judged_unobservable"] += 1
            else:
                row["got_past"] += 1
    out = []
    for n, _ in reqs:
        row = rows[n]
        if not row["versions"]:
            status = "no evidence"
        elif row["got_past"] and row["caught"]:
            status = "partly covered"
        elif row["got_past"]:
            status = "gap"
        elif row["caught"]:
            status = "covered"
        else:
            status = "no evidence"  # only versions judged unobservable
        out.append({**row, "tests": sorted(row["tests"]), "status": status})
    return out
