"""The requirement-to-test map, built from the wrong-version grid. No docker."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from task_factory.cards import requirement_section
from task_factory.models import StateOutcome, StateResult, ValidationReport
from task_factory.packaging.writer import write_evidence
from task_factory.validation.requirements import requirement_map, requirements

TICKET = """# Post body limit

Authors need a limit.

## Requirements
1. A body may contain at most 5,000 characters.
2. A too-long body is not saved
   and the form shows a message.
3. An empty body is valid.
4. Ordinary posts behave as before.

## Interface
- `POST /create`, fields `title` and `body`.
"""


def version(requirement, outcome, caught_by=(), unobservable=False):
    return {"id": "m", "kind": "model", "requirement": requirement, "outcome": outcome,
            "caught_by": list(caught_by), "judged_unobservable": unobservable}


GRID = {"versions": [
    version("1", "caught", ["t::limit", "t::exact"]),
    version("Requirement 1", "caught", ["t::limit"]),
    version("2 and 3", "caught", ["t::message"]),
    version("2", "survived"),
    version("3", "survived", unobservable=True),
    version("4", "discarded"),
    version("", "caught", ["t::other"]),  # a mechanical version names no requirement
    version("5,000", "survived"),         # a number inside the text is not a requirement
]}


class RequirementMapTests(unittest.TestCase):
    def test_numbered_requirements_are_read_with_their_continuation_lines(self):
        self.assertEqual(requirements(TICKET), [
            (1, "A body may contain at most 5,000 characters."),
            (2, "A too-long body is not saved and the form shows a message."),
            (3, "An empty body is valid."), (4, "Ordinary posts behave as before.")])
        self.assertEqual(requirements("# No requirements heading\n1. not one\n"), [])

    def test_each_requirement_gets_the_tests_that_caught_versions_aimed_at_it(self):
        rows = {r["n"]: r for r in requirement_map(TICKET, GRID)}
        self.assertEqual((rows[1]["status"], rows[1]["versions"], rows[1]["tests"]),
                         ("covered", 2, ["t::exact", "t::limit"]))
        self.assertEqual((rows[2]["status"], rows[2]["caught"], rows[2]["got_past"]), ("partly covered", 1, 1))
        # Caught once, and once judged unobservable through the interface: covered.
        self.assertEqual((rows[3]["status"], rows[3]["judged_unobservable"]), ("covered", 1))
        self.assertEqual((rows[4]["status"], rows[4]["versions"]), ("no evidence", 0))  # the one aimed at it never ran
        self.assertNotIn("t::other", {t for r in rows.values() for t in r["tests"]})

    def test_a_requirement_whose_versions_all_got_past_is_a_gap(self):
        rows = requirement_map(TICKET, {"versions": [version("3", "survived")]})
        self.assertEqual([r["status"] for r in rows], ["no evidence", "no evidence", "gap", "no evidence"])

    def test_no_grid_means_no_evidence_for_any_requirement(self):
        self.assertEqual({r["status"] for r in requirement_map(TICKET, None)}, {"no evidence"})

    def test_the_card_shows_the_map(self):
        lines = "\n".join(requirement_section(TICKET, GRID))
        self.assertIn("**2 of 4** requirements covered, 1 partly covered, 1 no evidence.", lines)
        self.assertIn("| 1 | A body may contain at most 5,000 characters. | 2 of 2 caught | `", lines)
        self.assertIn("**partly covered**", lines)
        self.assertEqual(requirement_section(TICKET, {}), [])
        stored = [{**r, "status": "gap"} for r in requirement_map(TICKET, GRID)]  # the map in evidence.json wins
        self.assertIn("**0 of 4** requirements covered, 4 gap.", "\n".join(requirement_section(TICKET, GRID, stored)))

    def test_the_evidence_file_carries_the_map_when_the_grid_ran(self):
        folder = Path(tempfile.mkdtemp())
        (folder / "instruction.md").write_text(TICKET)
        report = ValidationReport("t", "abc", [StateResult("baseline", StateOutcome.PASS, StateOutcome.PASS, 0, 1.0, "")])
        self.assertNotIn("requirement_map", json.loads(write_evidence(report, folder).read_text()))
        report.wrong_versions = GRID
        saved = json.loads(write_evidence(report, folder).read_text())
        self.assertEqual([r["status"] for r in saved["requirement_map"]],
                         ["covered", "partly covered", "covered", "no evidence"])


if __name__ == "__main__":
    unittest.main()
