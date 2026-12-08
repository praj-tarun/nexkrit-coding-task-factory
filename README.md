# Coding Task Factory

Team NEXKRIT (Tarun Prajapati, Shubham Jain), Innodata AI Hackathon, **Track 1**.

**Try it:** the prototype site, https://praj-tarun.github.io/nexkrit-coding-task-factory/, shows the tasks, their
evidence and a recorded run step by step. To run the factory itself in the browser with no model key:
[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/praj-tarun/nexkrit-coding-task-factory?quickstart=1),
then `task-factory demo --replay`.

The factory turns a real repository into **coding tasks for evaluating AI coding agents**. Each task is a
ticket, a hidden reference solution, hidden tests and machine-checked evidence. A task ships only if four
things hold:
- **Without the feature**, on the untouched starting commit, the new feature tests fail. Harbor's nop check scores 0.0.
- **With the reference solution**, every new test passes. Harbor's oracle check scores 1.0.
- **No regressions:** all of click's existing tests still pass.
- **The tests are strong:** they catch at least 80% of deliberately wrong solutions (mutation testing, which the
  guide recommends).

Models write everything; nobody edits a task by hand.

**The submission:** five tasks on **pallets/click 8.5.1** (`57292a92a56908efe3fd1e5bfaaea4a658181aa8`), in the
Harbor 0.25 format, in [`output/tasks/`](output/tasks/). To check one:

```bash
pip install "harbor==0.25.*"          # needs docker
harbor run -p output/tasks/click-opt-in-abbreviated-group-commands -a oracle -k 1 -o out --no-delete -y   # reward 1.0
harbor run -p output/tasks/click-opt-in-abbreviated-group-commands -a nop    -k 1 -o out --no-delete -y   # reward 0.0
```

**Start here:**
- [SUBMISSION.md](SUBMISSION.md): the technical explanation.
- [GALLERY.md](GALLERY.md): every task with its evidence card, and the funnel. Two click runs made 14
  candidates; 12 were accepted and 2 rejected, and 5 ship.
- An example card: [Opt-in abbreviated group commands](output/tasks/click-opt-in-abbreviated-group-commands/CARD.md).

**No docker?** You can still read the gallery and any task's `CARD.md`, `instruction.md` and `validation/`,
and run the factory's own unit tests (below). The container checks are skipped.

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

Requirements:
- Python 3.11 or later; the factory uses the standard library only.
- Docker, for `env`, `validate` and `demo`.
- Harbor 0.25, for `harbor-check`.
- A model key and a spending cap, for `generate`, `harden` and `review`.

```bash
python3 -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -e ".[dev]"

# Build a repository's environment image and record its baseline (needs docker; network for this step only)
task-factory env recipes/click.toml

# Check task packages in containers, graded per test (no model key); writes the Harbor files too
task-factory validate output/tasks/click-* --recipe recipes/click.toml

# The organisers' check: Harbor's nop agent must score 0.0 and its oracle agent 1.0
pip install "harbor==0.25.*"
task-factory harbor-check output/tasks/click-*        # or: harbor run -p output/tasks/<id> -a oracle -k 1 -o out --no-delete -y

# Generate candidates and check each one (needs a model key and a spending cap, see below)
task-factory generate --recipe recipes/click.toml --model gpt-6.1-terra -n 8

# Run the wrong-version grid on a package that already exists, and strengthen its tests
task-factory harden output/tasks/<id> --recipe recipes/click.toml --model gpt-6.1-terra

# Reviewer panel on a second model family (needs GEMINI_API_KEY); advisory briefs in review/
task-factory review output/tasks/click-* --recipe recipes/click.toml --set-out output/review/click-variation.md
```

Repositories with a recipe: **click** (Python, pytest; the submission), django-oscar (Python, pytest), Spring
PetClinic (Java, Maven), Express (JavaScript, mocha) and the Flask tutorial app. A new repository needs one recipe file: image, set-up command, test
commands, where the tests live.

Generation reads two values from a local `.env` file, which is never committed (see `.env.example`): the
model key and `TASK_FACTORY_BUDGET_USD`. Every model call is priced from [prices.py](src/task_factory/llm/prices.py)
and written to `ledger/ledger.jsonl`; a call is refused if it could take total spend past the cap. Checking a
package (`validate`) needs no key.

### Demo

The recorded demo predates the switch to click. It runs on the Flask tutorial app, which is kept as a small,
fast test fixture, not as a submission repository. It shows one candidate on the Flask app, generated and checked end to end (the three states, then the wrong-version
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
A fourth, `demo`, records one candidate for `task-factory demo --replay` and commits the recording. `harbor`
re-checks packages and writes their Harbor files. `review` runs the reviewer panel on Gemini and needs a second
secret, `GEMINI_API_KEY`. After every command except `demo` and `review`, the run also checks each package of that
repository with Harbor itself: nop must give 0.0 and oracle 1.0. The rewards go into `validation/harbor.json`.
Pull before working locally afterwards. A second workflow, **CI**, runs the factory's own tests on every push.

Run the factory's own tests. The container tests are skipped when docker or the `flaskr` image is missing.

```bash
PYTHONPATH=src python -m unittest discover -s tests -v   # Linux and macOS (CI runs Linux); on Windows use WSL
```

## Layout

```
src/task_factory/
├── cli.py                 # analyze | env | validate | generate | harden | harbor | harbor-check | review | demo | dashboard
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
├── review/                # reviewer panel on a second model family (Gemini), advisory
└── packaging/             # write/read task packages; harbor.py: Harbor 0.25 export
recipes/                   # one TOML file per target repository
examples/handwritten/      # hand-written task used to exercise the checker
examples/click-not-shipped/  # 7 accepted click tasks not shipped (too alike), with the reason
examples/earlier-stacks/   # 8 tasks made before the guide arrived: django-oscar, PetClinic, Express, Flask app
.claude/agents/            # reviewer personas (used in the in-pipeline Gemini panel and during the build)
CLAUDE.md                  # instructions for the AI coding assistant used to build the factory
graphify-out/              # generated map of the code (GRAPH_REPORT.md)
.github/workflows/         # CI (own tests) and the one-click factory run
ledger/                    # ledger.jsonl: every model call and its cost
output/                    # generated packages: tasks/ (accepted) and rejected/, each with its evidence
config/factory.example.toml
docs/                      # hackathon brief, research, decisions, status
tests/                     # unit tests, plus container tests on the Flask tutorial app
```

## Further reading

- Progress and roadmap: [DASHBOARD.md](DASHBOARD.md) · [docs/STATUS.md](docs/STATUS.md) · decisions: [docs/DECISIONS.md](docs/DECISIONS.md)
- Hackathon brief and rules: [docs/HACKATHON.md](docs/HACKATHON.md) · architecture: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- Background research (written during planning): [SWE-bench](docs/SWE_BENCH.md) · [related work](docs/RELATED_WORK.md) ·
  [state of the art](docs/research/SOTA.md) · [build options](docs/research/IDEAS.md) · [critique](docs/research/REVIEW.md) ·
  [fact check](docs/research/VERIFIED.md) · [scoring rehearsal](docs/research/JUDGE.md)
