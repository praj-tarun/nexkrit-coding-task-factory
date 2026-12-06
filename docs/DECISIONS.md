# Decisions

Running log of choices made for the project. Background and reasoning: [research/SOTA.md](research/SOTA.md),
[research/IDEAS.md](research/IDEAS.md), [research/JUDGE.md](research/JUDGE.md).

## 2026-11-20

| # | Decision | Notes |
|---|---|---|
| 1 | **Team: solo.** | Per the Judge review, commit to Tier 0 and Tier 1 in [IDEAS.md §4](research/IDEAS.md), and take Tier 2 pieces in ranked order as time allows. |
| 2 | **Models: any provider, chosen per pipeline role.** | No organiser restriction on models. Selection to be informed by current benchmarks and confirmed on our own trial run. See the role table below. |
| 3 | **Human review: the team owner reviews every shipped task.** | Since the reviewer is also the builder, call it "author review" in the submission and keep the manual-edit log. |
| 4 | **A panel of specialist reviewer personas pre-screens each task** before the human review. | Advisory only: it flags issues and prepares a brief; it never accepts or rejects a task on its own. |
| 5 | **No email to the organisers for now.** | Interface spec, repos and credit terms to be checked on the Hack2skill dashboard. |

### Model roles (provisional until the first trial run)

*Settled on 29 Nov by decision 20: one model for every role, with the reasons and what is not done.*

| Role | Needs | Tier |
|---|---|---|
| Feature proposer | Judgement about the repo; one call per task | Strong |
| Implementer (reference solution) | Best coding ability; most expensive failures | Strongest |
| Test writer (never sees the reference) | Careful reading of the instruction and interface | Strong |
| Wrong-variant writer | Volume, not brilliance | Cheap |
| Independent solver (works from the instruction only) | Independence from the implementer | A different model family from the implementer |
| Reviewer panel | Independence from the generator | A different model family from the implementer |

Rule: the model that writes the reference must not also be the only judge of it.

How the models will be chosen:

- Start from boards that use fresh tasks. SWE-bench Verified is saturated and SWE-bench Pro was withdrawn by
  its recommender, so neither is a good guide. SWE-rebench (best models resolve about 60–65% in one attempt,
  at $0.85–4.40 per problem) and Terminal-Bench are better; feature-task boards such as FeatureBench are the
  closest to our job. Details: [research/sota/3-agents-harnesses-sandboxes.md](research/sota/3-agents-harnesses-sandboxes.md).
- Treat a gap of a point or two between models as noise.
- Confirm on our own first trial of five features, since no board measures "write a new feature plus tests
  in this repository".
- Claude list prices per million input/output tokens, read 2026-11-03: Opus 5.5 $4/$20, Sonnet 5.5 $2/$10,
  Haiku 5.5 $0.10/$0.50; batch calls are half price. Other vendors' prices have not been collected.

### Reviewer panel (decision 4)

Each generated task goes to five reviewer personas. Each sees only the artefacts for its own section.

| Persona | Checks |
|---|---|
| Product owner | Does the instruction read like a real ticket? Is it complete, without giving away the solution? |
| Test engineer | Are the tests too strict or too weak? Does each requirement map to a test? |
| Repository maintainer (senior developer in that stack) | Would I merge this reference? Does it over-build or break existing behaviour? |
| Benchmark auditor | Can the tests be passed without building the feature? Is anything leaked? |
| Variation curator | Does this task differ in behaviour from the others, or only in wording? |

Rules:

- The panel advises and the owner decides. The research found model judges unreliable at spotting unfair
  tests, so the panel writes a short brief per task and never accepts or rejects on its own.
- It runs on a different model family from the generator.
- Every flag must cite the instruction sentence or test line it refers to.

The same idea applies to our own work: section-expert personas review code and plans at each milestone.

Where the reviewers live (set up 2026-11-21):

