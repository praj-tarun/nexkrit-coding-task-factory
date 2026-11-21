# Status and next steps

**Updated:** 2026-11-21. **Deadline:** 6 Dec 2026 (15 days). **Team:** one person.

This page is the entry point: where each part of the planning is written down, what state the project is in,
and what happens next.

## 1. Where everything is saved

| Topic | File |
|---|---|
| Event brief: dates, problem statement, rubric, rules, resources | [HACKATHON.md](HACKATHON.md) |
| Raw sources: event page text, explainer notes | [raw/](raw/) |
| SWE-bench and how we reference it | [SWE_BENCH.md](SWE_BENCH.md) |
| Similar projects and task formats | [RELATED_WORK.md](RELATED_WORK.md) |
| Research plan (closed) | [research/PLAN.md](research/PLAN.md) |
| State of the art, corrected after review | [research/SOTA.md](research/SOTA.md) |
| The six underlying research reports | [research/sota/](research/sota/) |
| Sceptical reviewer's critique | [research/REVIEW.md](research/REVIEW.md) |
| Fact check against original sources | [research/VERIFIED.md](research/VERIFIED.md) |
| Judge persona's scoring | [research/JUDGE.md](research/JUDGE.md) |
| Build options, tiers and milestones | [research/IDEAS.md](research/IDEAS.md) |
| Decisions: team, models, review, reviewer panel | [DECISIONS.md](DECISIONS.md) |
| Deck template and draft slide content | [DECK.md](DECK.md) |
| Code design and guardrails | [ARCHITECTURE.md](ARCHITECTURE.md) |

Not saved as a document: the chat itself. Its conclusions are in the files above.

## 2. Where the project stands

| Area | State |
|---|---|
| Research | Finished. Direction chosen: invented features that change existing code, with visible per-task evidence. |
| Checking side | **Built and tested (21 Nov).** One environment image per repository; each state runs in a fresh container with the network off; results are graded per test (fail-to-pass, pass-to-pass, regressions). A benchmark-auditor review found several ways it could accept a bad task; most are fixed and covered by tests, and what remains is listed in §5. |
| Generation side | **Built and run on a real model (21 Nov).** Proposer, implementer and test writer, each in its own working copy with its own write permissions; one repair round per side when reference and tests disagree; every candidate ends as a package or as a rejection with a reason. Results so far are in §6. |
| Tasks | Two generated tasks accepted with no manual edit. **django-oscar:** `output/tasks/django-oscar-preferred-default-shipping-methods` (44 new tests fail without the feature, 1,797 existing tests keep passing, no repair round); a reviewer ran 40 wrong implementations against its tests and 19 passed; see its `review/panel.md`. **Flask tutorial app:** `output/tasks/flaskr-post-body-character-limit` (6 new tests fail without the feature, 24 keep passing); 8 of 18 wrong implementations passed its tests; see its `review/panel.md`. **Neither task is a finished sample yet:** both need the wrong-version grid. One hand-written task exercises the checker: [flaskr-post-search](../examples/handwritten/flaskr-post-search/). |
| Model and spend | OpenAI, through the owner's key; cap 2 US dollars, enforced in code. Spend is in §6. |
| Own tests | 63, all passing; 17 of them run real containers. |
| Reviewer findings | Fed into the roles' instructions, never into a task (an edit to a task would be a manual edit). The reviewers' wrong implementations for the django-oscar task are kept in `workspace/audit-oscar-prefdefaults/` as material for the wrong-version grid. |
| Version control | Git repository since 21 Nov, pushed to a **private** GitHub repository (`nexkrit-coding-task-factory`). It must be made public before the submission. Generated tasks under `output/` are committed; working copies, transcripts and logs are not. |
| Container runtime | Working since 21 Nov. Every state runs in a Docker container; the code needs only the `docker` command, so it runs the same on a developer machine, in GitHub Codespaces and in GitHub Actions. |
| Repositories | Trial finished, see §3. Working choice: django-oscar (main), Spring PetClinic (second), Flask's tutorial app (fast fixture). |
| Task interface | No official specification in hand. We use the package layout from the explainer and keep it Harbor-compatible. See [HACKATHON.md §4](HACKATHON.md). |
| Models | Final per-role choice is deferred to the model-selection stage, by the owner's decision. Everything is built model-agnostic until then. |
| Reviewer agents | Seven definitions in `.claude/agents/`. Used on 21 Nov: the benchmark auditor on the checker and on the generation pipeline, and four task reviewers on the first accepted task. The in-pipeline version of the task panel, on a different model family, is still to build. See [DECISIONS.md](DECISIONS.md). |
| Deck | Official template in hand; draft content in [DECK.md](DECK.md). Due with the submission on 6 Dec. Team name: NEXKRIT. |

## 3. Repository trial (run 21 Nov)

