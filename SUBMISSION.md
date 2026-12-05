# Technical explanation: Coding Task Factory (team NEXKRIT)

Innodata AI Hackathon, Track 1. Team NEXKRIT: Tarun Prajapati (leader) and Shubham Jain.

This page is the technical explanation the participant guide asks for. It covers the design decisions, the core
assumptions, the reused components, the model choices and the variation strategy. It also lists the evidence
and its limits. Numbers in ⟨angle brackets⟩ are filled in from the final click run.

## 1. What it does

The factory is a pipeline. It reads a real repository at a pinned commit and turns out feature-development tasks
in the Harbor 0.25 format. Tasks are never written by hand.

**Repository and starting point:** `pallets/click` at release **8.5.1**,
commit `57292a92a56908efe3fd1e5bfaaea4a658181aa8`. The suite passes there.

**Sample tasks:** `output/tasks/click-*/`, ⟨N⟩ accepted from ⟨M⟩ candidates.

**Rejected candidates:** kept in `output/rejected/click-*/`, each with the reason.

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
  - A stub control empties the reference's logic. A test that passes against the stub is not counted as
    fail-to-pass.
- **Mutation testing as the acceptance gate.** The guide recommends it; the factory requires it. The tests must
  catch at least 80% of wrong versions, overall and per kind. The wrong versions are:
  - the reference with one hunk left out;
  - single-operator mutants of added lines;
  - model-written wrong implementations, each told which requirement to break;
  - a gap hunter's versions, written after reading the tests.

  Survivors are listed in the evidence.
- **Harbor, checked with Harbor.** The fail-to-pass and pass-to-pass lists come from the factory's own per-test
  check. Guard tests, which pass with and without the feature, go into pass-to-pass. `tests/test.sh` applies the
  guide's reward rule: 0.0 if any pass-to-pass test fails, otherwise the share of fail-to-pass tests that pass.
  Before applying the hidden tests it resets the test folder to the base commit, so a planted `conftest.py` has
  no effect. `task-factory harbor-check` runs `harbor run -a nop` and `-a oracle` on every package, and records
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
| Reviewer panel inside the pipeline | Google `gemini-3.8-flash`, a different model family from the generator (decision 26) |
| Building the factory; persona reviews during the build | Claude Code with Claude Opus 5.5, using the persona definitions in `.claude/agents/` |
| Task environments and runs | Docker; image `python:3.12-slim` |
| Task interface and validation | Harbor 0.25 (`harbor run`, nop and oracle agents) |
| Target test runner | pytest, click's own suite, JUnit XML reports |
| Automation | GitHub Actions (`actions/checkout`, `actions/setup-python`, `actions/upload-artifact`) |

## 6. Reused components

- **Code:** none copied. The factory uses the Python 3.12 standard library only (`pyproject.toml` lists no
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
([output/review/click-variation.md](output/review/click-variation.md)).

| Task | Kind of behaviour | Code area |
|---|---|---|
| ⟨filled from the run⟩ | | |

## 8. Evidence and its limits

- **Per task:** states, fail-to-pass and pass-to-pass counts, wrong versions caught, Harbor rewards and cost, in
  `CARD.md`. The overview is in [GALLERY.md](GALLERY.md) and [DASHBOARD.md](DASHBOARD.md).
- **Failure cases:** every rejected candidate, with the stage and the reason, in `output/rejected/`.
- **The factory's own tests:** `python -m unittest discover -s tests`, run on every push by the CI workflow.
  27 of them run real containers.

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
6. **The verifier resets the whole test folder.** A solver that adds its own tests elsewhere keeps them, but they
   are not graded.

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
