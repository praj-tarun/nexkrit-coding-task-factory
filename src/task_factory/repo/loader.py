"""Fetch the target repository and create clean, disposable working copies."""

from __future__ import annotations

import shutil
import uuid
from pathlib import Path

from .git import git, head_commit


def fetch_repo(source: str, workspace: Path, ref: str | None = None) -> tuple[Path, str]:
    """Clone `source` (a git URL or local path) into the workspace as the pristine base.

    Returns (path, base_commit_sha). The pristine copy is never modified; use
    `fresh_copy` to get a throwaway working tree for each validation state.
    """
    workspace = workspace.resolve()
    workspace.mkdir(parents=True, exist_ok=True)
    if Path(source).exists():
        source = str(Path(source).resolve())  # git runs in the workspace, so a relative path would break
    name = Path(source.rstrip("/")).stem or "repo"
    dest = workspace / f"{name}-base"
    if dest.exists():
        shutil.rmtree(dest)
    git("clone", "--quiet", source, str(dest), cwd=workspace)
    if ref:
        git("checkout", "--quiet", ref, cwd=dest)
    return dest, head_commit(dest)


def fresh_copy(base: Path, commit: str, workspace: Path, label: str, history: bool = False) -> Path:
    """Clone the pristine base at `commit` into a new directory for one run.

    With history=False the copy holds that one commit and nothing else: no earlier commits, no branches,
    and above all none of the upstream commits made after `commit`, where the real fix to a ticket may
    sit (the git-history shortcut, SWE-bench #465). Every copy is made this way unless asked otherwise:
    the model roles work in these copies, and the checks' failure messages go back to them.
    """
    workspace, base = workspace.resolve(), base.resolve()  # git runs inside the workspace
    dest = workspace / "runs" / f"{label}-{uuid.uuid4().hex[:8]}"
    dest.parent.mkdir(parents=True, exist_ok=True)
    try:
        if history:
            git("clone", "--quiet", "--no-hardlinks", str(base), str(dest), cwd=workspace)
            git("checkout", "--quiet", commit, cwd=dest)
        else:
            dest.mkdir()
            git("init", "--quiet", cwd=dest)
            # Fetching one commit by its id needs the source to allow it; the base is ours, so allow it there.
            git("config", "uploadpack.allowAnySHA1InWant", "true", cwd=base)
            git("fetch", "--quiet", "--depth", "1", "--no-tags", f"file://{base}", commit, cwd=dest)
            git("checkout", "--quiet", "--detach", "FETCH_HEAD", cwd=dest)
        # The scratch folder for reports and staged files is made here, by the user running the factory. If a
        # container made it first it would belong to root on Linux, and nothing more could be staged in it.
        (dest / ".tf").mkdir(exist_ok=True)
    except BaseException:
        shutil.rmtree(dest, ignore_errors=True)  # a half-made copy would be left behind for good
        raise
    return dest
