"""Record a role's model replies to a file, and play them back later without a key, a network or any cost.

Used by `task-factory demo`: a live run with `--record DIR` writes one JSON-lines file per role; `--replay DIR`
then feeds the same replies to the same pipeline. The containers still run for real, so the checks, the
wrong-version grid and the evidence are computed again on every replay; only the model is a recording.

A replay ignores what it is asked. Replies come back in the order they were recorded, which matches the
pipeline's calls as long as the code and the recipe have not changed since the recording. If they have, the
recording runs out or the agents' edits stop matching, and the run fails the way a bad model reply would.
"""

from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path
from typing import Sequence

from .client import Message, ModelClient, ModelError, Reply, ToolCall, ToolSpec, Usage


def reply_to_dict(reply: Reply) -> dict:
    return {"text": reply.text, "tool_calls": [asdict(c) for c in reply.tool_calls], "usage": asdict(reply.usage)}


def reply_from_dict(data: dict, keep_cost: bool = False) -> Reply:
    """A recorded reply. Its cost is zero unless `keep_cost`: playing it back costs nothing."""
    u = data.get("usage") or {}
    usage = Usage(int(u.get("input_tokens", 0)), int(u.get("output_tokens", 0)),
                  float(u.get("cost_usd", 0.0)) if keep_cost else 0.0, int(u.get("cached_tokens", 0)))
    calls = tuple(ToolCall(str(c["id"]), str(c["name"]), dict(c.get("arguments") or {}))
                  for c in data.get("tool_calls") or [])
    return Reply(str(data.get("text", "")), calls, usage)


class RecordingClient:
    """Passes every call to `inner` and appends the reply to `path`. The vendor's raw output is not kept."""

    def __init__(self, inner: ModelClient, path: Path):
        self.inner, self.path = inner, Path(path)
        self.model = inner.model
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text("")  # a recording starts empty, so an old one is never mixed in

    def chat(self, system: str, messages: list[Message], tools: Sequence[ToolSpec] = (),
             max_tokens: int = 4096) -> Reply:
        reply = self.inner.chat(system, messages, tools, max_tokens)
        with self.path.open("a") as f:
            f.write(json.dumps(reply_to_dict(reply)) + "\n")
        return reply

    def worst_case_cost(self, system: str, messages: list[Message], tools: Sequence[ToolSpec] = (),
                        max_tokens: int = 4096) -> float:
        return self.inner.worst_case_cost(system, messages, tools, max_tokens)


class ReplayClient:
    """Returns the replies recorded in `path`, in order. Runs out loudly rather than inventing one."""

    def __init__(self, path: Path, model: str | None = None):
        self.path = Path(path)
        if not self.path.exists():
            raise FileNotFoundError(f"no recording at {self.path}: record one with `task-factory demo --record`")
        self._replies = [json.loads(line) for line in self.path.read_text().splitlines() if line.strip()]
        self.model = model or f"replay:{self.path.stem}"
        self.used = 0

    def chat(self, system: str, messages: list[Message], tools: Sequence[ToolSpec] = (),
             max_tokens: int = 4096) -> Reply:
        if self.used >= len(self._replies):  # a ModelError, so the role stops and the candidate is rejected
            raise ModelError(f"the recording {self.path} has no reply left after {self.used}: "
                               "the pipeline asked for more than was recorded, so the code or recipe changed "
                               "since the recording; record it again")
        reply = reply_from_dict(self._replies[self.used])
        self.used += 1
        return reply

    def worst_case_cost(self, system: str, messages: list[Message], tools: Sequence[ToolSpec] = (),
                        max_tokens: int = 4096) -> float:
        return 0.0
