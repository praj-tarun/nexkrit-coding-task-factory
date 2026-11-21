"""Thin wrappers around git and subprocess."""

from __future__ import annotations

import subprocess
import time
from dataclasses import dataclass
from pathlib import Path


@dataclass
class CmdResult:
    exit_code: int | None  # None => timed out
    output: str
    duration_s: float


def run(cmd: str | list[str], cwd: Path, timeout: int = 600, shell: bool = False) -> CmdResult:
    start = time.monotonic()
    try:
        proc = subprocess.run(
            cmd,
            cwd=cwd,
            shell=shell,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        return CmdResult(proc.returncode, proc.stdout + proc.stderr, time.monotonic() - start)
    except subprocess.TimeoutExpired as exc:
        out = (exc.stdout or "") + (exc.stderr or "")
        if isinstance(out, bytes):
            out = out.decode(errors="replace")
        return CmdResult(None, out + "\n[timeout]", time.monotonic() - start)


def git(*args: str, cwd: Path) -> str:
    res = run(["git", *args], cwd=cwd)
    if res.exit_code != 0:
        raise RuntimeError(f"git {' '.join(args)} failed:\n{res.output}")
    return res.output.strip()


def head_commit(repo: Path) -> str:
    return git("rev-parse", "HEAD", cwd=repo)


def apply_diff(repo: Path, diff_text: str) -> CmdResult:
    """Apply a unified diff to a working tree; returns the git result."""
    if not diff_text.strip():
        return CmdResult(0, "(empty diff)", 0.0)
    patch = repo / ".task_factory.patch"
    patch.write_text(diff_text if diff_text.endswith("\n") else diff_text + "\n")
    try:
        return run(["git", "apply", "--whitespace=nowarn", str(patch)], cwd=repo)
    finally:
        patch.unlink(missing_ok=True)


def diff_working_tree(repo: Path, paths: list[str] | None = None) -> str:
    """Unified diff of uncommitted changes (including new files) against HEAD."""
    git("add", "-A", "--intent-to-add", cwd=repo)
    args = ["diff", "HEAD"]
    if paths:
        args += ["--", *paths]
    return run(["git", *args], cwd=repo).output