Each suite ran inside its own environment image with the network off. Recipes are in [recipes/](../recipes/).

| Repository | Stack | Size | Tests | Image build | One suite run | Result |
|---|---|---|---|---|---|---|
| `django-oscar/django-oscar` (6.6k stars, BSD-3) | Python, Django | about 38,000 lines | 1,812 | 50 s | about 175 s on 4 cores | 1,797 pass in all four baseline runs. 7 fail every time on the in-memory database. 6 pass in some runs and fail in others, and across all runs so far about a dozen different tests have done so. One run in five hung until a per-test time limit was added. |
| `spring-projects/spring-petclinic` (9.7k, Apache-2.0) | Java 17 code on a Java 25 image, Spring Boot | about 1,900 lines | 79 | 91 s | 14–15 s | 77 pass in both runs; 2 skipped (they need a database container) |
| `pallets/flask`, tutorial app `flaskr` (75k, BSD-3) | Python, Flask | about 600 lines | 24 | 8 s | 0.7 s | 24 pass in three runs |

Not trialled: `saleor/saleor` and `fastapi/full-stack-fastapi-template`. Both need a PostgreSQL server next to
the tests, which the other three do not.

**Working choice** (the owner can overrule; changing it costs one recipe file):

- **Main: django-oscar.** Baskets, offers, vouchers and shipping are the same kind of rule as the organisers'
  discount-code example, and about 1,800 stable tests make a strong regression set.
- **Second: Spring PetClinic.** A different language and build tool, to show the pipeline is not tied to
  Python. Small, so features will be simpler.
- **Fixture: flaskr.** Under a second per run; used for the factory's own tests and the live demo.

What django-oscar costs us:

- A whole-suite run takes about 3 minutes, so each candidate task needs roughly 3–6 minutes of checking,
  and about 3 more when a regression has to be confirmed. While writing code, agents run only the relevant
  test files (a few seconds).
- **Its suite is unstable when run in parallel on the in-memory database.** A different handful of tests
  fails from run to run, and one full run in five hung. Three measures are in place: a 120-second limit per
  test, so a hang becomes one failed test; a baseline repeated four times, with unstable tests left out of
  the regression set; and a second suite run whenever a regression appears, which counts only if the test
  fails both times. None of this has been exercised on a real django-oscar task yet.
- Its tests run on an in-memory database through the project's own `--sqlite` switch, not on PostgreSQL as
  in the project's CI. The seven tests that always fail there are recorded and excluded.
- If the instability costs too much on real tasks, the fallbacks are running the suite serially (slower,
  not yet timed) or making Spring PetClinic the main repository.

## 4. Next steps

### Needed from the team owner

| # | Item | When |
|---|---|---|
| 1 | *(a local set-up item, kept out of the repository)* | |
| 2 | ~~Go-ahead for a Git repository and first commit~~ Done 21 Nov (private repository). Still to do: make it public | Before 5 Dec |
| 3 | ~~A model API key~~ Done 21 Nov (OpenAI key, in the local `.env`) | |
| 4 | ~~A spending cap~~ Done 21 Nov: 2 US dollars. Optional: also set a monthly budget on the provider's dashboard, since the cap in code only guards calls made by this project | |
| 7 | Review the two accepted tasks and their panel briefs (`review/panel.md` in each folder under `output/tasks/`): ship as is, ship with a marked manual edit, or regenerate after the wrong-version grid exists | Before 27 Nov, with item 6 |
| 8 | Long runs need a machine that stays awake: a sleep stalled one run for 30 minutes on 21 Nov. Either keep the development machine awake, or move long runs to GitHub Codespaces | Now |
| 5 | Your name as team leader, for slide 1 | Before 4 Dec |
| 6 | Policy on hand-fixed tasks: ship only unedited ones, or mark edited ones | Before 27 Nov |

### Build order

From the Judge's plan in [research/IDEAS.md §4](research/IDEAS.md). Dates are the checkpoints it set.

| By | Milestone | State |
|---|---|---|
| 21 Nov | Repositories trialled in containers; two picked | **Done** |
| 21 Nov | Foundation: container runner, per-test results, model interface with scripted stand-in, agent loop, cost and time ledger | **Done** (no real model adapter yet) |
| 21 Nov | A hand-written task's reference and tests validated inside a container, with timing | **Done** (flaskr, about 3 s) |
| 22–23 Nov | Real model adapter behind the interface; proposer, implementer and test-writer roles; rejected candidates logged with reasons | **Done 21 Nov** |
| 24 Nov | One invented feature passes the three-state check with no manual edit. Record yield, minutes and cost. **If this fails, cut scope as IDEAS.md describes.** | **Met 21 Nov**, on the Flask app and on django-oscar. Yield, minutes and cost are in §6; the sample is five candidates |
| 26 Nov | Stub control, reruns of the tests-only state, mutants, first evidence card, three accepted tasks | Next. The mutants are now the priority: the first accepted task shows why |
| 27 Nov – 3 Dec | Wrong versions, interface section, six to eight tasks, second repository, gallery, funnel, reviewer panel, author review, demo mode; **model selection per role** | Needs items 4 and 6 |
| 3 Dec | Code freeze | |
| 4–5 Dec | Video, deck, clean-clone test; submit on 5 Dec (deadline 6 Dec) | Needs item 5 |

