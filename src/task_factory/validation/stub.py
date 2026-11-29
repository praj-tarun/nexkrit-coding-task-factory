"""The stub control: a version of the reference that defines every new name and does nothing.

A new test can fail without the feature only because a name it uses does not exist yet (an import error,
an AttributeError, a 404 for a route that is not registered). Such a test proves that the name exists,
not that it behaves as the ticket asks. The stub keeps the reference's names, signatures and wiring and
takes out its logic:

- a function or method the reference adds gets an empty body (`return None`);
- a function or method the reference changes gets its body from the base commit back;
- everything else (imports, class statements, constants, URL tables, non-Python files) stays as the
  reference wrote it, so that every name a test can reach still exists.

A fail-to-pass test that passes against the stub checks only that the names exist, and does not count as
fail-to-pass. Built for Python only: other languages need a parser of their own.
"""

from __future__ import annotations

import ast

STUB_BODY = "return None"

Defs = dict[str, ast.FunctionDef | ast.AsyncFunctionDef]


def _functions(tree: ast.Module) -> Defs:
    """Every function and method by qualified name ("Class.method"), not looking inside function bodies."""
    out: Defs = {}

    def walk(nodes, prefix):
        for node in nodes:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                out.setdefault(prefix + node.name, node)  # a redefinition keeps the first, as a reader would
            elif isinstance(node, ast.ClassDef):
                walk(node.body, f"{prefix}{node.name}.")
            elif isinstance(node, (ast.If, ast.Try)):  # `if TYPE_CHECKING:` blocks, guarded imports
                for block in ("body", "orelse", "finalbody"):
                    walk(getattr(node, block, []), prefix)
                for handler in getattr(node, "handlers", []):
                    walk(handler.body, prefix)

    walk(tree.body, "")
    return out


class _Source:
    """Turns the AST's (line, UTF-8 byte column) positions into offsets in the text."""

    def __init__(self, text: str):
        self.text = text
        self.lines = text.splitlines(keepends=True)
        self.starts = [0]
        for line in self.lines:
            self.starts.append(self.starts[-1] + len(line))

    def offset(self, lineno: int, col: int) -> int:
        line = self.lines[lineno - 1] if lineno - 1 < len(self.lines) else ""
        return self.starts[lineno - 1] + len(line.encode()[:col].decode(errors="ignore"))

    def body_span(self, fn) -> tuple[int, int]:
        first, last = fn.body[0], fn.body[-1]
        return self.offset(first.lineno, first.col_offset), self.offset(last.end_lineno, last.end_col_offset)

    def body_text(self, fn) -> str:
        start, end = self.body_span(fn)
        return self.text[start:end]


def _reindent(body: str, old_indent: int, new_indent: int) -> str:
    """A body cut from its first statement on: the first line carries no indent, the others carry the old one."""
    first, *rest = body.split("\n")
    lines = []
    for line in rest:
        stripped = line[old_indent:] if line[:old_indent].strip() == "" else line.lstrip()
        lines.append((" " * new_indent + stripped) if stripped.strip() else "")
    return "\n".join([first] + lines)


def python_stub(before: str | None, after: str) -> str | None:
    """The stub of one Python file: `after` (the reference) with new functions emptied and changed ones put
    back to `before` (the base commit). None when either version does not parse, or the stub would not."""
    try:
        new_tree = ast.parse(after)
        old_tree = ast.parse(before) if before is not None else ast.Module(body=[], type_ignores=[])
    except SyntaxError:
        return None
    new_src, old_src = _Source(after), _Source(before or "")
    old_defs = _functions(old_tree)
    edits: list[tuple[int, int, str]] = []
    for name, fn in _functions(new_tree).items():
        start, end = new_src.body_span(fn)
        old = old_defs.get(name)
        if old is None:
            edits.append((start, end, STUB_BODY))
            continue
        old_body = old_src.body_text(old)
        if ast.dump(ast.Module(body=old.body, type_ignores=[])) == ast.dump(ast.Module(body=fn.body, type_ignores=[])):
            continue  # unchanged by the reference
        edits.append((start, end, _reindent(old_body, old.body[0].col_offset, fn.body[0].col_offset)))
    # Methods sit inside classes, never inside other collected functions, so the spans do not overlap.
    text = after
    for start, end, replacement in sorted(edits, reverse=True):
        text = text[:start] + replacement + text[end:]
    try:
        ast.parse(text)
    except SyntaxError:
        return None
    return text


def stub_files(before: dict[str, str | None], reference: dict[str, str | None]) -> tuple[dict[str, str | None], str]:
    """The stub of every file the reference touches, and an empty reason; or ({}, why no stub could be built).

    Python files are stubbed; other files keep the reference's version (a template or a setting is wiring,
    and a test that reaches it through a stubbed function sees nothing of its behaviour).
    """
    python = [p for p in reference if p.endswith(".py") and reference[p] is not None]
    if not python:
        return {}, "the reference changes no Python file; the stub is only built for Python so far"
    out = dict(reference)
    for path in python:
        stub = python_stub(before.get(path), reference[path])
        if stub is None:
            return {}, f"no stub could be built for {path}"
        out[path] = stub
    return out, ""