| Agent file in `.claude/agents/` | Reviews | Sees |
|---|---|---|
| `hackathon-judge` | The project or a milestone, scored on the official rubric | Everything |
| `principal-investigator` | Claims in plans, README, deck text and evidence | Everything |
| `task-product-owner` | One task's instruction | Instruction and repository only |
| `task-test-engineer` | One task's tests | Instruction, tests and evidence; not the reference |
| `task-repo-maintainer` | One task's reference solution | Instruction, solution and repository |
| `task-benchmark-auditor` | Shortcuts and leaks in one task | Everything |
| `task-variation-curator` | A set of tasks | Instructions and lists of files touched |

These run inside Claude Code during development. They are all the same model family, so when the generator is
also a Claude model they are not independent of it. The rule above (a different model family) is met only by
the in-pipeline panel, which is planned for 27 Nov – 3 Dec and will reuse these prompts.

## 2026-11-20, later the same day

| # | Decision | Notes |
|---|---|---|
| 6 | **Repositories: well-known public GitHub repositories.** | Reported by the team owner: any good, popular public repository may be used. Shortlist and selection criteria in [STATUS.md §3](STATUS.md). The problem statement still says "supplied repository", so if the organisers publish one we re-run on it. |
| 7 | **Task interface: our own, based on the explainer's package layout,** kept compatible with the Harbor task format. | No official specification in hand. The package writer stays isolated so the format can change in one place. |
| 8 | **Containers: any Docker-compatible runtime.** The code talks to it only through the standard `docker` command. | So the same code runs on a developer machine, in GitHub Codespaces and in GitHub Actions. |
| 9 | **Model selection is deferred** to the model-selection stage, after the pipeline is built. | The owner will follow the recommendation made then. Consequence: every stage talks to models through one interface, and the first real generation still needs some model by about 22 Nov. |
| 10 | **Deck is due with the submission on 6 Dec.** No earlier idea round. | Confirmed by the owner. |
| 11 | **Team name: NEXKRIT.** | Tagline: "Think. Build. Evolve." |

## 2026-11-21

| # | Decision | Notes |
|---|---|---|
| 12 | *A local set-up decision, kept out of the repository.* | |

| 13 | **Repositories, working choice: django-oscar (main), Spring PetClinic (second), Flask's tutorial app (fixture).** | Chosen after the container trial; figures in [STATUS.md §3](STATUS.md). Made by the build side on the trial results; the owner can overrule. |

| 14 | **Trial model: OpenAI, through the key the owner already holds. Spending cap: 2 US dollars.** | The owner's decision. The key sits in a local `.env` file that is not committed. The cap is enforced in code: every call is priced from a table of list prices and refused if it could take the total past the cap ([ledger.py](../src/task_factory/ledger.py)). The final per-role choice is still deferred (decision 9). |
| 15 | **Order of work: ticket, then reference and tests separately, then the check.** When the reference fails the tests, each side gets one repair round, the implementer first. | Made by the build side. Both are held to the ticket: the implementer may not change code to satisfy a test that goes beyond the ticket, and the test writer may not loosen a test that checks the ticket correctly. The test writer never reads the reference code; in its repair round it sees the failure output of its own tests. Repair rounds are counted in each package's `task.toml`. |
| 16 | **The ticket carries an Interface section** (exact URLs, names, texts) written by the proposer before anything is built. | Brought forward from the 27 Nov plan: without it, tests written blind to the reference had little chance of matching it. |

