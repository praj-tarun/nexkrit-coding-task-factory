# Coding Task Factory: progress

*Generated 2026-12-05 13:25 UTC by `task-factory dashboard`. Do not edit this page: it is rebuilt from `output/`, `ledger/` and `docs/roadmap.toml` after every factory run.*

## At a glance

| | |
|---|---|
| Shipped tasks (`output/tasks/`) | **5** of 5 wanted on click |
| Candidates | 14: 12 accepted, 2 rejected. 7 of the accepted are kept in `examples/`, not shipped |
| Model spend on these candidates | $2.00, or $0.14 a candidate |
| All model spend in the ledger | **$3.88** of the $5.00 cap; includes $0.74 of reviewer-panel calls on Gemini, priced at list rate though the key was on the free tier |
| Container time | 3.0 hours |

## Accepted tasks

Each title opens the task's evidence card; [GALLERY.md](GALLERY.md) has all of them with the funnel. A task is accepted when the three states hold (the new tests pass with the reference, fail without the feature, and nothing that passed before breaks) and its tests catch at least 80% of deliberately wrong versions of the reference. A survivor that a model judged unobservable through the interface (a change to a docstring or a type hint, say) is listed in the evidence but not counted; the raw figure is in brackets. "Hunter" counts the wrong versions written by a model that had read the tests: caught at first → caught after the test writer's strengthening round.

| Task | Repository | Fail without the feature | Still passing | Wrong versions caught | Hunter | Cost |
|---|---|---|---|---|---|---|
| [Fraction input for float parameters](output/tasks/click-fraction-input-for-float-parameters/CARD.md) | click | 43 | 2410 | 30 of 30 | 0 → 10 of 10 | $0.12 |
| [Inline help for confirmation prompts](output/tasks/click-inline-help-for-confirmation-prompts/CARD.md) | click | 42 | 2410 | 25 of 25 (25 of 28 before 3 judged unobservable) | 0 → 10 of 10 | $0.11 |
| [Limit failed option prompt attempts](output/tasks/click-limit-failed-option-prompt-attempts/CARD.md) | click | 68 | 2410 | 42 of 42 (42 of 44 before 2 judged unobservable) | 0 → 10 of 10 | $0.25 |
| [Opt-in abbreviated group commands](output/tasks/click-opt-in-abbreviated-group-commands/CARD.md) | click | 17 | 2410 | 41 of 42 (41 of 44 before 2 judged unobservable) | 1 → 9 of 10 | $0.20 |
| [Show environment variables throughout command help](output/tasks/click-show-environment-variables-throughout-command-he/CARD.md) | click | 27 | 2410 | 27 of 27 (27 of 36 before 9 judged unobservable) | 0 → 10 of 10 | $0.22 |

## Rejected candidates

| Candidate | Repository | Stopped at | Why |
|---|---|---|---|
| Separate deprecated commands in group help | click | wrong versions | the tests let 12 of 35 wrong versions through (caught rate 0.657, required 0.8; targeted versions: 0.0) |
| Skip inherited environment values | click | validate | 1 new test(s) are skipped with the reference solution, so they check nothing |

## Accepted but not shipped

Passed the same gate; kept unedited in `examples/`, with the reason in that folder's README.

| Task | Repository | Wrong versions caught | Cost |
|---|---|---|---|
| Binary literals for integer parameters | click | 33 of 33 | $0.12 |
| Decimal quantity suffixes for integers | click | 30 of 30 | $0.10 |
| Explicit prefix selection for choices | click | 30 of 30 | $0.10 |
| Fractional seconds in default DateTime input | click | 29 of 29 (29 of 32 before 3 judged unobservable) | $0.12 |
| Hexadecimal input for integer parameters | click | 27 of 27 | $0.11 |
| Unix timestamps for DateTime parameters | click | 42 of 44 | $0.13 |
| URL-safe UUID input | click | 27 of 29 | $0.11 |

## By repository

Packages in `output/` and in `examples/`, with what their candidates cost.

| Repository | Stack | Role | Candidates | Accepted | Model cost |
|---|---|---|---|---|---|
| click | Python, click, pytest | submission | 14 | 12 | $2.00 |
| django-oscar | Python, Django, pytest | earlier stack (main before click) | 3 | 2 | $0.30 |
| express | JavaScript, Node.js, mocha | third stack | 3 | 3 | $0.36 |
| flaskr | Python, Flask, pytest | fast fixture | 3 | 1 | $0.07 |
| spring-petclinic | Java, Spring Boot, Maven | second stack | 2 | 2 | $0.27 |

Spend by model: `gpt-6.1-terra` $3.10; `gemini-3.8-flash` $0.72; `gpt-6-luna` $0.04; `gemini-3.5-flash-lite` $0.02.

## Roadmap

25 of 28 milestones done.

