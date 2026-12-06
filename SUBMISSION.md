# Technical explanation: Coding Task Factory (team NEXKRIT)

Innodata AI Hackathon, Track 1. Team NEXKRIT: Tarun Prajapati (leader) and Shubham Jain.

This page is the technical explanation the participant guide asks for. It covers the design decisions, the core
assumptions, the reused components, the model choices and the variation strategy. It also lists the evidence
and its limits.

## 1. What it does

The factory is a pipeline. It reads a real repository at a pinned commit and turns out feature-development tasks
in the Harbor 0.25 format. Tasks are never written by hand.

**Repository and starting point:** `pallets/click` at release **8.5.1**,
commit `57292a92a56908efe3fd1e5bfaaea4a658181aa8`. The whole suite passes there in the task environment. The
environment installs `less`, which click's pager tests need. That line in the click recipe is the one manual
fix in the submission: a change to the environment, made after review and recorded in decision 30. No task file
was edited.

**Sample tasks:** the five packages in `output/tasks/click-*/`. Two runs on 5 Dec made 14 candidates: 12 were
accepted and 2 rejected. Five were shipped for spread across click's code; the other seven accepted tasks are
kept, unedited, in [examples/click-not-shipped/](examples/click-not-shipped/) with the reason (§7). Model
spend for the 14 candidates: $2.00, or $0.14 per candidate.

**Rejected candidates:** kept in `output/rejected/click-*/`, each with the reason: one because its tests let 12
of 35 wrong versions through (66% caught; 80% needed), and one because a new test was skipped with the
reference, so it checked nothing.

Each package holds:

| File | What it is |
|---|---|
| `instruction.md` | The ticket, and the only file a solver sees |
| `solution/solution.diff` + `solve.sh` | The reference implementation, applied by Harbor's oracle agent |
| `tests/tests.diff` + `test.sh` | Hidden tests, plus the verifier that writes `/logs/verifier/reward.txt` |
| `tests/fail_to_pass.json`, `tests/pass_to_pass.json` | SWE-bench-style test lists, at test-ID level |
| `environment/Dockerfile` | click at the base commit, installed with its test runner |
| `task.toml` | Harbor metadata, `base_commit`, licence (BSD-3-Clause), generation record (models, cost, `manual_edits = 0`) |
| `validation/evidence.json`, `validation/harbor.json`, `CARD.md` | The evidence: three states per test, wrong-version grid, Harbor rewards |
| `review/panel.md` | Advisory reviewer brief from a second model family |

## 2. How a task is made

Terms used below:
- **Fail-to-pass and pass-to-pass:** new tests that must fail before the feature and pass after it; existing
  tests that must keep passing.
- **Three-state check:** each test is run against the base commit, the reference solution, and the reference
  with its feature removed.
- **Stub control:** the reference with its new names kept but its logic removed. A test that passes against
  it is not evidence of the feature.
- **Wrong-version grid:** deliberately wrong versions of the reference. The tests must tell them apart from the
  right one.
- **Gap hunter:** a model that reads the tests and writes wrong versions that might slip past them.

```
recipe ─► environment image + baseline (suite run twice; unstable tests leave the regression set)
       ─► proposer: reads the repository, writes the ticket
       ─► implementer (reference)  ‖  test writer (ticket only; never sees the reference)
       ─► three-state check per test, network off: baseline passes · reference passes · feature removed fails
          (one repair round per side if they disagree; the test writer sees only how its tests failed)
       ─► wrong-version grid: tests must catch ≥ 80% of deliberately wrong versions, overall and per kind
          (one strengthening round, told in the ticket's words what got past)
       ─► accepted: package + Harbor files ─► harbor run nop (0.0) and oracle (1.0) ─► reviewer panel ─► author review
       ─► rejected: kept with the stage and the reason
```

Commands: `task-factory env | generate | harden | validate | harbor | harbor-check | review | dashboard | demo`.
The Task factory workflow on GitHub Actions runs any of them in one click and commits the results back.