| 17 | **Three repositories in three stacks:** django-oscar (Python, pytest), Spring PetClinic (Java, Maven) and Express (JavaScript, mocha), plus the Flask tutorial app as a fast fixture. | The owner's request, so the pipeline is not fitted to one repository. Each is one recipe file; the prompts, roles and checks are shared. What had been Python-specific (which files are tests, which files steer the test runner) moved into the recipe. |
| 18 | **A wrong-version grid decides acceptance, after the three-state check.** The tests must catch at least 80% of the wrong versions of the reference, overall and within each kind that has five or more. | Made by the build side after both first tasks passed the three-state check with weak tests. Kinds: the reference with one hunk left out, one small mechanical change to an added line, and wrong implementations written by a model told which requirement to break. A survivor that a model judges unobservable is listed but not counted; both rates are published. Mechanical changes alone are not enough: on the first django-oscar task the tests caught 17 of 17 of them and only 21 of 40 written by a reviewer. |
| 19 | **After the grid, the test writer gets one strengthening round.** It is told, in the ticket's words, which wrong behaviours got past its tests; it never sees code or a diff. | Those sentences are written by a role that has read the reference, so they are the one channel from the reference to the test writer. Each sentence is stored in the task's evidence. Strengthened tests are kept only if they still pass the three-state check and remove no existing test. |

## 2026-11-29

| # | Decision | Notes |
|---|---|---|
| 20 | **Model per role: `gpt-6.1-terra` for every role, reasoning effort low.** Proposer, implementer, test writer, wrong-version writer, gap hunter and strengthening round alike. | The recommendation decision 9 asked for, made by the build side; the owner can overrule it. Reasons and limits below. |

### Model choice per role (decision 20)

**What the factory has run so far.** Every candidate in `ledger/ledger.jsonl` that ran to a verdict, one model
for all generation roles per candidate:

| Model | Price per million tokens (in / out) | Candidates | Accepted | Model cost of the candidates | Per accepted task |
|---|---|---|---|---|---|
| `gpt-6-luna` | $0.10 / $0.50 | 4 (Flask 3, django-oscar 1) | 1 | $0.032 | $0.032 |
| `gpt-6.1-terra` | $1.00 / $5.00 | 7 (django-oscar 2, Express 3, PetClinic 2) | 7 | $0.723 | $0.103 |

- "Model cost of the candidates" is generation alone. Grid runs added later on the terra tasks cost another $0.197,
  which puts terra at about $0.13 per accepted task all in.
- One more luna run stalled before a verdict ($0.009) and is not in the table.
- The accepted luna task (Flask, post body character limit) was hardened later by terra, which wrote its wrong
  versions and its strengthened tests.
- All model spend to date is $1.01 of the $2.00 cap: $1.00 in logged calls, plus one failed call counted at its
  highest possible cost.

**Why terra.**

- All seven terra tasks pass the current gate (three states and the wrong-version grid) on all three stacks.
  Four passed it on their first run. Three were accepted before the grid or the gap hunter existed and passed
  later re-checks; the django-oscar shipping task failed the grid twice before that. Every task, luna's included,
  needed the strengthening round: no model has written tests strong enough at the first attempt.
- The luna rejections were of the kinds that cost the most to recover from: tests that disagreed with the
  reference, a reference that broke an existing test, and a rule the suite cannot observe.
- Money is not the limit on running terra; it is the limit on any comparison. A terra task costs about ten cents
  of model time. django-oscar candidates took 8 to 16 minutes end to end (three runs in the ledger), and a
  rejection repeats that.
- One model for every role keeps the pipeline simple to run and to describe. The roles are kept apart by what
  they are given, not by which model they are: separate working copies, and a test writer that never sees the
  reference.

**Why not more.** The most expensive model on the price list (`gpt-6.2-astra`, $8 / $40) costs eight times as
much as terra. Whether a stronger model would need fewer strengthening rounds is untested. The money left under
the cap (about $1) would cover only a handful of its candidates.

**What this comparison cannot show.**

- It is not a controlled comparison. All four luna candidates ran on 21 Nov, before the test writer had a repair
  round, before the grid, and before the proposer was told to check that existing tests can observe its area.
  Some of those rejections might not happen under today's pipeline.
- Eleven candidates are far too few to call any of this a rate.
- A fair test would run both models on the same repositories under the current pipeline. It has not been run;
  with about $1 left it would be small (luna candidates are cheap, but each one's grid still uses terra-priced
  roles unless those are switched too).

