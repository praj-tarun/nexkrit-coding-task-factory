"""Per-test results from JUnit XML reports.

pytest (``--junitxml``), Maven Surefire, Gradle and Jest (``jest-junit``) all write this format, so one
parser gives per-test outcomes for most stacks. Per-test outcomes are what let the validation matrix say
*which* tests a feature makes pass, instead of trusting one exit code for the whole run.
"""

from __future__ import annotations

import xml.etree.ElementTree as ET
from enum import Enum
from pathlib import Path


class TestOutcome(str, Enum):
    __test__ = False  # not a test class, despite the name

    PASSED = "passed"
    FAILED = "failed"  # an assertion did not hold
    ERROR = "error"  # the test could not run to an assertion (import error, exception in set-up, ...)
    SKIPPED = "skipped"


# When one test id shows up more than once (reruns, parametrised duplicates), keep the worst outcome.
_SEVERITY = {TestOutcome.PASSED: 0, TestOutcome.SKIPPED: 1, TestOutcome.FAILED: 2, TestOutcome.ERROR: 3}


def _outcome(case: ET.Element) -> TestOutcome:
    tags = {child.tag.rsplit("}", 1)[-1] for child in case}
    if "error" in tags:
        return TestOutcome.ERROR
    if "failure" in tags:
        return TestOutcome.FAILED
    if "skipped" in tags:
        return TestOutcome.SKIPPED
    return TestOutcome.PASSED


def test_id(case: ET.Element) -> str:
    classname = (case.get("classname") or "").strip()
    name = (case.get("name") or "").strip()
    return f"{classname}::{name}" if classname else name


test_id.__test__ = False


def _root(text: str) -> ET.Element:
    try:
        return ET.fromstring(text)
    except ET.ParseError as exc:
        raise ValueError(f"unreadable JUnit XML: {exc}") from exc


def _read(root: ET.Element, results: dict[str, TestOutcome], messages: dict[str, str], limit: int) -> None:
    """Add one document's outcomes (keeping the worst per test id) and first failure lines."""
    for case in root.iter():
        if case.tag.rsplit("}", 1)[-1] != "testcase":
            continue
        tid, outcome = test_id(case), _outcome(case)
        if tid not in results or _SEVERITY[outcome] > _SEVERITY[results[tid]]:
            results[tid] = outcome
        for child in case:
            if child.tag.rsplit("}", 1)[-1] in ("failure", "error"):
                text = (child.get("message") or child.text or "").strip().splitlines()
                messages.setdefault(tid, (text[0] if text else "")[:limit])


def parse_junit(text: str) -> dict[str, TestOutcome]:
    """Map test id -> outcome for one JUnit XML document. Raises ``ValueError`` on unreadable XML."""
    results: dict[str, TestOutcome] = {}
    _read(_root(text), results, {}, 0)
    return results


def read_reports(paths: list[Path], limit: int = 300) -> tuple[dict[str, TestOutcome] | None, dict[str, str]]:
    """Merge several report files (Surefire writes one per test class), each parsed once.

    Returns (test id -> outcome, test id -> first line of its failure or error message; no traceback, so no
    source lines). The outcomes are None when a file cannot be read: a broken report says nothing.
    """
    results: dict[str, TestOutcome] = {}
    messages: dict[str, str] = {}
    for path in sorted(paths):
        try:
            _read(_root(path.read_text(encoding="utf-8", errors="replace")), results, messages, limit)
        except ValueError:
            return None, {}
    return results, messages


def failure_messages(paths: list[Path], limit: int = 300) -> dict[str, str]:
    """Test id -> first line of its failure or error message."""
    return read_reports(paths, limit)[1]


def summarise(results: dict[str, TestOutcome]) -> dict[str, int]:
    counts = {o.value: 0 for o in TestOutcome}
    for outcome in results.values():
        counts[outcome.value] += 1
    counts["total"] = len(results)
    return counts
