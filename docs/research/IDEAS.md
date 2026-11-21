# Candidate build options

**Status:** draft v2, 2026-11-19. Revised after the Principal Investigator review ([REVIEW.md](REVIEW.md)) and
the fact check ([VERIFIED.md](VERIFIED.md)). Updated with the Repo2RLEnv deep-dive ([sota/6-repo2rlenv.md](sota/6-repo2rlenv.md)).
Scored by the Hackathon Judge persona: see §4 and [JUDGE.md](JUDGE.md).

Background: [SOTA.md](SOTA.md). Deadline: 6 Dec 2026, 17 days from this draft.

## 1. Building blocks

Effort is a rough estimate in working days for one person. The reviewer sized the original full direction at
26–43 person-days, so treat every number here as optimistic until the spike gives real data.

| ID | Piece | What it delivers | Effort | Novelty status |
|---|---|---|---|---|
| P0 | **Foundation**: container runtime, model client, agent runner for the implementer, per-test-ID grading | Everything else needs this | 3–4 | Adopted practice |
| P1 | **Forward feature generation** that changes existing code: propose a feature from a small grid → instruction → reference → tests written with the reference hidden; two-round repair loop | Tasks like the organisers' discount-code example | 3–4 | Part of the remaining gap |
| P3 | **Automatic interface section** + check that every symbol the tests use is stated | Solvable specs | 1 | Adopted (IBM `swe-hints`) |
| P4a | **Controls and reruns**: stub control, 3–5 runs in random order | Flake evidence | 0.5 | Adopted |
| P4b | **Wrong-solution pool**: operator mutants + about five LLM-written wrong variants incl. a hard-coded cheat; up to two rounds of adding tests | Rejection counts per task; implementations shipped | 2–3 | Multi-variant version is part of the gap |
| P4c | **Independent solution** written from the instruction alone, by a different model if possible | Acceptance evidence per task | 1–2 | One-probe version exists (Repo2RLEnv) |
| P6 | **Pairwise variation table**: files and functions changed, overlap in existing code the tests execute, grid cell; a rename-only duplicate shown rejected | Observable variation with a negative control | 1.5–2 | Nothing found that reports it |
| P8 | **Funnel and cost per accepted task**, from logs | Evidence of responsible resource use | 0.5 | Adopted |
| P11 | **Blind human review** of every shipped task against the four defect classes; manual edits logged | Breaks the circularity of model-only evidence | 1 | Adopted |
| P12 | **Second repo**: two or three tasks with prompts frozen | Shows it generalises | 1–1.5 | Required by the rubric |
| P10 | **Submission**: sample packages, README, deck on the official template, demo video | Required deliverables | 3 | — |

Deprioritised after review (cut order, first to go at the top):

| ID | Piece | Why it was cut |
|---|---|---|
| P5 | Feature-modification tasks with a fourth test class | SWE-bench semantics already cover it; weak novelty |
| P2 | Removal-based generation | Standard practice, open tool exists, needs fragile runtime tracing |
| P7 | Solver difficulty probe or calibration loop | Unreliable at our scale; "hard" selects for "broken" |
| P4d | Separate exploit agent | Folded into P4b as a hard-coded cheat variant |
| P9 | Harbor export | Wait for the official interface; add as a hedge if nothing arrives by about 26 Nov |

## 2. Options

| | M. Reviewer's minimum | M−. Checkpoint fallback | R. Build on Repo2RLEnv | F. Fuller version |
|---|---|---|---|---|
| **Idea** | Invented features that change existing code, each with a test card and a variation table | Same, without the independent solution and the coverage-overlap column | Add a new generator and extra probes to an existing open tool | M plus Harbor export and a small two-model solver table |
| **Pieces** | P0, P1, P3, P4a, P4b, P4c, P6, P8, P11, P12, P10 | P0, P1, P3, P4a, P4b, P6 (reduced), P8, P11, P12, P10 | A new generator plus extra probes inside their codebase | M + P9 + reduced P7 |
| **Effort (one person)** | about 18–23 days | about 15–19 days | Not estimated; the deep-dive rates the quality-loop work as high | about 21–27 days |
| **Fits 17 days solo?** | No, unless estimates prove pessimistic | Tight | Unlikely | No |
| **Fits with 2–3 people?** | Yes | Yes | Possibly | Yes |
| **Main risk** | Forward generation yields too few valid tasks | Thin fairness evidence | **Not recommended.** Pre-alpha, 57,000 lines, daily commits; its quality loop runs only on Modal or Daytona; we'd be stranded if the official interface isn't Harbor; reads as a plugin | Schedule |

