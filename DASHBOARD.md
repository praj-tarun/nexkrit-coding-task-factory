# Coding Task Factory: progress

*Generated 2026-11-30 06:56 UTC by `task-factory dashboard`. Do not edit this page: it is rebuilt from `output/`, `ledger/` and `docs/roadmap.toml` after every factory run.*

## At a glance

| | |
|---|---|
| Days to the deadline (6 Dec) | **6** |
| Accepted tasks | **7** of 8 wanted |
| Repositories with an accepted task | 4 of 4: django-oscar, express, flaskr, spring-petclinic |
| Candidates so far | 11: 7 accepted, 1 failed a later re-check, 3 rejected |
| Model spend | **$1.14** of $2.00 (57%) |
| Container time | 2.3 hours |

## Accepted tasks

Each title opens the task's evidence card; [GALLERY.md](GALLERY.md) has all of them with the funnel. A task is accepted when the three states hold (the new tests pass with the reference, fail without the feature, and nothing that passed before breaks) and its tests catch at least 80% of deliberately wrong versions of the reference. "Hunter" counts the wrong versions written by a model that had read the tests: caught at first → caught after the test writer's strengthening round.

| Task | Repository | Fail without the feature | Still passing | Wrong versions caught | Hunter | Cost |
|---|---|---|---|---|---|---|
| [Accept labelled voucher codes](output/tasks/django-oscar-accept-labelled-voucher-codes/CARD.md) | django-oscar | 9 | 1802 | 22 of 23 | 0 → 10 of 10 | $0.13 |
| [Minimal responses for write requests](output/tasks/express-minimal-responses-for-write-requests/CARD.md) | express | 30 | 1282 | 34 of 34 | 0 → 10 of 10 | $0.11 |
| [Opt-in JSON hijacking prefix](output/tasks/express-opt-in-json-hijacking-prefix/CARD.md) | express | 18 | 1282 | 23 of 23 | 0 → 10 of 10 | $0.12 |
| [Strict JSONP callback names](output/tasks/express-strict-jsonp-callback-names/CARD.md) | express | 11 | 1282 | 22 of 23 | 0 → 10 of 10 | $0.13 |
| [Post body character limit](output/tasks/flaskr-post-body-character-limit/CARD.md) | flaskr | 16 | 24 | 32 of 32 | 0 → 10 of 10 | $0.06 |
| [Keep control characters out of pet names](output/tasks/spring-petclinic-keep-control-characters-out-of-pet-names/CARD.md) | spring-petclinic | 230 | 77 | 24 of 24 | 0 → 10 of 10 | $0.12 |
| [Prevent duplicate visit bookings](output/tasks/spring-petclinic-prevent-duplicate-visit-bookings/CARD.md) | spring-petclinic | 17 | 77 | 25 of 25 | 0 → 10 of 10 | $0.15 |

Not counted: [Preferred default shipping methods](output/tasks/django-oscar-preferred-default-shipping-methods/CARD.md). Accepted when made, then a later re-check failed; the card says why.

## Rejected candidates

| Candidate | Repository | Stopped at | Why |
|---|---|---|---|
| Stable search ordering | django-oscar | validate | no new test fails without the feature; 2 new test(s) do not pass with the reference solution (repair rounds changed nothing) |
| Add a personal post archive | flaskr | validate | 1 existing test(s) stop passing (repair rounds changed nothing) |
| Sort posts by date or title | flaskr | validate | 11 new test(s) do not pass with the reference solution (the repair round changed nothing) |

## By repository

| Repository | Stack | Role | Candidates | Accepted | Model cost |
|---|---|---|---|---|---|
| django-oscar | Python, Django, pytest | main | 3 | 1 | $0.30 |
| express | JavaScript, Node.js, mocha | third stack | 3 | 3 | $0.36 |
| flaskr | Python, Flask, pytest | fast fixture | 3 | 1 | $0.07 |
| spring-petclinic | Java, Spring Boot, Maven | second stack | 2 | 2 | $0.27 |

Spend by model: `gpt-6.1-terra` $1.10; `gpt-6-luna` $0.04.

## Roadmap

