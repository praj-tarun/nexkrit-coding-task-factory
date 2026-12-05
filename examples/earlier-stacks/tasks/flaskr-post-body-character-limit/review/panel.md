# Reviewer panel brief: flaskr-post-body-character-limit

**Reviewed:** 2026-11-21, by four reviewer personas (Claude subagents, see `.claude/agents/`). Advisory only:
the owner decides. The package itself has not been edited since it was generated.

**Verdicts:** product owner, test engineer and repository maintainer: ship with edits. Benchmark auditor:
serious concerns, because the tests accept several wrong implementations.

## What the automatic check established

- 6 of the 11 new tests fail without the feature, all on an assertion, and pass with the reference.
- The other 5 pass with or without the feature. They are guard tests: two of them are what catches an
  implementation that counts bytes or uses `>=`.
- The 24 existing tests keep passing. Nothing was edited by hand.

## Findings, most serious first

| # | Finding | Raised by | Evidence |
|---|---|---|---|
| 1 | **The tests accept 8 of 18 wrong implementations.** Every rejecting test sends exactly 5,001 copies of one character, so `len(body) == 5001`, a limit that stops at 10,000, UTF-16 counting, trimming before counting, and a limit that also hits the title all pass. | Benchmark auditor | Ran each variant in a container |
| 2 | **The ticket does not say which error wins** when the title is empty and the body is too long. The reference checks the body first; a title-first solution is as reasonable and would fail nothing, but the ticket should decide. | Product owner, maintainer | Read |
| 3 | **Saving on create is never asserted.** The create tests check the redirect, not that the post was stored (requirement 7). | Test engineer | Read |
| 4 | **Requirement 3 restates what the application already does** (the forms already show submitted values), and "visible" is not defined. On update with an empty title the form shows the stored title, not the submitted one. | Product owner, maintainer | Read |
| 5 | **"Unicode characters" is loose** (code points or what a reader sees as one character), and trimming is not mentioned. | Product owner, test engineer | Read |
| 6 | "Do not impose limits on existing stored bodies" conflicts with requirements 1 and 2 when a stored long post is edited. | Product owner | Read |
| 7 | The out-of-scope rule "no limit on titles" has no test. | Test engineer | Read |
| 8 | The reference repeats the limit and the message in two places; a constant would be cleaner. Matches the file's existing style. | Maintainer | Read |
| 9 | `difficulty = "medium"` for a four-line change. | Product owner, auditor | Fixed in the generator: the label now follows the size of the reference |

## What was done with these

Nothing in this package was changed: an edit here would be a manual edit. Findings 2 to 7 went into the
proposer's and test writer's instructions for later candidates. Finding 1 is what the planned wrong-version
grid measures; until that exists, the check cannot see it.

One note in `generation.json` is false: the test writer's "IMPLEMENTATION: ..." line described its own run
without the feature, not the reference. The prompt that caused the confusion has been corrected.

## For the owner's review

Decide whether this task ships as it is, ships after a marked manual edit (tests for findings 1, 3 and 7; one
sentence each for 2, 5 and 6), or stays as a pipeline specimen only. Its weakness is a fair example of what
the wrong-version grid is for.
