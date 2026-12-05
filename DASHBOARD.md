# Project: progress

*Generated 2026-12-05 12:35 UTC by `task-factory dashboard`. Do not edit this page: it is rebuilt from `output/`, `ledger/` and `docs/roadmap.toml` after every factory run.*

## At a glance

| | |
|---|---|
| Accepted tasks | **5** |
| Repositories with an accepted task | 1 of 5: click |
| Candidates so far | 7: 5 accepted, 2 rejected |
| Model spend | **$3.88** |
| Container time | 3.0 hours |

## Accepted tasks

Each title opens the task's evidence card; [GALLERY.md](GALLERY.md) has all of them with the funnel. A task is accepted when the three states hold (the new tests pass with the reference, fail without the feature, and nothing that passed before breaks) and its tests catch at least 80% of deliberately wrong versions of the reference. "Hunter" counts the wrong versions written by a model that had read the tests: caught at first → caught after the test writer's strengthening round.

| Task | Repository | Fail without the feature | Still passing | Wrong versions caught | Hunter | Cost |
|---|---|---|---|---|---|---|
| [Fraction input for float parameters](output/tasks/click-fraction-input-for-float-parameters/CARD.md) | click | 43 | 2410 | 30 of 30 | 0 → 10 of 10 | $0.12 |
| [Inline help for confirmation prompts](output/tasks/click-inline-help-for-confirmation-prompts/CARD.md) | click | 42 | 2410 | 25 of 25 | 0 → 10 of 10 | $0.11 |
| [Limit failed option prompt attempts](output/tasks/click-limit-failed-option-prompt-attempts/CARD.md) | click | 68 | 2410 | 42 of 42 | 0 → 10 of 10 | $0.25 |
| [Opt-in abbreviated group commands](output/tasks/click-opt-in-abbreviated-group-commands/CARD.md) | click | 17 | 2410 | 41 of 42 | 1 → 9 of 10 | $0.20 |
| [Show environment variables throughout command help](output/tasks/click-show-environment-variables-throughout-command-he/CARD.md) | click | 27 | 2410 | 27 of 27 | 0 → 10 of 10 | $0.22 |

## Rejected candidates

| Candidate | Repository | Stopped at | Why |
|---|---|---|---|
| Separate deprecated commands in group help | click | wrong versions | the tests let 12 of 35 wrong versions through (caught rate 0.657, required 0.8; targeted versions: 0.0) |
| Skip inherited environment values | click | validate | 1 new test(s) are skipped with the reference solution, so they check nothing |

## By repository

| Repository | Stack | Role | Candidates | Accepted | Model cost |
|---|---|---|---|---|---|
| click | Python, click, pytest | submission | 7 | 5 | $1.20 |
| django-oscar | Python, Django, pytest | earlier stack (main before click) | 0 | 0 | $0.00 |
| express | JavaScript, Node.js, mocha | third stack | 0 | 0 | $0.00 |
| flaskr | Python, Flask, pytest | fast fixture | 0 | 0 | $0.00 |
| spring-petclinic | Java, Spring Boot, Maven | second stack | 0 | 0 | $0.00 |

Spend by model: `gpt-6.1-terra` $3.10; `gemini-3.8-flash` $0.72; `gpt-6-luna` $0.04; `gemini-3.5-flash-lite` $0.02.

## Waiting on the owner

Nothing.

## Open problems

None recorded.

## Where to look

- Every accepted task with its evidence card, and the funnel: [GALLERY.md](GALLERY.md)
- Detail and reasoning: [docs/STATUS.md](docs/STATUS.md) · decisions: [docs/DECISIONS.md](docs/DECISIONS.md)
- Each task's evidence: `output/tasks/<id>/validation/evidence.json`
- Every model call and its cost: [ledger/ledger.jsonl](ledger/ledger.jsonl)
- To start a run: the repository's **Actions** tab → **Task factory** → **Run workflow**
