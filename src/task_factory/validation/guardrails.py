"""Cheap checks on a package before anything runs: is the answer in the ticket, and is there an answer at all.

- Instruction leakage: lines of the reference that appear word for word in the ticket. The ticket's
  Interface section is meant to name signatures, routes and exact messages, so declarations, imports,
  bare strings and short lines do not count; a line of logic does.
- Trivial reference: a solution that changes fewer than MIN_CODE_LINES lines of code, or only comments,
  blank lines and indentation. Such a task tests nothing a solver has to work out. A line that is only a
  string counts as code here: SQL is often written that way, and a changed query is a changed rule.
"""

from __future__ import annotations

import re

from ..repo.diff import changed_lines

MIN_CODE_LINES = 3
MIN_LEAK_CHARS = 20  # shorter lines (`return True`, `}`, `else:`) appear in any ticket that shows code
LEAK_LINES_TO_REJECT = 2  # one shared line can be chance; two are a pasted answer

_DECLARATION = re.compile(
    r"^(@|def |async def |class |import |from \S+ import |export |module\.exports|require\(|const \w+ = require\(|"
    r"(public|private|protected|static|final|abstract|interface|enum|package)\b|function\s+\w+\s*\()")
# What a comment line starts with, in the recipes' languages and templates ("*/" is covered by "*").
COMMENT_PREFIXES = ("#", "//", "/*", "*", "<!--", '"""', "'''", "{#")
_STRING_ONLY = re.compile(r"""^[rbuf]*(["'`]).*\1[,;]?$""")


def _norm(text: str) -> str:
    return " ".join(text.split())


def is_code_line(line: str) -> bool:
    """Not blank and not a comment."""
    s = line.strip()
    return bool(s) and not s.startswith(COMMENT_PREFIXES)


def _is_code(line: str, strings: bool = False) -> bool:
    """Not blank and not a comment; with strings=False, not a bare string either."""
    return is_code_line(line) and (strings or not _STRING_ONLY.match(line.strip()))


def leaked_lines(instruction: str, solution_diff: str) -> list[str]:
    """Added lines of logic in the reference that the ticket contains word for word (whitespace ignored)."""
    ticket = _norm(instruction)
    out = []
    for line in changed_lines(solution_diff):
        s = _norm(line)
        if len(s) < MIN_LEAK_CHARS or not _is_code(s) or _DECLARATION.match(s):
            continue
        if s in ticket and s not in out:
            out.append(s)
    return out


def trivial_change(solution_diff: str) -> str | None:
    """Why the reference is too small to be a task, or None."""
    added = [_norm(line) for line in changed_lines(solution_diff, "+") if _is_code(line, strings=True)]
    removed = [_norm(line) for line in changed_lines(solution_diff, "-") if _is_code(line, strings=True)]
    # A line moved or only re-indented is no change; count what is new on each side.
    changed = len([s for s in added if s not in removed]) + len([s for s in removed if s not in added])
    if changed == 0:
        return "the reference changes only comments, blank lines or indentation"
    if changed < MIN_CODE_LINES:
        return f"the reference changes only {changed} line(s) of code (at least {MIN_CODE_LINES} required)"
    return None


_GITLINK = re.compile(r"^(new file mode 160000|deleted file mode 160000|index \S+ 160000|Subproject commit )",
                      re.MULTILINE)


def gitlink_problems(*diffs: str) -> list[str]:
    """A nested repository (a gitlink) in any diff. Host git would step into it; no task needs one."""
    if any(_GITLINK.search(d) for d in diffs):
        return ["the diff adds or changes a nested git repository (a gitlink), which is not allowed"]
    return []


def package_problems(instruction: str, solution_diff: str, tests_diff: str = "") -> list[str]:
    problems = gitlink_problems(solution_diff, tests_diff)
    leaks = leaked_lines(instruction, solution_diff)
    if len(leaks) >= LEAK_LINES_TO_REJECT:
        problems.append(f"the ticket contains {len(leaks)} line(s) of the reference word for word, e.g. "
                        f"`{leaks[0][:80]}`")
    trivial = trivial_change(solution_diff)
    if trivial:
        problems.append(trivial)
    return problems