## 3. Design decisions

The full log, with dates, is in [docs/DECISIONS.md](docs/DECISIONS.md).

- **Repository-agnostic.** All repository-specific facts live in one recipe file
  ([recipes/click.toml](recipes/click.toml)): base image, setup, test commands and where the tests live. Before
  click, the same code produced eight accepted tasks on django-oscar (Python), Spring PetClinic (Java), Express
  (JavaScript) and the Flask tutorial app. Those tasks are kept in [examples/earlier-stacks/](examples/earlier-stacks/) as evidence of portability.
  They are not the submission's sample tasks, because the guide permits only the three starter repositories.
- **Invented features, not removed ones.** The proposer invents a feature that changes existing behaviour, so
  the answer does not exist upstream (the guide requires this). Bug fixes are excluded by the recipe's
  instructions, as the guide asks.
- **Separated roles.** Each role works in its own copy of the repository, holding the base commit only, with no
  later history (the SWE-bench #465 shortcut). The test writer's copy never holds the reference. The
  implementer cannot write test files or test-runner files such as `conftest.py` or `pyproject.toml`.
- **Validation is the source of truth.** Each state runs in a fresh Docker container with no network, and
  outcomes are read per test from JUnit reports, not from exit codes:
  - A killed run, a missing report or a patch that does not apply is an error, never a pass or a fail.
  - The tests-only state runs three times; a test that passes in any run is not counted as fail-to-pass.
  - A stub control empties the reference's logic. A test that passes against the stub does not count towards
    acceptance, because it does not show the feature works. Since 6 Dec it is also left out of Harbor's
    `fail_to_pass.json`: the reward is the share of those tests that pass, and a solution that only adds the new
    names must not earn part of it (before the change it could have earned up to 13 of 40 on one task).
- **Mutation testing as the acceptance gate.** The guide recommends it; the factory requires it. The tests must
  catch at least 80% of wrong versions, overall and for each kind with at least five versions. The wrong
  versions are:
  - the reference with one hunk left out;
  - single-operator mutants of added lines;
  - model-written wrong implementations, each told which requirement to break;
  - a gap hunter's versions, written after reading the tests.

  Some survivors cannot be caught by any test, for example a change only to a docstring or a type hint. A
  model, the same one that generates, judges these, and they are listed but not counted. Each card gives the
  raw figure too. The lowest raw rate among the five tasks is 75% (27 of 36), on *Show environment variables
  throughout command help*. Its nine excused versions change only docstrings and type hints.
- **Harbor, checked with Harbor.** The fail-to-pass and pass-to-pass lists come from the factory's own per-test
  check. Guard tests, which pass with and without the feature, go into pass-to-pass. `tests/test.sh` applies the
  guide's reward rule: 0.0 if any pass-to-pass test fails, otherwise the share of fail-to-pass tests that pass.
  Before applying the hidden tests it resets `tests/` to the base commit, so a `conftest.py` planted there has
  no effect; if the reset fails (a solver deleted `.git`, say), no reward is written. Files outside `tests/` are
  not reset, so a root `conftest.py` or a changed `pyproject.toml` would still load (limitation 7). `task-factory harbor-check` runs `harbor run -a nop` and `-a oracle` on every package, and records
  the rewards in `validation/harbor.json`.
- **No manual edits** (decision 21). A task that fails review is dropped or regenerated, never fixed by hand.
  Every `task.toml` records `manual_edits = 0`.
- **Hard spending cap.** Every model call is priced before it is sent and refused if it could take the total past
  the cap ($5, decision 25). Failed calls count at their highest possible cost. The full record is
  [ledger/ledger.jsonl](ledger/ledger.jsonl).

## 4. Core assumptions

- The repository's suite passes at the base commit in the recipe's container. The baseline is recorded twice,
  and unstable tests are left out of the regression set.
- A feature whose tests catch at least 80% of wrong versions, and which leaves no regression, is specified
  tightly enough to grade. The tests are still only as sharp as the wrong versions (§8).
- A solver receives only `instruction.md` and the repository. Keeping the solution and tests hidden is Harbor's
  job: it uploads `tests/` only after the agent has finished.
- The judges run Harbor 0.25 with Docker, as the guide states.

## 5. Models and tools (declared as the guide requires)

| Use | Model or tool |
|---|---|
| Proposer, implementer, test writer, wrong-version writer, gap hunter, strengthening round | OpenAI `gpt-6.1-terra`, reasoning effort low (decision 20). `gpt-6-luna` was used in the first trials on 21 Nov |
| Reviewer panel inside the pipeline | Google `gemini-3.8-flash`, a different model family from the generator (decision 26). The key's free tier (20 requests a day) ran out on 5 Dec, so the fifth task and the set review first ran on `gemini-3.5-flash-lite`; both were run again on `gemini-3.8-flash` on 6 Dec |
| Building the factory; persona reviews during the build | Claude Code with Claude Opus 5.5, using the persona definitions in `.claude/agents/` |
| Task environments and runs | Docker; image `python:3.12-slim` |
| Task interface and validation | Harbor 0.25 (`harbor run`, nop and oracle agents) |
| Target test runner | pytest, click's own suite, JUnit XML reports |
| Automation | GitHub Actions (`actions/checkout`, `actions/setup-python`, `actions/upload-artifact`) |

## 6. Reused components

- **Code:** none copied. The factory uses the Python standard library only (3.11 or later) (`pyproject.toml` lists no
  runtime dependencies). The model adapters call the vendors' HTTP APIs directly.
- **Tools:** Git, Docker, pytest, Harbor 0.25 and GitHub Actions, as listed above.
- **Ideas, adapted and credited** (detail in [docs/RELATED_WORK.md](docs/RELATED_WORK.md) §7):
  - FAIL_TO_PASS and PASS_TO_PASS lists at test-ID level: SWE-bench, SWE-rebench.
  - Reruns for flaky tests: SWE-rebench, SWE-smith.
  - Instruction-leakage checks: SWE-smith.
  - Stripping git history from the solver's copy: SWE-Gym, and SWE-bench issue #465.
  - Mutated or partial solutions must fail the tests: R2E-Gym.
  - Benchmark-audit failure types (tests too strict, too weak or unclear): the SWE-bench Verified audit.

## 7. Variation strategy

Five distinct tasks are needed from one repository, and the guide says rewording or renaming does not count.
The factory gets variation in two ways:

- **From the proposer's instructions:** it must find a real product rule that involves decisions, not a text
  tweak, and the click recipe lists areas to spread over. The areas are option sources, parameter types and their
  errors, help output, context settings, command lookup, prompts, shell completion, and exit codes.
- **From the titles of every existing task:** the proposer receives them and is told to avoid them.

A variation reviewer on Gemini then checks the set and names any pair too similar to count
([output/review/click-variation.md](output/review/click-variation.md)). For the five shipped tasks it found none
too similar; it named the two prompt tasks as each other's closest.

| Task | Kind of behaviour | Code area |
|---|---|---|
| Inline help for confirmation prompts | Answering `?` at a `confirm` prompt prints the accepted answers and what Enter does, then asks again | `termui.py` |
| Limit failed option prompt attempts | An opt-in cap on invalid answers to an option's prompt; on the failure that reaches it, the error is shown and the command aborts | `core.py`, `termui.py` |
| Opt-in abbreviated group commands | A group setting that accepts a unique prefix of a subcommand name and reports ambiguous prefixes | `core.py` |
| Show environment variables throughout command help | A context-wide default that shows each option's environment variable in help, with per-option override | `core.py` |
| Fraction input for float parameters | `FLOAT` and `FloatRange` accept `a/b`, with defined errors for zero denominators and malformed input | `types.py` |

**Prior art, stated plainly.** click's documentation and `examples/aliases/` at the base commit show a sample
`Group` subclass that accepts a unique command prefix. It is a recipe for users to copy, not a library feature.
*Opt-in abbreviated group commands* builds it into `click.Group` as a setting, with rules the sample lacks:
hidden commands are excluded, exact names and token normalisation win, ambiguity is a fixed usage error, and it
works for chained groups, `CommandCollection` and resilient parsing.

The five tasks touch four kinds of behaviour: interactive prompts, command lookup, help output and parameter
conversion. They are reached through different public interfaces: `click.confirm`, `click.Option`, `click.Group`,
`click.Context` and the parameter types.

**What went wrong first, and how it was fixed.** In the first run, all eight accepted tasks changed parameter
conversion in `types.py` (hex, binary, size suffixes, fractions, timestamps, UUIDs, choice prefixes). Each passed
the gate, but as a set they are too alike to count as distinct. The proposer had been given the existing titles,
yet it kept finding new input formats in the same file. The fix was one hint in the recipe, telling the proposer to
leave parameter conversion and pick behaviour elsewhere. It is an instruction to a role, not an edit to a task
(decision 29). The second run's six candidates all landed outside `types.py`. The factory has no automatic check
for spread across code areas; that is a limitation (§8).

## 8. Evidence and its limits

- **Per task:** states, fail-to-pass and pass-to-pass counts, wrong versions caught, Harbor rewards and cost, in
  `CARD.md`. The overview is in [GALLERY.md](GALLERY.md) and [DASHBOARD.md](DASHBOARD.md).
- **Failure cases:** every rejected candidate, with the stage and the reason, in `output/rejected/`.
- **The factory's own tests:** `python -m unittest discover -s tests`, run on every push by the CI workflow.
  28 of them run real containers; they are skipped on a machine without docker.

Known limitations, stated plainly:

1. **Hand-written recipes.** Each repository needs a recipe written by hand; nothing sets up an environment on
   its own.
2. **The gate depends on its wrong versions.** On earlier stacks, only the gap hunter, which reads the tests,
   found gaps that a human reviewer had found.
3. **The strengthening round can leak a little.** The sentences that tell the test writer what got past are
   written by a role that has read the reference. Every such sentence is stored in the evidence.
4. **Advisory review only.** The reviewer panel advises. The team's review is the decision, and the team also built the factory
   ("author review").
5. **Single new-feature type.** Every task is a new feature or a change in behaviour. Each reference changes a
   small part of the code; the size is in each card.
6. **No automatic check for spread.** Variation came from the proposer's instructions and a hint in the recipe;
   the five were picked by the team, helped by the Gemini variation reviewer. Nothing in the gate measures it.
7. **The verifier resets only the test folder.** A solver that adds its own tests elsewhere keeps them, but they
   are not graded. A root `conftest.py` or a pytest option added to `pyproject.toml` would still load when the
   hidden tests run; the verifier does not reset files outside `tests/`.
8. **Our own tests are supported on Linux and macOS.** CI runs them on Linux. On Windows, 11 of them fail on
   path handling in temporary TOML files and the git sandbox; use WSL there.

## 9. How to run it

See the [README](README.md). In short:

```bash
pip install -e .
task-factory env recipes/click.toml                       # build click's image, record the baseline (Docker)
task-factory validate output/tasks/click-* --recipe recipes/click.toml   # re-check every package; no key needed
pip install "harbor==0.25.*"
harbor run -p output/tasks/<id> -a oracle -k 1 -o /tmp/out --no-delete -y  # expected reward 1.0
harbor run -p output/tasks/<id> -a nop    -k 1 -o /tmp/out --no-delete -y  # expected reward 0.0
```

Generating new tasks needs `OPENAI_API_KEY` and a spending cap (`TASK_FACTORY_BUDGET_USD`) in `.env`, or one
click on the Task factory workflow on GitHub Actions.
