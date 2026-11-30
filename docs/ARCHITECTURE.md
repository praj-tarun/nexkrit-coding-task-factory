# Architecture & roadmap

## Design principles

1. **Repo-agnostic.** Nothing is hardcoded to one repository. Repo-specific facts (base image, set-up, test
   commands, which files are tests and which steer the test runner) come from the repository's recipe,
   `recipes/<name>.toml` (decision 17). *(Judging: implementation & repeatability, 25%)*
2. **Validation is the source of truth.** Generated tasks are kept only when they pass the three-state check,
   graded per test. Each state runs in a container, on a fresh copy of the pinned base commit. *(Validity, 25%)*
3. **Stage boundaries are checkpoints.** propose → implement → test → validate are separate functions, so
   guardrails can sit between them. *(Originality & engineering judgement, 15%)*
4. **Variation by behaviour.** Variation comes from the proposer's prompt (`PROPOSER` in
   `generation/pipeline.py`), which asks for a real product rule with decisions in it, not a text tweak, and
   from the titles of existing tasks, which it is given to avoid. *(Variation, 20%)*

## Guardrails (current + planned)

| Guardrail | Status |
|---|---|
| Per-test container check: each state (reference applied, solution only, tests only, stub) gets its own copy of the base commit with only that state's diffs applied, every test command runs in a new container with no network, and outcomes are read per test from the JUnit reports | ✅ |
| Containers mount the copy's `.git` read-only, and the agents' file tools refuse any path under a `.git` folder, so nothing run in a copy can plant git config (a file monitor, a hook, a filter) for the host to run | ✅ |
| Host git is hardened (`repo/git.py`, `SAFE_GIT`): no file monitor, hooks, external diff tool or pager, and it does not step into nested repositories (`diff.ignoreSubmodules=all`), so a planted `sub/.git` with its own filter driver never runs | ✅ |
| A solution or tests diff that adds or changes a nested repository (a gitlink: mode 160000, `Subproject commit`) is refused before anything runs | ✅ |
| Patch-apply failure → `ERROR`, never a pass/fail | ✅ |
| Timeout / command-not-found → `ERROR` (an environment problem can't fake the expected FAIL) | ✅ |
| A baseline with no passing test is refused (broken environment, not a broken suite) | ✅ |
| A killed run, or a run with no report where one is required, is an `ERROR` in every state | ✅ |
| A test skipped without the feature does not count as fail-to-pass | ✅ |
| New tests must pass alone and inside the whole suite | ✅ |
| Solution-only suite run when the tests diff changes existing files or fixtures | ✅ |
| Stored baseline is tied to the image id it was recorded on | ✅ |
| Stub control: the new tests also run against a stub of the reference that keeps its names and wiring and empties its logic (new functions return None, changed ones get their base body back); a test that passes there is not counted as fail-to-pass, and a task whose every such test passes there is rejected | ✅ (Python; Java and JavaScript tasks keep the warning) |
| Test runs have no network; CPU, memory, process and time limits apply | ✅ |
| A package with no test that fails without the feature is rejected (state 3). New tests that already pass without it are allowed as guard tests and listed in the evidence; a warning is recorded when they outnumber the feature-dependent ones | ✅ |
| Solution diff must not modify test files; tests diff must only touch test files | ✅ (per recipe `test_paths`) |
| Roles have separate working copies and write permissions: the test writer's copy never holds the reference, the implementer cannot write tests | ✅ |
| Hard spending cap: every model call is priced beforehand and refused if it could pass the cap; failed calls count at their highest possible cost | ✅ |
| Ticket format check before anything is built (title, numbered requirements, interface section) | ✅ |
| Reject trivial diffs: a reference that changes only comments, blank lines or indentation, or fewer than 3 lines of code (a line that is only a string counts: SQL is written that way) (`validation/guardrails.py`; checked after the implementer and again in the container check) | ✅ |
| Dedupe or diversity check across proposed tasks | ⬜ |
| Flakiness check: the baseline runs N times and unstable tests leave the regression set | ✅ (baseline N times; the tests-only state 3 times, and a test that passes in any of them is not fail-to-pass; a suite run with a regression is repeated to confirm it) |
| Instruction leakage check: two or more lines of the reference's logic found word for word in the ticket reject it (signatures, imports and exact messages are allowed: the Interface section is meant to name them) | ✅ |
| Wrong-version grid: the reference with one hunk left out, small mechanical changes, and model-written wrong implementations must be caught by the tests (80% overall and per kind); survivors are listed in the evidence | ✅ |
| Strengthening round: the test writer is told which wrong behaviours got past, in words only, and may add tests once | ✅ |
| Wrong versions are staged once and copied into place inside the container, so no run can see the previous version's files | ✅ |
| Docker-based execution environment: one image per repository and commit, built from a recipe | ✅ |
| Per-test-ID grading: FAIL_TO_PASS / PASS_TO_PASS lists like SWE-bench (instead of the whole-command exit code) | ✅ |
| Strip git history from the repo handed to solvers (SWE-bench #465 shortcut): every working copy holds the base commit alone, fetched with depth 1, so no upstream commit after it can be read, by a role or by a test it writes | ✅ |
| LLM-judge rubric, SWE-bench Verified style (spec clarity 0–3, test fairness 0–3, reject ≥2) | ⬜ |
| Export to Harbor format (`solve.sh` / `test.sh` / reward) for off-the-shelf harnesses | ⬜ |

See [RELATED_WORK.md §7](RELATED_WORK.md#7-techniques-we-should-adopt-ranked) for where each idea comes from.

## Roadmap

The current plan, with dates and blockers, is in [STATUS.md](STATUS.md). The tiers behind it are in
[research/IDEAS.md §4](research/IDEAS.md). In short:

- **Gates:** container runtime, model client, agent runner, per-test results; invented features that change
  existing code; alignment to the official task interface; the submission itself.
- **Floor:** funnel with rejected candidates, stub control and reruns, operator mutants, evidence cards and
  gallery, demo mode, a second repository.
- **Margin:** model-written wrong versions including a shortcut attempt, interface section with
  requirement-to-test mapping, variation gallery, reviewer panel and author review.

Outside the current plan: bug-fix tasks, removal-based generation and difficulty calibration. The explainer
listed bug fixes and feature modifications as task types too, so the submission should say why it
concentrates on new features; one "changes an existing rule" task is a stretch goal.

## Transparency requirements (from the FAQ)

- **Reused components:** list every open-source library or tool we use in the technical explanation.
- **Manual steps:** log every manual fix to generated outputs (plan: a `manual_edits` field in `task.toml`
  or `validation/notes.md` per package).
- **Secrets:** never committed. Keys live in `.env` (gitignored).
- **Strategy:** meaningful variation beats a high task count. Prefer a few well-validated, behaviourally distinct tasks.

## Known limitations (to state honestly in the submission)

- Each repository needs a recipe written by hand (`recipes/*.toml`); nothing sets up an environment on its own.
- On Linux, files a container writes into a working copy are owned by root, and removing the copy afterwards may
  leave them behind. This is an accepted trade-off: containers run as the image's own user (root in every
  recipe), because the setup installed the dependencies as root and a test run may still write there; there is
  no `--user` flag.