| By | Milestone | State | Note |
|---|---|---|---|
| 21 Nov | Repositories trialled in containers | ✅ done | django-oscar, Spring PetClinic, Flask tutorial app; Express added later |
| 21 Nov | Checker: three states in containers, graded per test | ✅ done |  |
| 23 Nov | Generation on a real model: proposer, implementer, test writer | ✅ done | finished 21 Nov |
| 24 Nov | One invented feature accepted with no manual edit | ✅ done | met 21 Nov under the three-state check |
| 26 Nov | Wrong-version grid as the acceptance gate, with a gap hunter and a strengthening round | ✅ done | finished 21 Nov; it replaces plain mutants |
| 3 Dec | The same pipeline on a second and a third stack | ✅ done | Java and JavaScript, finished 21 Nov |
| 22 Nov | Runs on GitHub's servers; own tests on every push | ✅ done |  |
| 26 Nov | Three tasks accepted under the full gate | ✅ done | Flask app, Express, PetClinic (22 Nov) |
| 24 Nov | A task on django-oscar, the main repository, accepted under the full gate | ✅ done | 22 Nov: 37 of 37 wrong versions caught after one strengthening round |
| 22 Nov | Progress dashboard, rebuilt after every run | ✅ done |  |
| 28 Nov | Six to eight accepted tasks across the repositories | ✅ done | eight on 23 Nov, on all four repositories |
| 26 Nov | Stub control, and reruns of the tests-only state | ✅ done | 29 Nov: stub control for Python, state 3 run three times; all eight tasks re-checked and valid. The django-oscar shipping task lost its verdict when a whole-suite run hung on GitHub's runner, and won it back in a local re-check on 30 Nov |
| 28 Nov | Evidence card per task, and a task gallery | ✅ done | 24 Nov: CARD.md in each task folder, GALLERY.md at the top |
| 29 Nov | Interface section with a requirement-to-test map in each task | ✅ done | 29 Nov: tickets already carry an Interface section; the map comes from the wrong-version grid. 47 of 52 requirements covered across the eight tasks, 2 partly covered, 3 with no wrong version aimed at them, no gaps |
| 30 Nov | Reviewer panel inside the pipeline, on a different model family | ✅ done | 5 Dec: run on the five click tasks and the set (Gemini 3.8 Flash, then 3.5 Flash-Lite after the free-tier limit) |
| 1 Dec | Funnel report: candidates, rejections by reason, cost per accepted task | ✅ done | 24 Nov: in GALLERY.md |
| 2 Dec | Author review of every task that ships | ⬜ to do | the owner's part |
| 2 Dec | Demo mode, and the choice of model per role | ✅ done | 29 Nov: `task-factory demo` with --record and --replay; recorded on GitHub's servers (Flask app, 'Preview a post before saving', accepted, 27 of 28 wrong versions caught, $0.13, 6.7 min); replays with no key in 2.4 min at no model cost. Model choice: DECISIONS.md, decision 20 |
| 2 Dec | Cheap guardrails: instruction leakage check, git history stripped from the solver's copy, trivial diffs rejected | ✅ done | 29 Nov: all three, each with tests; none of the eight tasks trips them. Every working copy now holds the base commit alone (the Flask base clone carried 41 later upstream commits) |
| 30 Nov | Three rounds of review fixes | ✅ done | 30 Nov: sandbox and git hardening, crash and cleanup handling, one diff reader, dead code removed; a killed baseline run is repeated once |
| 2 Dec | Win back the django-oscar shipping task: repeat a killed run in the re-check, then re-check it locally | ✅ done | 30 Nov: accepted again; 51 fail-to-pass, 1,803 still passing, 37 of 37 wrong versions caught |
| 2 Dec | Dashboard and gallery count verdicts, not task folders | ✅ done | 30 Nov |
| 3 Dec | Code freeze | ✅ done | held loosely: after 3 Dec only the move to click and Harbor, and fixes from the final review on 5 Dec |
| 4 Dec | Deck on the official template, and the demo video | 🔄 in progress | deck built from the template with the click figures; video to record (script in docs/VIDEO.md) |
| 5 Dec | Clean-clone test, repository made public, submission | 🔄 in progress | 5 Dec: repository public; a fresh anonymous clone installs, runs and has no broken links. Submission on Hack2skill to do |
| 5 Dec | Submission repository chosen: pallets/click at 8.5.1, with its recipe | ✅ done |  |
| 5 Dec | Task packages exported to Harbor 0.25, with a nop and oracle check | ✅ done | packaging/harbor.py; task-factory harbor-check runs after every cloud run |
| 5 Dec | Five distinct click tasks accepted, each passing Harbor's nop and oracle runs | ✅ done | 5 Dec: two runs, 14 candidates, 12 accepted, 2 rejected; five shipped for spread (decision 29), seven kept in examples/click-not-shipped/ |

## Waiting on the owner

- **Author review: read the five click tasks and say which may ship** (by 5 Dec)

## Open problems

- On a two-core GitHub runner a django-oscar re-check lost a block of tests inside the whole suite (22 Nov). After the suite was set to one test worker per CPU, the next cloud run on django-oscar passed every whole-suite check (23 Nov). One clean run makes the worker count the likely cause, not a proven one.
- django-oscar's suite sometimes hangs until the 15-minute limit; a killed check is repeated once, and since 30 Nov so is a killed baseline run (one hung on GitHub's runner on 29 Nov and stopped a re-check). Since 30 Nov a re-check repeats a killed run too.
- The gate is only as sharp as its wrong versions. Mechanical changes and versions written without sight of the tests were all caught even by tests known to be weak; only the gap hunter exposed them.
- Yield figures rest on a handful of candidates per repository.
- Left to itself, the proposer kept to one file on click: all eight first-run tasks changed types.py. A recipe hint fixed the spread in the second run; the factory has no automatic check for it.
- A cloud run can fail while building an environment, before any model call (seen once on PetClinic, when a test failed during the dependency download; the build now tolerates that).

## Where to look

- Every accepted task with its evidence card, and the funnel: [GALLERY.md](GALLERY.md)
- Detail and reasoning: [docs/STATUS.md](docs/STATUS.md) · decisions: [docs/DECISIONS.md](docs/DECISIONS.md)
- Each task's evidence: `output/tasks/<id>/validation/evidence.json`
- Every model call and its cost: [ledger/ledger.jsonl](ledger/ledger.jsonl)
- To start a run: the repository's **Actions** tab → **Task factory** → **Run workflow**
