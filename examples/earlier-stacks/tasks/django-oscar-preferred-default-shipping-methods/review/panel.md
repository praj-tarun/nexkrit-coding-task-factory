# Reviewer panel brief: django-oscar-preferred-default-shipping-methods

**Reviewed:** 2026-11-21, by four reviewer personas (Claude subagents, see `.claude/agents/`). Advisory only:
the owner decides. The package has not been edited since it was generated.

**Verdicts:** product owner, test engineer and repository maintainer: ship with edits (minor concerns).
Benchmark auditor: serious concerns, because the tests accept many wrong implementations.

## What the automatic check established

- 44 of the 54 new tests fail without the feature and pass with the reference. The auditor reproduced this
  and confirmed the failures are behavioural (wrong object returned, error not raised), not import errors.
- The other 10 pass either way and are useful guards: one of them is the only test that catches a
  case-insensitive match.
- 1,797 existing tests keep passing. Three unrelated catalogue tests failed in the first suite run and passed
  in the confirming rerun, so they were recorded as unstable, not as regressions.
- No repair round, no manual edit. Model cost $0.05.

## Findings, most serious first

| # | Finding | Raised by | Evidence |
|---|---|---|---|
| 1 | **The tests accept 19 of 40 wrong implementations** (16 clearly against the ticket, 3 debatable), and one that combines six faults. Passing examples: matching by prefix or substring; trimming unless the value is blank; rejecting exactly 6 entries but accepting 7; rejecting exactly 129 characters but accepting 130; accepting bytes elements; not checking tuples at all. | Benchmark auditor | Ran every variant in a container, network off |
| 2 | **The feature is not reachable in the product as shipped.** The one caller in oscar, `basket/views.py`, never passes the new argument, and the ticket forbids adding a form. It is an extension point for projects that override the basket view. | Product owner, maintainer, auditor | Read |
| 3 | **Requirements 4 and 6 pull in different directions** for invalid preferences when shipping is not required: validate first, or "regardless of other preferences"? Untested. | Product owner, test engineer, auditor | Read |
| 4 | **Two tests are stricter than the ticket**: they assert the exact keyword-style call to the internal lookup, so a correct solution that calls it differently would fail. | Test engineer | Read |
| 5 | The limits (5 entries, 128 characters) are given without a reason. 128 matches the stored code length; 5 has no basis. | Product owner | Read |
| 6 | No test calls the new argument by position, though the ticket fixes its position; the error-message test uses a pattern that also accepts a trailing newline. | Test engineer, auditor | Ran |
| 7 | "A list or tuple of strings" does not say whether subclasses count; "the available-method lookup" names no method. | Product owner, maintainer | Read |
| 8 | A merge upstream would need the how-to page and release notes updated, and the limits as class attributes. Not asked for by the ticket. | Maintainer | Read |
| 9 | `difficulty = "medium"` looks generous for about 15 changed lines whose algorithm the ticket spells out. | Auditor | Read |

The maintainer confirmed that the reference implements all eight requirements and changes nothing for
existing callers.

## What was done with these

Nothing in this package was changed. Findings 2 to 7 became rules for the proposer and the test writer on
later candidates (reachability, reasons for limits, near-miss inputs, no assertions on internal call style,
positional calls, exact comparison of texts). Finding 1 is what the planned wrong-version grid measures.
The auditor's 40 variants and their results are kept in `workspace/audit-oscar-prefdefaults/` as test
material for that grid.

## For the owner's review

This is a better-specified task than the Flask one, with the same kind of weakness in its tests. Options:
ship as is with finding 1 stated on its card, ship after a marked manual edit to the tests, or regenerate
once the wrong-version grid can reject weak tests automatically. Finding 2 is a judgement call on whether an
extension point with no in-repo caller is the kind of feature the track wants.
