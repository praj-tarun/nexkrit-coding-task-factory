"""The tools an agent can use on one working copy of the repository.

Every path is confined to the working copy. Roles differ only in what they may write and
in which working copy they are given: the test writer, for example, works on a copy that
never contained the reference solution.
"""

from __future__ import annotations

import fnmatch
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from ..llm.client import ToolSpec
from ..repo.git import git_cmd, run

MAX_OUTPUT = 12000


class ToolError(Exception):
    """A mistake by the caller. The message goes back to the model as the tool result."""


def _clip(text: str, limit: int = MAX_OUTPUT) -> str:
    if len(text) <= limit:
        return text
    return text[: limit // 2] + f"\n[... {len(text) - limit} characters left out ...]\n" + text[-limit // 2:]


def _obj(properties: dict, required: list[str]) -> dict:
    return {"type": "object", "properties": properties, "required": required, "additionalProperties": False}


_STR = {"type": "string"}
SPECS = [
    ToolSpec("list_files", "List tracked files, optionally under one directory.", _obj({"path": _STR}, [])),
    ToolSpec("read_file", "Read a text file. Lines are numbered. Use start and end for a range.",
             _obj({"path": _STR, "start": {"type": "integer"}, "end": {"type": "integer"}}, ["path"])),
    ToolSpec("search", "Search file contents for a regular expression (git grep).",
             _obj({"pattern": _STR, "path": _STR}, ["pattern"])),
    ToolSpec("write_file", "Create or overwrite a file with the given content.",
             _obj({"path": _STR, "content": _STR}, ["path", "content"])),
    ToolSpec("replace_in_file", "Replace one exact occurrence of `old` with `new` in a file.",
             _obj({"path": _STR, "old": _STR, "new": _STR}, ["path", "old", "new"])),
    ToolSpec("run_tests", "Run tests in the sandbox. Give test file paths, or none for the whole suite.",
             _obj({"targets": {"type": "array", "items": _STR}}, [])),
    ToolSpec("finish", "Say the work is complete, with a short summary.", _obj({"summary": _STR}, ["summary"])),
]


@dataclass
class Toolbox:
    root: Path
    run_tests: Callable[[list[str]], str] | None = None  # returns a text summary of the run
    writable: tuple[str, ...] = ("*",)  # glob patterns (fnmatch, where * also matches "/")
    read_only: tuple[str, ...] = ()  # patterns that may be read but never written

    def __post_init__(self) -> None:
        self.root = self.root.resolve()
        self.written: set[str] = set()

    @property
    def specs(self) -> list[ToolSpec]:
        return [s for s in SPECS if s.name != "run_tests" or self.run_tests]

    def _path(self, rel: str) -> Path:
        p = (self.root / rel).resolve()
        if p != self.root and self.root not in p.parents:
            raise ToolError(f"path is outside the repository: {rel}")
        if ".git" in (part.lower() for part in p.relative_to(self.root).parts):  # `.GIT` is `.git` on most disks
            raise ToolError("the .git directory is off limits")
        return p

    def _check_writable(self, rel: str) -> None:
        # Read-only patterns ignore case: on a case-insensitive disk `Tests/x.py` is the file `tests/x.py`.
        if any(fnmatch.fnmatchcase(rel.lower(), pat.lower()) for pat in self.read_only) or \
                not any(fnmatch.fnmatchcase(rel, pat) for pat in self.writable):
            raise ToolError(f"this role may not write {rel}")

    def _git(self, *args: str) -> str:
        return run(git_cmd(*args), cwd=self.root, timeout=60).output

    # -- tools -----------------------------------------------------------------------------

    def list_files(self, path: str = ".") -> str:
        self._path(path)
        return _clip(self._git("ls-files", "--cached", "--others", "--exclude-standard", "--", path)) or "(no files)"

    def _read(self, path: str) -> str:
        p = self._path(path)
        if not p.is_file():
            raise ToolError(f"no such file: {path}")
        try:
            return p.read_text()
        except UnicodeDecodeError as exc:
            raise ToolError(f"not a text file: {path}") from exc

    def read_file(self, path: str, start: int = 1, end: int | None = None) -> str:
        lines = self._read(path).splitlines()
        start = max(1, start)
        chosen = lines[start - 1: end]
        return _clip("\n".join(f"{n}\t{line}" for n, line in enumerate(chosen, start))) or "(empty)"

    def search(self, pattern: str, path: str = ".") -> str:
        self._path(path)
        return _clip(self._git("grep", "-n", "-I", "-E", "--untracked", "-e", pattern, "--", path)) or "(no matches)"

    def write_file(self, path: str, content: str) -> str:
        p = self._path(path)
        rel = str(p.relative_to(self.root))
        self._check_writable(rel)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content)
        self.written.add(rel)
        return f"wrote {rel} ({len(content.splitlines())} lines)"

    def replace_in_file(self, path: str, old: str, new: str) -> str:
        text = self._read(path)
        count = text.count(old)
        if count != 1:
            raise ToolError(f"`old` must match exactly once; it matches {count} times")
        return self.write_file(path, text.replace(old, new))

    def call(self, name: str, arguments: dict) -> str:
        """Run one tool. Caller mistakes come back as text starting with "ERROR:"."""
        try:
            if name == "run_tests":
                if not self.run_tests:
                    raise ToolError("run_tests is not available to this role")
                targets = arguments.get("targets") or []
                for t in targets:
                    self._path(t)
                return _clip(self.run_tests(list(targets)))
            if name not in ("list_files", "read_file", "search", "write_file", "replace_in_file"):
                raise ToolError(f"unknown tool: {name}")
            return getattr(self, name)(**arguments)
        except ToolError as exc:
            return f"ERROR: {exc}"
        except TypeError as exc:
            return f"ERROR: bad arguments for {name}: {exc}"
        except (OSError, ValueError, subprocess.TimeoutExpired) as exc:  # a bad path or a test run that hung
            return f"ERROR: {name} failed: {type(exc).__name__}: {exc}"
