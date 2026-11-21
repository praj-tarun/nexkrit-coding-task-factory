"""Task-generation strategies, one per task type.

Each strategy describes *how* to derive a task from the codebase. Variation (20% of the
score) should come from behaviour, rules and interactions, not wording. Keep that in mind
when you extend these.
"""

from __future__ import annotations

from dataclasses import dataclass

from ..models import TaskType


@dataclass(frozen=True)
class Strategy:
    task_type: TaskType
    description: str
    guidance: str  # injected into the proposer prompt


STRATEGIES: dict[TaskType, Strategy] = {
    TaskType.NEW_FEATURE: Strategy(
        TaskType.NEW_FEATURE,
        "Add a new capability that builds on existing modules",
        "Propose a self-contained feature that touches existing domain logic (not just UI text), "
        "with observable behaviour that can be asserted by unit/integration tests.",
    ),
    TaskType.FEATURE_MODIFICATION: Strategy(
        TaskType.FEATURE_MODIFICATION,
        "Change the rules of an existing feature",
        "Pick an existing behaviour and change its business rules (e.g. add discounts/vouchers, "
        "new validation, a changed ordering). Existing tests that encode the old rule must be updated.",
    ),
    TaskType.BUG_FIX: Strategy(
        TaskType.BUG_FIX,
        "Inject a realistic bug, then ask for the fix",
        "Introduce a subtle, realistic defect (off-by-one, wrong boundary, missing edge case). "
        "The task is to fix it. The reference solution is the reverse of the injected bug.",
    ),
    TaskType.REFACTOR_PERF: Strategy(
        TaskType.REFACTOR_PERF,
        "Architectural / performance improvement",
        "Propose a refactor or optimisation with a measurable, testable outcome.",
    ),
}
