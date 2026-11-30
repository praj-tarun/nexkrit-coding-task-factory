"""The agent loop: a model works on a repository through tools until it calls `finish`.

The loop is the same for every role. What a role can see and change is decided by the
`Toolbox` it is given, and the model behind it by the `ModelClient`.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field

from ..ledger import Budget, BudgetExceeded, Ledger
from ..llm.client import Message, ModelClient, ModelError, Reply, Usage
from .tools import Toolbox

RETRY_WAIT_S = 5
NUDGE = "Use a tool to continue, or call `finish` with a short summary when the work is complete."


@dataclass
class AgentResult:
    finished: bool  # the model called `finish`; False means it ran out of steps or stopped using tools
    summary: str
    steps: int
    usage: Usage
    stop_reason: str  # "finish", "max_steps", "no_tool_calls", "budget" or "model_error"
    messages: list[Message] = field(default_factory=list)


def metered_chat(client: ModelClient, system: str, messages: list[Message], tools=(), max_tokens: int = 4096, *,
                 ledger: Ledger | None = None, budget: Budget | None = None, role: str = "", task_id: str = "") -> Reply:
    """One model call, checked against the spending cap first and written to the ledger.

    Raises BudgetExceeded when the call could pass the cap, ModelError when the service fails. A dropped
    connection is tried again; every failed try is counted at its highest possible cost.
    """
    if budget:
        ledger = budget.ledger
    for tries_left in (2, 1, 0):  # a dropped connection (a sleeping laptop, a proxy) is tried again
        worst = client.worst_case_cost(system, messages, tools, max_tokens) if budget else 0.0
        if budget:
            budget.allow(worst)
        started = time.monotonic()  # the try that answered, without the waits before it
        try:
            reply = client.chat(system, messages, tools, max_tokens)
        except ModelError as exc:
            if ledger:  # the call may have been billed: count its highest possible cost against the cap
                ledger.record("model_failure", task_id, role=role, model=client.model, cost_usd=round(worst, 6),
                              error=str(exc)[:300])
            if not (exc.transient and tries_left):
                raise
            time.sleep(RETRY_WAIT_S)
            continue
        if ledger:
            ledger.model_call(task_id, role, client.model, reply.usage, time.monotonic() - started)
        return reply
    raise ModelError("no answer from the model service")  # not reached


def run_agent(client: ModelClient, system: str, prompt: str, toolbox: Toolbox, *, max_steps: int = 40,
              max_tokens: int = 4096, ledger: Ledger | None = None, budget: Budget | None = None,
              role: str = "", task_id: str = "") -> AgentResult:
    """With a `budget`, every call is checked against the cap first and recorded in the budget's ledger."""
    if budget:
        ledger = budget.ledger
    messages: list[Message] = [{"role": "user", "content": prompt}]
    usage = Usage()
    idle = 0
    for step in range(1, max_steps + 1):
        try:
            reply = metered_chat(client, system, messages, toolbox.specs, max_tokens, ledger=ledger, budget=budget,
                                 role=role, task_id=task_id)
        except BudgetExceeded as exc:
            return AgentResult(False, str(exc), step - 1, usage, "budget", messages)
        except ModelError as exc:
            return AgentResult(False, str(exc), step - 1, usage, "model_error", messages)
        usage = usage + reply.usage
        message = {"role": "assistant", "content": reply.text, "tool_calls": list(reply.tool_calls)}
        if reply.raw:
            message["raw"] = reply.raw
        messages.append(message)

        if not reply.tool_calls:
            idle += 1
            if idle >= 2:  # one reminder, then give up
                return AgentResult(False, reply.text, step, usage, "no_tool_calls", messages)
            messages.append({"role": "user", "content": NUDGE})
            continue
        idle = 0

        done = None
        for call in reply.tool_calls:
            if call.name == "finish":
                done = str(call.arguments.get("summary", ""))
                result = "ok"
            else:
                result = toolbox.call(call.name, call.arguments)
            messages.append({"role": "tool", "tool_call_id": call.id, "content": result})
        if done is not None:
            return AgentResult(True, done, step, usage, "finish", messages)
    return AgentResult(False, "", max_steps, usage, "max_steps", messages)