**Repo2RLEnv: borrow, don't fork.** The deep-dive recommends keeping our skeleton, adapting a few small
Apache-2.0 pieces with credit, and naming the tool on the slide:

- operator mutants (`pipelines/trajectory/mutants.py`, 74 lines);
- the variant × test outcome table (`pipelines/trajectory/assets/calibrate.py`);
- the feature-test prompt in `pipelines/trajectory/families/extend.py`;
- static gates for test strength, symbol collisions and duplicates (`pipelines/_oss_instruct.py`);
- probe wording (`quality/loop/prompts/review.md`) and yield/cost definitions (`docs/pipelines/economics.md`).

It also suggests making our package a valid Harbor task directory, so `harbor run -a oracle` / `-a nop` and
`repo2rlenv validate --deep --oracle` give a free outside check.

**Where we would differ from Repo2RLEnv** (from the deep-dive's comparison; it has each kind of check
somewhere, but not together on one task type):

| Element | Repo2RLEnv |
|---|---|
| Invented feature that changes existing code, with a regression set | Does not. Its invented tasks write one new file; its in-repo feature tasks take the feature from a recorded session or merged PR. |
| Tests written with the reference hidden | Does not |
| Several wrong variants per task, including a hard-coded cheat | Partly: one wrong-solution probe by default |
| Test card shipped inside the package | Does not: only a label and hash |
| Pairwise variation table with a negative control | Does not |
| Blind human audit | Does not: all reviews are model-run |
| Operator mutants, per-test matrix, interface notes, instruction-only solver | Has, or partly has |
| Funnel and cost per accepted task | Has. This is table stakes, not a differentiator. |

Decision rule from the review: start on M. If no forward-generated task passes the matrix without a manual
edit by **24 Nov**, fall back to M−.

## 3. Inputs that change the choice

| Input | Status | Effect |
|---|---|---|
| Team size | Unknown | Solo points to M−; two or more makes M realistic |
| Model credits before 6 Dec | Unknown; the event page can be read as finalists-only | Without credits, model spend is ours and task count shrinks |
| Official task interface and repos | Unpublished | Decides the package format and P9 |
| Yield of forward feature generation | Unmeasured anywhere | A 1–1.5 day spike on a stand-in app repo settles scope |
| Container runtime on the dev machine | Not installed | P0 can't start without it |

## 4. Judge's scoring and recommended plan

From [JUDGE.md](JUDGE.md). The scores are one reviewer persona's judgement of what would plausibly be
delivered by 6 Dec. No task has been generated yet, so treat them as a way to compare options, not as a
forecast.

### Scores (weighted total out of 100)

| | Goes well | Goes badly | Judge's bet: one person | Judge's bet: 2–3 people |
|---|---|---|---|---|
| Typical competing team | 50.5 | | | |
| Strong competing team | 61 | | | |
| M, reviewer's minimum | 77 | 51.5 | 57 | 71 |
| M−, fallback | 74 | 57 | 63 | 71 |
| R, build on Repo2RLEnv | 54 | 32.5 | 40 | 45 |
| F, fuller version | 77.5 | 48 | 50 | 68 |
| **Judge's recommendation** (M− with visible evidence) | 81 | 62 | 67 | 76 |

The Judge's guess at thresholds: about 65 for the top ten, about 75 to contend for the top three. A gap
under eight points is within judge-to-judge noise. Team size drives the spread most, then the yield of
forward generation.

### Pieces the Judge added (no earlier document planned them)

