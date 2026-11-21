# Research plan: building the knowledge corpus

**Status:** research closed on 2026-11-19. Done: SOTA baseline ([SOTA.md](SOTA.md)), reviewer critique ([REVIEW.md](REVIEW.md)), fact check ([VERIFIED.md](VERIFIED.md)), Judge scoring ([JUDGE.md](JUDGE.md)), build options ([IDEAS.md](IDEAS.md)). The seven deeper tracks below were not run; the reviewer and the Judge both advise moving to building instead. **Written:** 2026-11-19. **Submission deadline:** 6 Dec 2026.

## 1. Purpose

Build a cited, checked knowledge base on the current state of the art in automated coding-task generation.
We use it for two things:

1. **Build well:** reuse proven techniques and open-source code so we don't reinvent them.
2. **Build something new:** find what nobody does yet, and aim our originality there.

What we already have: [SWE_BENCH.md](../SWE_BENCH.md) and [RELATED_WORK.md](../RELATED_WORK.md) (SWE-bench,
Harbor, SWE-smith, SWE-rebench, SWE-Gym, R2E-Gym, LiveCodeBench). This plan goes wider and deeper from there.

## 2. Design decisions the research must answer

Research that doesn't change a decision is wasted. Every track feeds at least one of these.

| # | Decision | Judging criterion |
|---|---|---|
| D1 | **How do we generate feature tasks?** Forward (propose a feature, then implement it), backward (remove an existing tested feature, task = add it back), or mirror real commit history? | Implementation, Variation |
| D2 | **How do we prove tests are good**, beyond the 3-state matrix? (Mutation testing, wrong-solution rejection, alternative-solution acceptance.) | Validity |
| D3 | **How do we measure and guarantee variation** between tasks? | Variation |
| D4 | **Which agent harness** writes the reference solution, and which one acts as the solver? | Implementation |
| D5 | **Which package format**, and how do we stay compatible with existing harnesses (Harbor)? | Implementation, Impact |
| D6 | **Which bounded self-improving loops** are worth building (repair, difficulty calibration, strategy budget)? | Originality |
| D7 | **How do we show impact?** For example: run real models on our tasks and show the tasks separate strong from weak models. | Impact |

## 3. Research tracks (one agent each, run in parallel)

| Track | Topic | Starting points (to verify, not a closed list) | Feeds |
|---|---|---|---|
| **A** | **Feature-development benchmarks.** Our track's exact niche. How do others define, build and test feature tasks? | FEA-Bench, SWE-Dev, NoCode-bench, FeatBench, Commit0, DevBench | D1, D3 |
| **B** | **Task-generation pipelines and their code.** Deep dive into repos we could build on: structure, license, what's reusable. | SWE-smith (code level), SWE-rebench, R2E-Gym, SWE-Flow, SWE-Synth, Multi-SWE-bench, RepoST | D1, D4 |
| **C** | **Test generation and test-quality checking.** | Mutation testing tools, UTBoost, SWE-bench+ (weak-test critique), PatchDiff, flaky-test detection, property-based testing | D2 |
| **D** | **Self-improving and adversarial loops.** Ideas, not code reuse. | Absolute Zero (proposer/solver self-play), self-play SWE-RL, Darwin Gödel Machine, adaptive-difficulty generation | D6 |
| **E** | **Agent harnesses, sandboxes and task formats.** | OpenHands, SWE-agent, mini-SWE-agent, Claude Agent SDK, Harbor adapters, Terminal-Bench, Docker / Modal / E2B | D4, D5 |
| **F** | **Benchmark quality science.** Contamination, shortcuts, reward hacking, spec ambiguity, difficulty calibration, diversity metrics. | SWE-bench Verified rubric, SWE-bench Pro, SWE-Lancer, ImpossibleBench, reports of agents gaming benchmarks | D2, D3, D7 |
| **G** | **Landscape and sponsor scan.** GitHub search for similar projects (including other hackathon entries). What Innodata sells and cares about. How data vendors build SWE tasks commercially. | GitHub topic/keyword search; Innodata's public pages; vendor blogs | D7, novelty |

### What each track agent delivers

One report at `docs/research/tracks/<letter>-<topic>.md`, containing:

- **Project cards** in one fixed template: what it is, how tasks are generated, how they're validated, size and
  date, license, link to code, what we could borrow, limitations.
- **Answers to that track's decisions**, with a recommendation.
- **Surprises:** anything that contradicts our current design.

