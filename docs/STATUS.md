# Status and next steps

**Updated:** 5 Dec 2026 (decisions 23–30). **Deadline:** 6 Dec 2026.

> **5 Dec in brief.** The organisers' guide requires one of three starter repositories and the Harbor 0.25
> interface. The submission's tasks therefore come from **pallets/click 8.5.1** (decision 23), exported to Harbor
> (decision 24).
>
> - **First run:** accepted 8 of 8 candidates, but all eight changed parameter conversion in `types.py`.
> - **Second run:** a batch of six, steered elsewhere, accepted 4 and rejected 2 ($1.08).
> - **Shipped:** five tasks chosen for spread (decision 29), each with Harbor nop 0.0 and oracle 1.0. The other
>   seven accepted tasks are in `examples/click-not-shipped/`.
> - **Spend:** the 14 click candidates cost $2.00 of model calls.
> - **Reviews:** a reviewer panel on Gemini reviewed all five and the set.
> - **Fix after review:** the final review found that click's pager tests failed in our environment without
>   `less`. The environment now installs it, and the five tasks were checked again (decision 30).
> - **Earlier tasks:** the tasks made before the guide arrived are in `examples/earlier-stacks/` (decision 28).
>
> Live figures: [DASHBOARD.md](../DASHBOARD.md) and [GALLERY.md](../GALLERY.md). **Sections 2–6 below describe
> the state on 30 Nov and are kept as history**; their figures (a $2 cap, eight tasks on four repositories)
> are out of date. **Team:** two people, Tarun Prajapati (leader) and Shubham Jain (decision 27).

For the numbers and the roadmap at a glance see [DASHBOARD.md](../DASHBOARD.md), which is generated; the
plan behind it is [roadmap.toml](roadmap.toml). This page is the entry point for the detail: where each part of the planning is written down, what state the project is in,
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
| Checking side | **Built and tested.** One environment image per repository; each state runs in a fresh container with the network off; results are graded per test. On top of the three states, a **wrong-version grid** decides acceptance: the tests must catch at least 80% of wrong versions of the reference, overall and per kind. Design and limits in §5. |
| Generation side | **Built and run on a real model.** Proposer, implementer and test writer, each in its own working copy with its own write permissions; one repair round per side; then the grid, a gap hunter that reads the tests, and one strengthening round for the test writer. Every candidate ends as a package or as a rejection with a reason. Results in §6. |
| Tasks | **Eight accepted under the full gate, with no manual edit, on all four repositories**: django-oscar 2, Spring PetClinic 2, Express 3, Flask app 1. All eight passed their latest re-check. django-oscar's *Preferred default shipping methods* lost its verdict on 29 Nov when a whole-suite run hung on a GitHub runner; it was accepted again in a local re-check on 30 Nov (51 fail-to-pass, 1,803 still passing, stub control passed, 37 of 37 wrong versions caught). In every accepted task the gap hunter's ten wrong versions got past the first tests and were caught after one strengthening round. Each has an evidence card (`CARD.md`); all are in [GALLERY.md](../GALLERY.md) with the funnel. Names, counts and costs are in [DASHBOARD.md](../DASHBOARD.md); three earlier candidates were rejected with reasons. Since 30 Nov the dashboard and gallery count verdicts, so a task that fails a later re-check is listed apart. |
| Model and spend | OpenAI, through the owner's key; cap 2 US dollars, enforced in code. Spent so far: $1.14, so $0.86 is left, roughly six more candidates. |
| Own tests | 154, all passing on GitHub's CI (30 Nov); 27 of them run real containers and are skipped on a machine without the environment images. |
| Code review | Three rounds of review fixes merged on 30 Nov: `.git` read-only inside containers and hardened git on the host; one crash no longer ends a batch; containers and working copies cleaned up, including on SIGTERM; host-mode validation retired; one diff reader, which also handles nested repositories, gitlinks and diff sections with no `---`/`+++` lines; dead code removed. A killed baseline run is now repeated once. |
| Reviewer findings | Fed into the roles' instructions, never into a task (an edit to a task would be a manual edit). The reviewers' wrong implementations for the django-oscar task are kept in `workspace/audit-oscar-prefdefaults/` as material for the wrong-version grid. |
| Version control | Git repository since 21 Nov, pushed to a **private** GitHub repository (`nexkrit-coding-task-factory`). It must be made public before the submission. Generated tasks under `output/` are committed; working copies, transcripts and logs are not. |
| Container runtime | Working since 21 Nov. Every state runs in a Docker container; the code needs only the `docker` command, so it runs the same on a developer machine, in GitHub Codespaces and in GitHub Actions. |
| Repositories | Three stacks on one pipeline, see §3: django-oscar (Python, pytest), Spring PetClinic (Java, Maven), Express (JavaScript, mocha); the Flask tutorial app is the fast fixture. |
| Task interface | No official specification in hand. We use the package layout from the explainer and keep it Harbor-compatible. See [HACKATHON.md §4](HACKATHON.md). |
| Models | `gpt-6.1-terra` for every role ([DECISIONS.md](DECISIONS.md), decision 20, 29 Nov). The code stays model-agnostic. |
| Reviewer agents | Seven definitions in `.claude/agents/`. Used on 21 Nov: the benchmark auditor on the checker and on the generation pipeline, and four task reviewers on the first accepted task. The in-pipeline version of the task panel, on a different model family, is still to build. See [DECISIONS.md](DECISIONS.md). |
| Deck | Official template in hand; draft content in [DECK.md](DECK.md). Due with the submission on 6 Dec. Team name: NEXKRIT. |