**What decision 2 and the role table asked for and is not done.** The table of 20 Nov wanted the reviewer panel
and an independent solver on a different model family from the implementer, so that the model writing the
reference is not its only judge. That needs a second vendor's key (STATUS item 11). Without it, every model role
is the same model, and the checks that do not rest on any model's judgement carry the weight: the three states,
the stub control and the reruns, the wrong-version grid's mechanical versions, and the author review. Two of
those are not complete: the author review is still to do (STATUS item 7), and the stub control and reruns have
not yet run on the two django-oscar tasks. The reviewer personas in `.claude/agents/` (Claude subagents, so a
different model family) reviewed two of the tasks by hand on 21 Nov, before the grid existed; they are not part
of the pipeline. This is stated as a limitation.

**How to change it.** `--model` sets every role. `--proposer-model`, `--implementer-model` and `--test-model`
override it per role (the strengthening round follows `--test-model`), and `--wrong-model` sets the wrong-version
writer, the gap hunter and the judging of survivors. A different choice needs no code change.

## 2026-11-30

### Only unedited tasks ship (decision 21)

The owner's decision (STATUS item 6): a task ships only as the factory made it, with no manual edit. A task that
fails the author review is dropped or regenerated, never fixed by hand. All eight tasks made so far are unedited,
so the rule costs nothing today; it keeps "manual edits: 0" on every card true and is the claim the submission
rests on.

### Spending cap stays at $2 for now (decision 22)

The owner's decision (STATUS item 9): the cap stays at 2 US dollars. $1.14 is spent and $0.86 is left, about six
more candidates at roughly $0.13 each, enough to replace tasks that fail the author review. Re-checks make no model
calls, so winning back the django-oscar shipping task costs nothing. To be revisited if the author review rejects
more tasks than the money left can replace.

### Still open

The full list with owners is in [STATUS.md](STATUS.md).