Rules for every agent:
- Every fact carries a source URL.
- Write "not found" instead of guessing.
- Mark anything read only through a summary, not the original text.
- Flag conflicting numbers; don't pick one silently.
- Prefer 2025–2026 sources and note each source's date.

## 4. Supervisor agents (two personas)

| Persona | Role | When |
|---|---|---|
| **Principal Investigator**: a sceptical senior benchmark researcher | Reads all track reports. Lists gaps, contradictions, unsupported claims and missed projects. Writes the follow-up questions. Decides when the corpus is good enough. | After the track reports; again after follow-ups |
| **Hackathon Judge**: an Innodata jury member using the official 5-criterion rubric | Scores each candidate idea against the weights (25/25/20/15/15). Attacks novelty claims ("has someone already done this?"). Flags scope that won't fit before 6 Dec. | After the idea list is drafted |

The supervisors never do primary research. They only read, criticise and direct. That keeps their review
independent of the agents whose work they check.

## 5. Phases

```
Phase 0  SOTA baseline  5 agents, one per pipeline stage (DONE 2026-11-19)    → sota/*.md, then SOTA.md
                          1 task-generation pipelines (the field overall)
                          2 feature-development task benchmarks
                          3 coding agents, harnesses and sandboxes
                          4 test generation and test quality
                          5 benchmark quality and self-improving loops
                        The tracks below then go deeper only where Phase 0 leaves gaps.
Phase 1  Fan-out        7 track agents in parallel                        → tracks/*.md
Phase 2  Review         Principal Investigator reads everything           → REVIEW.md (gaps + follow-ups)
Phase 3  Follow-up      up to 4 targeted agents on the gaps               → appended to tracks/
         Verification   1 agent re-checks the facts we plan to build on
                        (licenses, "code exists and runs", key numbers)   → VERIFIED.md
Phase 4  Synthesis      main session writes:
                          SOTA.md   who does what, in one comparison table
                          GAPS.md   what nobody does yet
                          IDEAS.md  candidate novel ideas, each with effort and risk
Phase 5  Judgement      Hackathon Judge scores IDEAS.md                   → ranked shortlist
Phase 6  Decisions      we pick; update ARCHITECTURE.md roadmap           → DECISIONS.md (D1–D7 answered)
```

You review at two points: after Phase 2 (is the research heading the right way?) and after Phase 5 (which
ideas do we build?).

## 6. Corpus layout

```
docs/research/
├── PLAN.md            this file
├── INDEX.md           map of the corpus + reading order
├── tracks/            A…G reports with project cards
├── REVIEW.md          Principal Investigator's critique and follow-ups
├── VERIFIED.md        re-checked facts we depend on
├── SOTA.md            comparison table across all projects
├── GAPS.md            open problems = novelty opportunities
├── IDEAS.md           candidate ideas + Judge scores
└── DECISIONS.md       answers to D1–D7
```

## 7. Hypotheses to test (early out-of-the-box candidates)

These are guesses. The research should confirm, improve or kill each one.
**Verdicts after Phase 0 are in [SOTA.md §4](SOTA.md#4-verdict-on-our-five-hypotheses).**

1. **Feature removal ("backward generation").** Pick an existing feature that has tests, remove it cleanly, and
   make the task "add it back". The original code is the reference solution, so it is valid by construction.
   Risk: is this "realistic feature development", or a bug-injection variant? Has someone done it? (Tracks A, B)
2. **Solver-in-the-loop difficulty calibration.** Run a cheap solver agent on every task. Trivially solved
   tasks are regenerated harder. Report the solve-rate spread as evidence. (Tracks D, F)
3. **Test strength as a number.** Score each task's tests by how many mutated or deliberately wrong solutions
   they reject, and publish that score in the evidence. (Track C)
4. **Variation as a number.** Measure how different tasks are (files touched, behaviour type, rule
   interactions) and steer generation toward uncovered areas. (Tracks A, F)
5. **Shortcut audit.** An adversarial agent tries to pass the tests *without* implementing the feature
   (hard-coding, special-casing). Tasks that can be gamed are rejected. This matches the event tagline, "tests
   that AI models can't shortcut". (Track F)

## 8. Size and cost

- About **13 agents** in total: 7 tracks, 2 supervisor passes, up to 4 follow-ups, 1 verifier. Run in 3 rounds.
- Earlier research agents in this project used roughly 90–120k tokens each, so expect **about 1.5–2M tokens**.
- Wall-clock: roughly 20–30 minutes for the fan-out, similar again for review and follow-ups.
- Cheaper option: run only tracks A, B, C and F first (the ones that feed Validity and Variation, 45% of the
  score), then decide whether D, E and G are worth it.