18 of 25 milestones done.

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
| 26 Nov | Stub control, and reruns of the tests-only state | ✅ done | 29 Nov: stub control for Python, state 3 run three times; all eight tasks re-checked, seven still valid. The django-oscar shipping task lost its verdict when a whole-suite run hung on GitHub's runner |
| 28 Nov | Evidence card per task, and a task gallery | ✅ done | 24 Nov: CARD.md in each task folder, GALLERY.md at the top |
| 29 Nov | Interface section with a requirement-to-test map in each task | ✅ done | 29 Nov: tickets already carry an Interface section; the map comes from the wrong-version grid. 47 of 52 requirements covered across the eight tasks, 2 partly covered, 3 with no wrong version aimed at them, no gaps |
| 30 Nov | Reviewer panel inside the pipeline, on a different model family | ⬜ to do | needs a key for a second model vendor |
| 1 Dec | Funnel report: candidates, rejections by reason, cost per accepted task | ✅ done | 24 Nov: in GALLERY.md |
| 2 Dec | Author review of every task that ships | ⬜ to do | the owner's part |
| 2 Dec | Demo mode, and the choice of model per role | ✅ done | 29 Nov: `task-factory demo` with --record and --replay; recorded on GitHub's servers (Flask app, 'Preview a post before saving', accepted, 27 of 28 wrong versions caught, $0.13, 6.7 min); replays with no key in 2.4 min at no model cost. Model choice: DECISIONS.md, decision 20 |
| 2 Dec | Cheap guardrails: instruction leakage check, git history stripped from the solver's copy, trivial diffs rejected | ✅ done | 29 Nov: all three, each with tests; none of the eight tasks trips them. Every working copy now holds the base commit alone (the Flask base clone carried 41 later upstream commits) |
| 30 Nov | Three rounds of review fixes | ✅ done | 30 Nov: sandbox and git hardening, crash and cleanup handling, one diff reader, dead code removed; a killed baseline run is repeated once |
| 2 Dec | Win back the django-oscar shipping task: repeat a killed run in the re-check, then re-check it locally | ⬜ to do |  |
| 2 Dec | Dashboard and gallery count verdicts, not task folders | ⬜ to do |  |
| 3 Dec | Code freeze | ⬜ to do |  |
| 4 Dec | Deck on the official template, and the demo video | ⬜ to do |  |
| 5 Dec | Clean-clone test, repository made public, submission | ⬜ to do | one day before the deadline |

## Waiting on the owner

- **Policy on hand-fixed tasks: ship only unedited ones, or allow edited ones marked on their cards** (by 27 Nov)
- **Look over the accepted tasks and say which may ship** (by 27 Nov)
- **Decide whether to raise the spending cap: $0.86 is left, roughly six more candidates** (by 26 Nov)
- **Check the Actions minutes left this month (Settings, Billing); a django-oscar run uses about 30** (by 25 Nov)
- **A key for a second model vendor for the reviewer panel, or drop the panel and state it as a limitation** (by 30 Nov)
- **Team leader name for slide 1** (by 4 Dec)
- **Say when the repository may be made public** (by 5 Dec)

## Open problems

- On a two-core GitHub runner a django-oscar re-check lost a block of tests inside the whole suite (22 Nov). After the suite was set to one test worker per CPU, the next cloud run on django-oscar passed every whole-suite check (23 Nov). One clean run makes the worker count the likely cause, not a proven one.
- django-oscar's suite sometimes hangs until the 15-minute limit; a killed check is repeated once, and since 30 Nov so is a killed baseline run (one hung on GitHub's runner on 29 Nov and stopped a re-check). A re-check does not yet repeat a killed run with the reference: that lost the shipping task its verdict on 29 Nov.
- The gate is only as sharp as its wrong versions. Mechanical changes and versions written without sight of the tests were all caught even by tests known to be weak; only the gap hunter exposed them.
- DASHBOARD.md and GALLERY.md count every task folder as accepted, so they still show eight; the shipping task's card says Not accepted.
- Yield figures rest on a handful of candidates per repository.
- Tasks are spread unevenly: three on Express, two on PetClinic, one each on django-oscar (two before the failed re-check) and the Flask fixture.
- A cloud run can fail while building an environment, before any model call (seen once on PetClinic, when a test failed during the dependency download; the build now tolerates that).

## Where to look

- Every accepted task with its evidence card, and the funnel: [GALLERY.md](GALLERY.md)
- Detail and reasoning: [docs/STATUS.md](docs/STATUS.md) · decisions: [docs/DECISIONS.md](docs/DECISIONS.md)
- Each task's evidence: `output/tasks/<id>/validation/evidence.json`
- Every model call and its cost: [ledger/ledger.jsonl](ledger/ledger.jsonl)
- To start a run: the repository's **Actions** tab → **Task factory** → **Run workflow**