## 3. Repository trial (run 21 Nov)

Each suite ran inside its own environment image with the network off. Recipes are in [recipes/](../recipes/).

| Repository | Stack | Size | Tests | Image build | One suite run | Result |
|---|---|---|---|---|---|---|
| `django-oscar/django-oscar` (6.6k stars, BSD-3) | Python, Django | about 38,000 lines | 1,812 | 50 s | about 175 s on 4 cores | 1,797 pass in all four baseline runs. 7 fail every time on the in-memory database. 6 pass in some runs and fail in others, and across all runs so far about a dozen different tests have done so. One run in five hung until a per-test time limit was added. |
| `spring-projects/spring-petclinic` (9.7k, Apache-2.0) | Java 17 code on a Java 25 image, Spring Boot | about 1,900 lines | 79 | 91 s | 14–15 s | 77 pass in both runs; 2 skipped (they need a database container) |
| `expressjs/express` (MIT) | JavaScript, mocha | about 2,800 lines | 1,282 | 48 s | 1.5 s | 1,282 pass in three runs |
| `pallets/flask`, tutorial app `flaskr` (75k, BSD-3) | Python, Flask | about 600 lines | 24 | 8 s | 0.7 s | 24 pass in three runs |

Not trialled: `saleor/saleor` and `fastapi/full-stack-fastapi-template`. Both need a PostgreSQL server next to
the tests, which the other three do not.

**Working choice** (the owner can overrule; changing it costs one recipe file). Express was added on 21 Nov at
the owner's request, so that the pipeline is shown on three stacks and not fitted to one:

- **Main: django-oscar.** Baskets, offers, vouchers and shipping are the same kind of rule as the organisers'
  discount-code example, and about 1,800 stable tests make a strong regression set.
- **Second: Spring PetClinic.** A different language and build tool, to show the pipeline is not tied to
  Python. Small, so features will be simpler.
- **Third: Express.** JavaScript and a third test runner; the suite takes 1.5 seconds.
- **Fixture: flaskr.** Under a second per run; used for the factory's own tests and the live demo.

What django-oscar costs us:

- A whole-suite run takes about 3 minutes, so each candidate task needs roughly 3–6 minutes of checking,
  and about 3 more when a regression has to be confirmed. While writing code, agents run only the relevant
  test files (a few seconds).
- **Its suite is unstable when run in parallel on the in-memory database.** A different handful of tests
  fails from run to run, and one full run in five hung. Three measures are in place: a 120-second limit per
  test, so a hang becomes one failed test; a baseline repeated four times, with unstable tests left out of
  the regression set; and a second suite run whenever a regression appears, which counts only if the test
  fails both times. All three have since been exercised on real django-oscar tasks (§6).
- Its tests run on an in-memory database through the project's own `--sqlite` switch, not on PostgreSQL as
  in the project's CI. The seven tests that always fail there are recorded and excluded.
- If the instability costs too much on real tasks, the fallbacks are running the suite serially (slower,
  not yet timed) or making Spring PetClinic the main repository.

## 4. Next steps

### Needed from the team owner

As of 5 Dec, the open items are: author review of the click tasks, the walkthrough video (script in
[VIDEO.md](VIDEO.md)), making the repository public, and submitting on Hack2skill. The cap is $5 (decision 25);
the Gemini key is in place (decision 26); the team leader is Tarun Prajapati. The table below is as of 30 Nov.

