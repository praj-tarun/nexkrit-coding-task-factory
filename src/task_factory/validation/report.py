"""Human-readable summaries of validation results (for the CLI and the demo)."""

from __future__ import annotations

from ..models import ValidationReport


def format_report(report: ValidationReport) -> str:
    mark = {True: "✅", False: "❌"}
    lines = [f"Task {report.task_id} @ {report.base_commit[:10]} -> {'VALID' if report.valid else 'INVALID'}"]
    for s in report.states:
        lines.append(
            f"  {mark[s.ok]} {s.name:<18} expected={s.expected.value:<5} "
            f"actual={s.actual.value:<5} ({s.duration_s:.1f}s)"
        )
    g = report.grading
    if g:
        kinds = ", ".join(f"{n} {k}" for k, n in sorted(g["fail_kinds"].items())) or "none"
        lines.append(f"  fail-to-pass: {len(g['fail_to_pass'])} ({kinds}); pass-to-pass: {g['pass_to_pass']}; "
                     f"regressions: {len(g['regressions'])}; "
                     f"new tests passing without the feature: {len(g['new_passing_without_feature'])}")
        w = report.wrong_versions
        if w:
            lines.append(f"  wrong versions: {w['caught']} caught, {w['survived']} got past the tests "
                         f"({w['survivors_judged_unobservable']} of those judged unobservable), {w['discarded']} discarded; "
                         f"caught rate {w['caught_rate']}, required {w.get('required_caught_rate')}")
        if g.get("passes_against_stub") is not None:
            lines.append(f"  stub control: {len(g['passes_against_stub'])} test(s) pass against the stub; "
                         f"state 3 ran {g.get('removed_runs', 1)} time(s)")
        for problem in g["problems"]:
            lines.append(f"  problem: {problem}")
        for warning in g.get("warnings", []):
            lines.append(f"  warning: {warning}")
    return "\n".join(lines)


def summarize(reports: list[ValidationReport]) -> str:
    valid = sum(r.valid for r in reports)
    return f"{valid}/{len(reports)} task packages passed the validation matrix"