- Whether any model access is provided before the finals (the deck's draft text and the event page disagree).

## 2026-12-05

### The submission's tasks come from pallets/click (decision 23)

The organisers' participant guide (received 5 Dec, `docs/Innodata AI Hackathon - Participant Submission Process
and Guidelines.docx`) settles what was open in [HACKATHON.md](HACKATHON.md) §4. Teams choose **exactly one** of
three starter repositories: `pallets/click` (Python, pytest), `colinhacks/zod` (TypeScript, vitest) or
`open-source-parsers/jsoncpp` (C++, CMake and ctest). Projects in Django, Flask or Java are not permitted, and the
factory must produce five substantively different tasks from the one repository.

The owner chose **click**, at release 8.5.1 (`57292a92a56908efe3fd1e5bfaaea4a658181aa8`). It is the same stack as
the factory's Python work, so every check carries over unchanged, including the stub control, which so far exists
only for Python. zod needs a new test-report setup and a heavier image. jsoncpp would be the pipeline's first C++
repository, with the slowest builds. Recipe: [recipes/click.toml](../recipes/click.toml).

The eight tasks on django-oscar, Express, PetClinic and the Flask app stay in the repository as evidence that the
pipeline is not fitted to one stack. They are not the submission's sample tasks.

### Task packages follow Harbor 0.25 (decision 24)

The guide makes Harbor 0.25 the task interface. Judges run `harbor run -a nop`, which must give reward 0.0, and
`harbor run -a oracle`, which must give 1.0. The reward is 0.0 if any regression test fails; otherwise it is the
share of feature tests that pass. Accepted packages now also get `environment/Dockerfile`, `solution/solve.sh`,
`tests/test.sh`, `tests/fail_to_pass.json`, `tests/pass_to_pass.json` and Harbor's sections in `task.toml`
(`packaging/harbor.py`). The lists come from the factory's own per-test check:
- **Fail-to-pass:** new tests that fail without the feature.
- **Pass-to-pass:** the stable existing suite, plus new tests that pass either way.

`task-factory harbor-check` runs both Harbor agents, and the Task factory workflow runs it after every run.

### Spending cap raised to $5 (decision 25)

The owner raised the cap from $2 to $5 so that click can get enough candidates for five accepted tasks, plus the
reviewer panel. This replaces decision 22.

### The reviewer panel runs on Gemini (decision 26)

The owner added a `GEMINI_API_KEY` repository secret. `task-factory review` runs the four task reviewers and the
variation curator on Gemini (`gemini-3.8-flash`), a different model family from the generator. Each reviewer's
instructions are its persona file in `.claude/agents/`. The same files drove the Claude Code panel that reviewed the
eight earlier tasks on 5 Dec; its notes are in `workspace/panel/`, which is not committed. The panel is advisory, as
decision 4 says: it writes `review/panel.md` and never edits, moves, accepts or rejects a package.

### Team of two (decision 27, corrects decision 1)

The team is **Tarun Prajapati (leader) and Shubham Jain**, not one person as decision 1 recorded. Teams of one to
four are allowed. Both names go on the deck and in the technical explanation. "Author review" in this log means
review by the team members who built the factory.

### Earlier-stack tasks moved out of output/ (decision 28)

The guide does not permit Django, Flask or Java projects. The eight accepted and three rejected packages on
django-oscar, Spring PetClinic, Express and flaskr therefore moved from `output/` to `examples/earlier-stacks/`,
with a snapshot of their gallery. Now `output/` holds only the click packages, and a judge who runs Harbor over
`output/tasks/` meets only submission tasks.

### Second click batch, steered away from types.py (decision 29)

The first click run (5 Dec) accepted 8 of 8 candidates, but every reference changes parameter conversion in
`src/click/types.py` (hex, binary, suffixes, fractions, timestamps, UUIDs, choice prefixes). The guide asks for
five distinct tasks and says renaming does not count, so the click recipe now tells the proposer to choose
behaviour elsewhere in click. The owner approved a second batch of six (about $0.70). The five shipped tasks are
chosen from both batches for spread across code areas; tasks not chosen move to `examples/click-not-shipped/` with their evidence, so `output/tasks/` holds exactly the five. The
second run (6 candidates, $1.08) accepted 4 and rejected 2; the five shipped are its 4 plus *Fraction input for
float parameters* from the first run.
The recipe change counts as an instruction to a role, not an edit to a task (decision 21).

### less in the click environment (decision 30)

The final review (5 Dec) found that 24 of click's own tests failed at the base commit in our environment: every
`less` case of `tests/test_utils/test_echo_via_pager.py`, because `python:3.12-slim` has no `less`. The factory
had recorded them as "always failing" and left them out of the regression set, but the guide asks for a base
commit where all existing tests pass. The click recipe now installs `less`. The five shipped tasks were checked
again with `task-factory validate` and Harbor's nop and oracle runs; their tickets, references and tests are
unchanged, so this is an environment fix, not an edit to a task (decision 21).

### Verifier: no reward after a failed reset; stub-passing tests not scored (decision 31)

The submission-day review (6 Dec) found two weaknesses in the Harbor verifier, `tests/test.sh`. First, it put
`tests/` back to the base commit but ignored a failure, so a solver that deleted `.git` kept whatever it had
planted there. Second, `fail_to_pass.json` listed the tests that pass against an empty stub; the reward is the
share of those tests that pass, so a solution that only added the new names could earn part of it (up to 13 of
40 on the environment-variable task). The exporter now writes no reward when the reset fails, cleans ignored
files in `tests/` too, and leaves stub-passing tests out of `fail_to_pass.json`, matching the count the factory
uses. The five packages were re-exported and checked again with Harbor's nop and oracle runs. Their tickets,
references and tests are unchanged (decision 21). Files outside `tests/` are still not reset (limitation 7 in
SUBMISSION.md).