| # | Item | When |
|---|---|---|
| 1 | *(a local set-up item, kept out of the repository)* | |
| 2 | ~~Go-ahead for a Git repository and first commit~~ Done 21 Nov (private repository). Still to do: make it public | Before 5 Dec |
| 3 | ~~A model API key~~ Done 21 Nov (OpenAI key, in the local `.env`) | |
| 4 | ~~A spending cap~~ Done 21 Nov: 2 US dollars. Optional: also set a monthly budget on the provider's dashboard, since the cap in code only guards calls made by this project | |
| 7 | Review the accepted tasks under `output/tasks/` and the two reviewer briefs (`review/panel.md`, written before the grid): ship as is, drop, or regenerate (decision 21 rules out manual edits) | **Overdue** (was 27 Nov) |
| 9 | ~~Raise the spending cap or not~~ Decided 30 Nov: keep it at $2 for now ($0.86 left, about six candidates); revisit if the author review rejects more tasks than that replaces. [DECISIONS.md](DECISIONS.md), decision 22 | |
| 10 | Check the Actions minutes left this month (Settings, Billing); a django-oscar run uses about 30 | **Overdue** (was 25 Nov) |
| 11 | A key for a second model vendor, for the in-pipeline reviewer panel, or agree to drop it and state it as a limitation | **Due today** (30 Nov) |
| 8 | ~~Long runs need a machine that stays awake~~ Done 22 Nov: the **Task factory** workflow runs generation and the grid on GitHub Actions (start it from the Actions tab). The model key is a repository secret, added by the owner | |
| 5 | Your name as team leader, for slide 1 | Before 4 Dec |
| 6 | ~~Policy on hand-fixed tasks~~ Decided 30 Nov: only unedited tasks ship; a task that fails review is dropped or regenerated, never hand-fixed. [DECISIONS.md](DECISIONS.md), decision 21 | |

### Build order

From the Judge's plan in [research/IDEAS.md §4](research/IDEAS.md). Dates are the checkpoints it set.

