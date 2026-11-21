"""One interface for every model the pipeline talks to.

Each pipeline role (proposer, implementer, test writer, ...) gets a `ModelClient`. Which
vendor and model sits behind it is configuration, so roles can use different models and
the choice can be made late. `ScriptedClient` replays fixed replies: it stands in for a
model in tests and lets the agent loop be built before any key exists.

Messages are plain dicts:
    {"role": "user", "content": str}
    {"role": "assistant", "content": str, "tool_calls": [ToolCall, ...]}
    {"role": "tool", "tool_call_id": str, "content": str}

An assistant message may also carry "raw": the vendor's own output items for that turn. Only the
adapter that produced them reads them back (some vendors want their reasoning items returned).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable, Protocol, Sequence

Message = dict


@dataclass(frozen=True)
class ToolSpec:
    name: str
    description: str
    parameters: dict  # JSON Schema of the arguments object


@dataclass(frozen=True)
class ToolCall:
    id: str
    name: str
    arguments: dict


@dataclass(frozen=True)
class Usage:
    input_tokens: int = 0  # all input tokens, including the cached ones
    output_tokens: int = 0  # includes reasoning tokens, which are billed as output
    cost_usd: float = 0.0
    cached_tokens: int = 0  # the part of input_tokens billed at the cached rate

    def __add__(self, other: "Usage") -> "Usage":
        return Usage(self.input_tokens + other.input_tokens, self.output_tokens + other.output_tokens,
                     round(self.cost_usd + other.cost_usd, 6), self.cached_tokens + other.cached_tokens)


@dataclass(frozen=True)
class Reply:
    text: str = ""
    tool_calls: tuple[ToolCall, ...] = ()
    usage: Usage = field(default_factory=Usage)
    raw: Any = None  # vendor output items, passed back untouched on the next call


class ModelError(RuntimeError):
    """The model service refused or failed a call. `transient`: the connection failed, so a retry may work."""

    def __init__(self, message: str, transient: bool = False):
        super().__init__(message)
        self.transient = transient


class ModelClient(Protocol):
    model: str

    def chat(self, system: str, messages: list[Message], tools: Sequence[ToolSpec] = (),
             max_tokens: int = 4096) -> Reply: ...

    def worst_case_cost(self, system: str, messages: list[Message], tools: Sequence[ToolSpec] = (),
                        max_tokens: int = 4096) -> float:
        """An upper estimate, in US dollars, of what the next `chat` call can cost."""
        ...


class ScriptedClient:
    """Returns prepared replies in order. An entry may be a function of the messages so far."""

    def __init__(self, script: Sequence[Reply | Callable[[list[Message]], Reply]], model: str = "scripted"):
        self.model = model
        self._script = list(script)
        self.calls: list[list[Message]] = []

    def chat(self, system: str, messages: list[Message], tools: Sequence[ToolSpec] = (),
             max_tokens: int = 4096) -> Reply:
        self.calls.append([dict(m) for m in messages])
        if not self._script:
            raise RuntimeError("ScriptedClient: the script has no reply left")
        entry = self._script.pop(0)
        return entry(messages) if callable(entry) else entry

    def worst_case_cost(self, system: str, messages: list[Message], tools: Sequence[ToolSpec] = (),
                        max_tokens: int = 4096) -> float:
        return 0.0


class NotConfiguredClient:
    model = "none"

    def chat(self, system: str, messages: list[Message], tools: Sequence[ToolSpec] = (),
             max_tokens: int = 4096) -> Reply:
        raise NotImplementedError("No model is configured. Set [llm] provider and model in config/factory.toml.")


def get_client(provider: str | None, model: str | None, **options) -> ModelClient:
    """Build the client for one role. Keys come from the environment, never from files in the repository."""
    if provider in ("none", "", None):
        return NotConfiguredClient()
    if provider == "openai":
        from .openai_client import OpenAIClient
        if not model:
            raise ValueError("a model name is required")
        return OpenAIClient.from_env(model, **options)
    raise NotImplementedError(f"model provider '{provider}' is not wired up yet")
