"""Cost and time ledger: one JSON line per model call and per container run.

The funnel report and the per-task evidence read their cost and time figures from here,
so every number shown to a reader traces back to a logged event.
"""

from __future__ import annotations

import json
import time
from collections import defaultdict
from pathlib import Path


class BudgetExceeded(RuntimeError):
    """The next model call could take total spend past the cap."""


class Ledger:
    def __init__(self, path: Path | None = None):
        self.path = path
        self.events: list[dict] = []
        if path and path.exists():
            self.events = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]

    def record(self, kind: str, task_id: str = "", **fields) -> dict:
        event = {"ts": round(time.time(), 3), "kind": kind, "task_id": task_id, **fields}
        self.events.append(event)
        if self.path:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with self.path.open("a") as fh:
                fh.write(json.dumps(event) + "\n")
        return event

    def model_call(self, task_id: str, role: str, model: str, usage, seconds: float) -> dict:
        return self.record("model_call", task_id, role=role, model=model, input_tokens=usage.input_tokens,
                           cached_tokens=usage.cached_tokens, output_tokens=usage.output_tokens,
                           cost_usd=usage.cost_usd, seconds=round(seconds, 2))

    def spent(self) -> float:
        return round(sum(e.get("cost_usd", 0.0) for e in self.events if e["kind"] in ("model_call", "model_failure")), 6)

    def container_run(self, task_id: str, purpose: str, seconds: float, exit_code: int | None) -> dict:
        return self.record("container_run", task_id, purpose=purpose, seconds=round(seconds, 2), exit_code=exit_code)

    def totals(self) -> dict[str, dict]:
        """Totals per task id, plus "*" for everything."""
        out: dict[str, dict] = defaultdict(lambda: {"model_calls": 0, "input_tokens": 0, "output_tokens": 0,
                                                    "cost_usd": 0.0, "model_seconds": 0.0,
                                                    "container_runs": 0, "container_seconds": 0.0})
        for e in self.events:
            for key in (e.get("task_id") or "-", "*"):
                t = out[key]
                if e["kind"] == "model_call":
                    t["model_calls"] += 1
                    t["input_tokens"] += e["input_tokens"]
                    t["output_tokens"] += e["output_tokens"]
                    t["cost_usd"] = round(t["cost_usd"] + e["cost_usd"], 6)
                    t["model_seconds"] = round(t["model_seconds"] + e["seconds"], 2)
                elif e["kind"] == "container_run":
                    t["container_runs"] += 1
                    t["container_seconds"] = round(t["container_seconds"] + e["seconds"], 2)
        return dict(out)


class Budget:
    """A hard cap on model spend, counted over everything the ledger file has ever recorded.

    A call is allowed only if the spend so far plus the most that call could cost stays within the
    cap, so the cap holds even if the call turns out as expensive as it can be.
    """

    def __init__(self, cap_usd: float, ledger: Ledger):
        if cap_usd <= 0:
            raise ValueError("the spending cap must be positive")
        self.cap_usd = cap_usd
        self.ledger = ledger

    @property
    def remaining(self) -> float:
        return round(self.cap_usd - self.ledger.spent(), 6)

    def allow(self, worst_case_usd: float) -> None:
        if worst_case_usd > self.remaining:
            raise BudgetExceeded(f"spent ${self.ledger.spent():.4f} of ${self.cap_usd:.2f}; "
                                 f"the next call could cost up to ${worst_case_usd:.4f}")