| By | Milestone | State |
|---|---|---|
| 21 Nov | Repositories trialled in containers; two picked | **Done** |
| 21 Nov | Foundation: container runner, per-test results, model interface with scripted stand-in, agent loop, cost and time ledger | **Done** (no real model adapter yet) |
| 21 Nov | A hand-written task's reference and tests validated inside a container, with timing | **Done** (flaskr, about 3 s) |
| 22–23 Nov | Real model adapter behind the interface; proposer, implementer and test-writer roles; rejected candidates logged with reasons | **Done 21 Nov** |
| 24 Nov | One invented feature passes the three-state check with no manual edit. Record yield, minutes and cost. **If this fails, cut scope as IDEAS.md describes.** | **Met 21 Nov**, on the Flask app and on django-oscar. Yield, minutes and cost are in §6; the sample is five candidates |
| 26 Nov | Stub control, reruns of the tests-only state, mutants, first evidence card, three accepted tasks | Grid done 21 Nov (it replaces plain mutants); tasks and evidence cards done. Stub control and reruns done 29 Nov. Re-checked: all eight, all valid (the shipping task locally on 30 Nov, after a suite hang on GitHub's runner) |
| 27 Nov – 3 Dec | ~~Wrong versions~~, ~~second repository~~ (plus a third), ~~six to eight tasks~~ (eight, 23 Nov), ~~gallery~~ and ~~funnel~~ (24 Nov); ~~requirement-to-test map~~ (29 Nov); still to do: reviewer panel (needs item 11), author review (item 7), ~~demo mode with a replay option~~ (recorded 29 Nov; `task-factory demo --replay` needs no key), ~~model choice per role~~ (29 Nov, decision 20), ~~cheap guardrails~~ (29 Nov), ~~review fixes~~ (30 Nov), ~~re-check retry and verdict counts~~ (30 Nov) | Needs items 7 and 11 |
| 3 Dec | Code freeze | |
| 4–5 Dec | Video, deck, technical explanation (reused components, manual-edits log, limitations), clean-clone test, repository made public; submit on 5 Dec (deadline 6 Dec) | Needs items 2 and 5 |

Order of work for 30 Nov – 3 Dec (everything planned for 29 Nov is done):

1. ~~Win back the shipping task~~ Done 30 Nov: a re-check now repeats a killed run, and the local re-check passed.
2. ~~Make DASHBOARD.md and GALLERY.md count verdicts, not folders~~ Done 30 Nov.
3. Reviewer panel, or its removal stated as a limitation (item 11).
4. A clean-clone test before the freeze, so problems surface while code can still change.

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
| **The grid is only as sharp as its wrong versions.** Mechanical changes and versions written without sight of the tests were all caught even by tests a reviewer had shown to be weak (27 of 27 on django-oscar, where the reviewer got 19 of 40 past). Only the gap hunter, which reads the tests, found those gaps. | Keep the hunter in the gate; compare it against reviewer-written versions on every repository; consider a second hunter round |
| The sentences the test writer is told in the strengthening round are written by a role that has read the reference. | Stated as a limit; every sentence is stored in the evidence |
| A survivor can be excused as "unobservable" by a model's judgement. | Both rates are published; no survivor has been excused so far |
| On a two-core GitHub runner a django-oscar re-check lost tests inside the whole suite (22 Nov); the same tests pass alone and in the suite on a four-core machine, twice. Cause not found. | django-oscar is checked locally for now; the full report of any dropped strengthening round is now kept in the package |
| django-oscar's suite sometimes hangs until the 900 s limit. During generation a killed check is repeated once, and since 30 Nov so is a killed baseline run. Since 30 Nov a re-check (`task-factory validate`) repeats a killed run too; before that, one hang cost the shipping task its verdict on 29 Nov. | Find the hanging test or run that suite with fewer workers |
| A repair or strengthening round cannot remove a test without it showing: removed tests are recorded, and strengthened tests that remove any are dropped. In a repair round removal is still allowed. | Revisit with yield figures |
| One fail-to-pass test is enough for acceptance. | Raise the bar once yield figures exist |
| New tests that fail only because a name is missing (import or compile error) could be satisfied by an empty stub. Closed for Python on 29 Nov by the stub control; Java and JavaScript tasks still get only the warning. | Stub control, 29 Nov |
| A probing test could print reference source in its failure message (up to 300 characters reach the test writer in a repair round). | Not planned; stated as a limitation |
| A package holds the solution next to the instruction. What a solver is given (instruction and repository only) is the harness's job. | Harbor export, with the interface work |
| The hand-written task leaves two of its own requirements untested. | Kept as material for the test-engineer reviewer |

## 6. Generation results so far

### After the wrong-version grid (21 Nov, later)

Model `gpt-6.1-terra` for every role. "Caught" counts wrong versions the tests catch, of those that could be run.

| Repository | Task | Three states | Wrong versions caught | Model cost | Notes |
|---|---|---|---|---|---|
| Express | Strict JSONP callback names | 7 fail-to-pass at first, 1,282 keep passing | 22 of 23; the hunter's 10 went from 0 caught to 10 | $0.08 to generate, $0.05 for the full grid | Accepted at the first attempt, then re-checked with the gap hunter on GitHub Actions (22 Nov). The one survivor is a change with no effect in JavaScript |
| Spring PetClinic | Prevent duplicate visit bookings | 17 fail-to-pass after strengthening (5 at first), 77 keep passing | 25 of 25; the hunter's 10 went from 0 caught to 10 | $0.11 to generate, $0.04 for the full grid | Accepted at the first attempt, then re-checked with the gap hunter on GitHub Actions (22 Nov) |
| Flask app | Post body character limit (from §6 below) | 16 fail-to-pass, 24 keep passing | 32 of 32; the hunter's 10 went from 0 caught to 10 | $0.05 for the grid | Tests grew from 11 to 25 in one strengthening round |
| django-oscar | Preferred default shipping methods (from below) | 53 fail-to-pass after strengthening (44 at first), 1,797 keep passing | 37 of 37; the hunter's 10 went from 0 caught to 10 | $0.03 per grid run | **Accepted on 22 Nov, third attempt at the strengthening round.** The first was lost to a suite hang; the second, on a two-core GitHub runner, lost tests inside the whole suite although the same tests pass locally; the third ran locally |
| Express | Minimal responses for write requests; Opt-in JSON hijacking prefix | 30 and 18 fail-to-pass, 1,282 keep passing | 34 of 34 and 23 of 23 | $0.11 and $0.12 | Both generated on GitHub Actions on 22 Nov and accepted at the first attempt, hunter included |

A check of the grid itself: a reviewer had written 40 wrong versions of the django-oscar task by hand and run
them. Replayed through the grid, all 40 verdicts agree (21 caught, 19 not).

### Before the grid (21 Nov, earlier)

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

- Yield under the three-state check alone: 2 accepted of 5 candidates (cheapest model: 1 of 4; stronger
  model: 1 of 1), then 2 of 2 on Express and PetClinic. Far too few to call any of it a rate.
- Total model spend to date, including smoke tests, the grid runs and one stalled run: $0.37 of the $2.00 cap.
- A django-oscar candidate takes 8 to 11 minutes end to end, most of it whole-suite runs.
- The three safeguards for django-oscar's unstable suite were exercised on a real task for the first time:
  three catalogue tests failed in one suite run, passed in the confirming rerun, and were not counted as
  regressions.
- What the rejections changed: the proposer is now told to check that existing tests can observe the area
  it picks, and django-oscar's recipe steers it away from search; the test writer may not finish with a test
  it knows is wrong.
- The one stronger-model run produced a larger, better-specified task at the first attempt. Whether that
  holds needs more candidates; at about $0.05 each the cap allows roughly 35 more.
