"""One reader for unified diffs, so every check sees the same files and the same changed lines.

A file counts as touched when it appears on either side: `--- a/x` as well as `+++ b/x`, so a deleted file
(`+++ /dev/null`) and the source of a rename are touched files too. Hunk bodies are read by the line counts
in their `@@` headers, so a changed line that happens to start with `---` or `+++` is still a changed line.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

_HUNK = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")


@dataclass
class Hunk:
    old_start: int
    old_len: int
    lines: list[str]  # with their leading " ", "+" or "-"

    @property
    def added(self) -> list[str]:
        return [line[1:] for line in self.lines if line.startswith("+")]


@dataclass
class FileDiff:
    old: str | None = None  # path before the change; None for a new file
    new: str | None = None  # path after the change; None for a deleted file
    hunks: list[Hunk] = field(default_factory=list)


_ESCAPES = {"a": "\a", "b": "\b", "f": "\f", "n": "\n", "r": "\r", "t": "\t", "v": "\v", '"': '"', "\\": "\\"}


def _unquote(text: str) -> tuple[str, str]:
    """(one path as written by git, the text after it). Git quotes unusual paths C-style, with octal bytes."""
    if not text.startswith('"'):
        path, _, rest = text.partition(" ")
        return path, rest
    raw, i = bytearray(), 1
    while i < len(text) and text[i] != '"':
        c = text[i]
        if c == "\\" and i + 1 < len(text):
            nxt = text[i + 1]
            if nxt in "01234567":
                raw.append(int(text[i + 1:i + 4], 8))
                i += 4
                continue
            raw += _ESCAPES.get(nxt, nxt).encode()
            i += 2
            continue
        raw += c.encode()
        i += 1
    return raw.decode(errors="replace"), text[i + 1:].lstrip(" ")


def _strip(path: str) -> str | None:
    if path == "/dev/null":
        return None
    return path[2:] if path.startswith(("a/", "b/")) else path


def _path(header: str) -> str | None:
    """The path of a `---` or `+++` line (after the marker)."""
    if header.startswith('"'):
        return _strip(_unquote(header)[0])
    return _strip(header.split("\t", 1)[0].rstrip())


def _name(text: str) -> str:
    """A path on a `rename from`/`rename to` line: no a/ or b/ prefix, maybe quoted."""
    return _unquote(text)[0] if text.startswith('"') else text.rstrip()


def _header_paths(rest: str) -> tuple[str | None, str | None]:
    """old and new paths from the text after `diff --git `. Unquoted paths with spaces are split in the middle,
    which is right when old and new are the same (the only case without `---`/`rename` lines to correct it)."""
    if rest.startswith('"'):
        old, rest = _unquote(rest)
        return _strip(old), _strip(_unquote(rest)[0]) if rest else None
    if ' "' in rest:  # a plain old path and a quoted new one
        old, _, new = rest.partition(' "')
        return _strip(old), _strip(_unquote('"' + new)[0])
    half = len(rest) // 2
    if rest[half:half + 3] == " b/" and rest[:half][2:] == rest[half + 3:]:
        return _strip(rest[:half]), _strip(rest[half + 1:])
    old, _, new = rest.partition(" b/")
    return _strip(old), _strip("b/" + new) if new else None


def parse(diff_text: str) -> list[FileDiff]:
    """Every file section of a unified diff, in order."""
    out: list[FileDiff] = []
    current: FileDiff | None = None
    seen_old = False  # a `---` line was read for the current section
    old_left = new_left = 0
    # Not splitlines(): a form feed or a U+2028 inside a changed line is not a line break.
    for line in diff_text.removesuffix("\n").split("\n"):
        line = line.removesuffix("\r")
        if old_left > 0 or new_left > 0:
            tag = line[:1]
            if tag == "\\":  # "\ No newline at end of file"
                continue
            if tag in (" ", "", "+", "-"):
                old_left -= tag != "+"
                new_left -= tag != "-"
                current.hunks[-1].lines.append(line or " ")
                continue
            old_left = new_left = 0  # a short hunk: read the line as a header
        if line.startswith("diff --git "):
            # The header names both paths even when no `---`/`+++` lines follow (an empty file added or
            # deleted, a mode change, a binary file); the lines below correct it when they are present.
            current, seen_old = FileDiff(*_header_paths(line[len("diff --git "):])), False
            out.append(current)
        elif line.startswith("--- "):
            if current is None or seen_old or current.hunks:  # a diff without `diff --git` headers
                current = FileDiff()
                out.append(current)
            current.old, seen_old = _path(line[4:]), True
        elif current is None:
            pass
        elif line.startswith("+++ "):
            current.new = _path(line[4:])
        elif line.startswith("new file mode ") and not current.hunks:
            current.old = None
        elif line.startswith("deleted file mode ") and not current.hunks:
            current.new = None
        elif line.startswith("rename from "):
            current.old = _name(line[len("rename from "):])
        elif line.startswith("rename to "):
            current.new = _name(line[len("rename to "):])
        elif current is not None and (m := _HUNK.match(line)):
            old_left, new_left = int(m.group(2) or 1), int(m.group(4) or 1)
            current.hunks.append(Hunk(int(m.group(1)), old_left, []))
    return out


def files(diff_text: str) -> list[str]:
    """Every path the diff touches, on either side: added, changed, deleted, and both ends of a rename."""
    return sorted({p for f in parse(diff_text) for p in (f.old, f.new) if p})


def targets(diff_text: str) -> list[str]:
    """The paths that exist once the diff is applied."""
    return sorted({f.new for f in parse(diff_text) if f.new})


def hunks(diff_text: str) -> dict[str, list[Hunk]]:
    """path -> hunks, for the text files in the diff. A deleted file is keyed by its old path."""
    out: dict[str, list[Hunk]] = {}
    for f in parse(diff_text):
        path = f.new or f.old
        if path:
            out.setdefault(path, []).extend(f.hunks)
    return out


def changed_lines(diff_text: str, sign: str = "+") -> list[str]:
    """The added ("+") or removed ("-") lines, without their sign."""
    return [line[1:] for f in parse(diff_text) for h in f.hunks for line in h.lines if line.startswith(sign)]


def size(diff_text: str) -> tuple[list[str], int, int]:
    """(files touched, lines added, lines removed)."""
    return files(diff_text), len(changed_lines(diff_text, "+")), len(changed_lines(diff_text, "-"))


def size_label(diff_text: str) -> str:
    """A rough difficulty label from the size of a reference: changed lines and files. Not a measurement."""
    touched, added, removed = size(diff_text)
    lines = added + removed
    if lines <= 15 and len(touched) <= 1:
        return "easy"
    return "medium" if lines <= 80 and len(touched) <= 4 else "hard"
