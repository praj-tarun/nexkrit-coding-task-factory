# Coding Task Factory

Innodata AI Hackathon, **Track 1**. A reusable pipeline that turns a real software repository into
**validated, testable coding tasks** for evaluating AI coding systems.

> **Progress at a glance:** [DASHBOARD.md](DASHBOARD.md) · **every task with its evidence card:** [GALLERY.md](GALLERY.md). Both are rebuilt after every factory run.
> **Start here:** [status and next steps](docs/STATUS.md) · [decisions](docs/DECISIONS.md) · [deck plan](docs/DECK.md)
> Hackathon brief, dates and judging criteria: [docs/HACKATHON.md](docs/HACKATHON.md)
> Architecture & roadmap: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
> SWE-bench research & how we reference it: [docs/SWE_BENCH.md](docs/SWE_BENCH.md) · Related work / task formats: [docs/RELATED_WORK.md](docs/RELATED_WORK.md)
> Research: [state of the art](docs/research/SOTA.md) · [build options and plan](docs/research/IDEAS.md) · [reviewer critique](docs/research/REVIEW.md) · [fact check](docs/research/VERIFIED.md) · [judge scoring](docs/research/JUDGE.md)

**Status (21 Nov 2026):** the pipeline generates and checks tasks end to end on three stacks: django-oscar
(Python), Spring PetClinic (Java) and Express (JavaScript). A candidate is accepted only if the three-state check
holds and its tests catch at least 80% of deliberately wrong versions of the reference. Results, open gaps and
what is still missing: [docs/STATUS.md](docs/STATUS.md).

## Pipeline

```
recipe (repository @ base commit) ──► environment image ──► baseline of the existing suite
                    │
                    ▼
   proposer ──► ticket (instruction.md)            reads the repository; writes only the ticket
                    │
        ┌───────────┴───────────┐
        ▼                       ▼
   implementer              test writer            separate working copies
   reference solution       tests from the ticket alone; never reads the reference;
   (no test files)          writes test files only
        └───────────┬───────────┘
                    ▼
   three-state check, per test, network off
     1. baseline           existing tests          → pass
     2. reference applied  new tests + whole suite → pass
     3. feature removed    new tests only          → fail
                    │
          reference and tests disagree? each side gets a limited repair round, held to the ticket;
          the test writer sees only how its tests failed
                    │
                    ▼
   wrong-version grid: do the tests tell a correct solution from a wrong one?
     the reference with one hunk left out · one small change to an added line ·
     wrong implementations written by a model told which requirement to break
          survivors? the test writer is told what got past, in the ticket's words, and may add tests once
                    │
        accepted ──► output/tasks/<id>/      three states hold and the tests catch ≥ 80% of wrong versions
        rejected ──► output/rejected/<id>/   with the reason and the evidence
```

## Quick start

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"

# Build a repository's environment image and record its baseline (needs docker; network for this step only)
task-factory env recipes/flaskr.toml

# Check a task package in containers, graded per test
task-factory validate examples/handwritten/flaskr-post-search --recipe recipes/flaskr.toml

# Generate candidates and check each one (needs a model key and a spending cap, see below)
task-factory generate --recipe recipes/flaskr.toml --model gpt-6.1-terra -n 3

# Run the wrong-version grid on a package that already exists, and strengthen its tests
task-factory harden output/tasks/<id> --recipe recipes/<name>.toml --model gpt-6.1-terra
```

Repositories with a recipe: django-oscar (Python, pytest), Spring PetClinic (Java, Maven), Express (JavaScript,
mocha) and the Flask tutorial app. A new repository needs one recipe file: image, set-up command, test
commands, where the tests live.

Generation reads two values from a local `.env` file, which is never committed (see `.env.example`): the
model key and `TASK_FACTORY_BUDGET_USD`. Every model call is priced from [prices.py](src/task_factory/llm/prices.py)
and written to `ledger/ledger.jsonl`; a call is refused if it could take total spend past the cap. Checking a
package (`validate`) needs no key.

### Demo

One candidate on the Flask app, generated and checked end to end (the three states, then the wrong-version
grid), ending with its evidence card. Packages go to `workspace/demo/output`, never to `output/`.

```bash
# Live: needs the model key and the spending cap; --record also saves every role's replies to demo/flaskr/
task-factory demo --model gpt-6.1-terra --record

# Replay a saved recording: no key, no network, no model cost. The containers still run, so every check and
# the evidence are computed again; only the model's replies come from the recording.
task-factory demo --replay
```

With no key on your machine, make the recording on GitHub's servers instead: run the **Task factory**
workflow with the `demo` command (see below). It commits `demo/<repository>/` and the spend to the ledger,
and `task-factory demo --replay` then works on any clone.

A replay feeds the recorded replies back in the order they were made. If the code or the recipe changes after
a recording, the replay runs out of replies or the agents' edits stop matching, and the candidate is rejected
as a bad model reply would be; record it again.

`examples/handwritten/flaskr-post-search` is a task written by hand to exercise the checker. It is not an
output of the generator.

### Running on GitHub's servers

Long runs do not need a developer machine. In the repository's **Actions** tab choose **Task factory** and
**Run workflow**, then pick `generate` or `harden`, the repository, the model and the spending cap. The run
builds the environment, generates and checks, and commits `output/` and the ledger back; transcripts are kept
as a downloadable artifact for 14 days. It needs one repository secret, `OPENAI_API_KEY`. A third command,
`validate`, checks existing tasks again under the current checker; it makes no model call and needs no key.
A fourth, `demo`, records one candidate for `task-factory demo --replay` and commits the recording. Pull before working
locally afterwards. A second workflow, **CI**, runs the factory's own tests on every push.

Run the factory's own tests. The container tests are skipped when docker or the `flaskr` image is missing.

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

## Layout

```
src/task_factory/
├── cli.py                 # analyze | env | validate | generate | harden | demo | dashboard
├── config.py              # TOML config loader, .env reader
├── models.py              # RepoProfile, TaskSpec, TaskPackage, ValidationReport
├── ledger.py              # cost and time log, and the spending cap
├── dashboard.py           # builds DASHBOARD.md from output/, the ledger and docs/roadmap.toml
├── repo/                  # git helpers, fetch/clone, language + test-command detection
├── sandbox/               # recipes (how to build and test a repository) and the container runner
├── results/               # JUnit report parsing: one outcome per test
├── validation/            # three-state check per test (pertest.py), wrong-version grid (wrong_versions.py)
├── llm/                   # one model interface for every role, a scripted stand-in, OpenAI adapter, prices
├── agents/                # agent loop and the file/search/test tools a role may use
├── generation/            # the pipeline: proposer, implementer, test writer, repair rounds, grid roles, funnel
└── packaging/             # write/read task packages
recipes/                   # one TOML file per target repository
examples/handwritten/      # hand-written task used to exercise the checker
.github/workflows/         # CI (own tests) and the one-click factory run
ledger/                    # ledger.jsonl: every model call and its cost
output/                    # generated packages: tasks/ (accepted) and rejected/, each with its evidence
config/factory.example.toml
docs/                      # hackathon brief, research, decisions, status
tests/                     # unit tests, plus container tests on the Flask tutorial app
```