| ID | Piece | Why |
|---|---|---|
| N1 | **Evidence card and task gallery in Markdown**: a `TEST_CARD.md` per task and an index of all tasks | Judges read what GitHub renders, not `evidence.json` |
| N2 | **Demo mode**: a fast live path of 3–4 minutes, a labelled replay, a plan for a live rejection, a keyless re-validation command | "A live demo generating and validating a package" is a required deliverable, and nobody knows how long one package takes |
| N3 | **Requirement-to-test mapping** | The event page's first "how to stand out" item is "Prove each implementation meets its requirements" |
| N4 | **Regression control**: a variant that breaks existing behaviour must be caught | Shows the regression set actually exercises the changed code |
| N5 | **Rejected candidates shipped**, with the funnel broken down by rejection reason | Makes the guardrails visible |
| N6 | **Official-interface alignment and stack risk** | Unbudgeted. If the repos are JavaScript with a database, borrowed Python tooling doesn't apply. |

### Recommended plan: M− with the evidence made visible, built in tiers

| Tier | Pieces | Days | Judge's score if it goes well |
|---|---|---|---|
| 0. Gates | P0, P1, N6, P10 | 9.5–14 | no submission without these |
| 1. Floor | Funnel with rejected candidates (P8 + N5), stub and reruns (P4a), operator mutants, evidence cards (N1), demo mode (N2), second repo (P12) | about 5 | about 67 |
| 2. Margin | Two or three model-written wrong variants incl. a cheat and a regression-breaker (N4), interface section with requirement mapping (P3 + N3), reduced variation gallery (P6), human review (P11) | about 5 | about 78 |
| 3. Stretch | Independent solution (P4c), a second model, one "changes an existing rule" task, coverage-overlap column | 2–4 | about 81 |

Other changes the Judge asks for:
- Ship six to eight tasks, not twelve.
- Run the second-repo check on the organisers' other supplied repositories, with prompts frozen at a tagged commit.
- Skip the rounds of adding tests to catch surviving wrong variants.
- Present the wrong-solution pool as a grid of implementations against tests, with the cheat row labelled
  "shortcut attempt, rejected". The event tagline is "tests that AI models can't shortcut".

### Milestones

| Date | Milestone |
|---|---|
| Now | Git repository, container runtime installed, email to organisers, deck template downloaded, start with whatever model key is in hand |
| 21 Nov | An agent running in a container, with cost and time logging on |
| 24 Nov | One forward-generated task passes the matrix with no manual edit; yield, minutes and cost recorded |
| 26 Nov | Per-test results, stub, reruns, mutants, a first test card, three accepted tasks, a rough two-minute screen capture |
| 27 Nov – 3 Dec | Wrong variants, interface section and mapping; batch to six to eight tasks; tag the commit; run the other repos unchanged; gallery, funnel, human review, demo mode |
| 3 Dec | Code freeze |
| 4–5 Dec | Video, deck, clean-clone test; submit on 5 Dec |

### Three things that must be true by 6 Dec for a top-three place (Judge's view)

1. One command on the supplied repo produces an accepted package in an uncut take, and the same command with
   unchanged prompts yields at least two accepted tasks on a second supplied repo.
2. Every shipped task has a one-page record readable in thirty seconds and re-runnable with one keyless command.
3. Reading only the titles of six to eight tasks, a judge sees different behaviours, rules and interactions,
   and a randomly opened instruction reads like a real ticket.

**Most likely failure:** the foundation and forward generation eat the schedule, and the video and deck
shrink to the last 36 hours.

### Decisions the Judge needs from us

1. How many people, and how many hours a day until 6 Dec?
2. Which model key do we have today, and what is the spending cap?
3. Have the interface and the three repos arrived, and in what stack?
4. Who reviews the tasks, and is it someone other than the builder?
5. What is the policy on hand-fixed tasks?
6. Is the goal the top ten or the top three, and can someone travel to New Delhi on 20 Dec?
7. What goes in the public repository?

The full list of ten is in [JUDGE.md §8](JUDGE.md).