## 5. Known gaps in the checker and the pipeline

Two benchmark-auditor reviews on 21 Nov, one of the checker and one of the generation pipeline. Fixed the
same day, each with a test:

- Checker: a killed or report-less run without the feature counts as an error; a test skipped without the
  feature does not count as fail-to-pass; a new test skipped with the reference rejects the package; new
  tests must also pass inside the whole suite; a regression hidden by an edited test or fixture is caught by
  a solution-only run; a baseline is tied to the exact image it was recorded on; an apparent regression is
  confirmed by a second suite run; an empty diff or an incomplete set of states cannot be reported as valid;
  a solution diff may not touch test files or test-runner files (`conftest.py`, pytest and build settings),
  and a tests diff may touch nothing else.
- Pipeline: the implementer cannot write test-runner files (the auditor got a no-op reference accepted with
  a `conftest.py` hook before this); write rules ignore letter case; in a repair round the test writer
  gets failing test names and the first line of each failure message, with no traceback and no text from
  the implementer; a role that does not finish is rejected.

Still open:

| Gap | Plan |
|---|---|
| **The check does not measure how strong the tests are.** Both accepted tasks passed it while their tests accepted 8 of 18 and 19 of 40 wrong implementations written by a reviewer. | Mutants and model-written wrong versions, 26 Nov. Until then "valid" means the three states hold, no more |
| A repair round can delete a failing test. The removed test names are recorded in the package, not rejected, because removing a test that goes beyond the ticket is sometimes right. | Same: the wrong-version grid shows whether the remaining tests are enough |
| One fail-to-pass test is enough for acceptance. | Raise the bar once yield figures exist |
| New tests that fail only because a name is missing (import or compile error) could be satisfied by an empty stub. Reported as a warning today. | Stub control, 26 Nov |
| A probing test could print reference source in its failure message (up to 300 characters reach the test writer in a repair round). | Not planned; stated as a limitation |
| A package holds the solution next to the instruction. What a solver is given (instruction and repository only) is the harness's job. | Harbor export, with the interface work |
| The hand-written task leaves two of its own requirements untested. | Kept as material for the test-engineer reviewer |

## 6. Generation results so far

All runs on 21 Nov, one model for all three roles per run, reasoning effort low, no manual edit anywhere.
`gpt-6-luna` is OpenAI's cheapest current model ($0.10 in, $0.50 out per million tokens); `gpt-6.1-terra` costs
ten times as much. Figures come from `ledger/ledger.jsonl`.

| Repository | Model | Candidate | Outcome | Why | Model cost | Model time | Container time |
|---|---|---|---|---|---|---|---|
| Flask app | luna | Sort posts by date or title | Rejected | Tests were wrong (11 failed against a correct-looking reference); before the test writer had a repair round | $0.006 | 97 s | 5 s |
| Flask app | luna | Personal post archive | Rejected | The reference broke one existing test; neither repair round changed anything | $0.006 | 98 s | 10 s |
| Flask app | luna | Post body character limit | **Accepted** after one test repair round | Passed the three-state check | $0.008 | 142 s | 7 s |
| django-oscar | luna | Stable search ordering | Rejected | No new test fails without the feature: the proposed rule cannot be observed with the test suite's stand-in search backend | $0.011 | 163 s | 498 s |
| django-oscar | terra | Preferred default shipping methods | **Accepted**, no repair round | 44 new tests fail without the feature; 1,797 existing tests keep passing | $0.052 | 86 s | 374 s |

- Yield: 2 accepted of 5 candidates (cheapest model: 1 of 4; stronger model: 1 of 1). Far too few to call
  either a rate.
- Total model spend to date, including smoke tests and one stalled run: about $0.09 of the $2.00 cap.
- A django-oscar candidate takes 8 to 11 minutes end to end, most of it whole-suite runs.
- The three safeguards for django-oscar's unstable suite were exercised on a real task for the first time:
  three catalogue tests failed in one suite run, passed in the confirming rerun, and were not counted as
  regressions.
- What the rejections changed: the proposer is now told to check that existing tests can observe the area
  it picks, and django-oscar's recipe steers it away from search; the test writer may not finish with a test
  it knows is wrong.
- The one stronger-model run produced a larger, better-specified task at the first attempt. Whether that
  holds needs more candidates; at about $0.05 each the cap allows roughly 35 more.
