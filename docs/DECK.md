# Submission deck: template and draft content

**File:** `Innodata _ IDEA SUBMISSION.pptx`, the organisers' template, added 2026-11-20. It is kept locally and is
not part of the repository.
**Status:** template read; draft content below is proposed, nothing has been changed in the deck file yet.

The explainer notes say the deck must be "built strictly using the official template in the Hack2skill
dashboard". This file is that template: keep its eleven slides, their order and their headings.

## 1. What the template is

| Property | Value |
|---|---|
| Slides | 11: a title slide, nine content slides, a closing image |
| Size | 16:9, 10 × 5.625 inches |
| Made in | Google Slides (shape names start with "Google Shape") |
| Fonts | League Spartan (body) and League Spartan Medium (headings), 18 pt. This is a Google font, so PowerPoint will substitute it unless it is installed. Editing in Google Slides avoids that. |
| Text area per slide | One box of about 9.3 × 4.4 inches. At 18 pt that holds roughly 12 lines, or 90–110 words, and less once a diagram is added. |
| Speaker notes | None |

The file name says "IDEA SUBMISSION", but there is no separate idea round: the team owner confirmed on
2026-11-20 that the deck is due with everything else on 6 Dec.

## 2. What is in it now

Slides 2–6 and 8–10 already carry draft answers (the text with a white highlight). Slides 1 and 7 are empty.

| # | Template heading | Draft text now in the file | Problem with the draft |
|---|---|---|---|
| 1 | Team Name / Problem Statement / Team Leader Name | Empty | Team name is NEXKRIT; leader name still to add |
| 2 | Brief about the Idea | A pipeline that generates "feature requirements, reference implementations, synthetic images, and verifiable reference answers" for "coding and multimodal capabilities" | Mixes Track 1 and Track 2. The rule is one track per team. |
| 3 | Opportunity: how is it different, how does it solve the problem, USP | "Unlike manual benchmark creation…", "measures true reasoning performance while preventing test data leakage" | Compares against manual creation, when automated tools already exist. We have no evidence for the reasoning or leakage claims. |
| 4 | List of features | Task generation incl. "synthetic visual test cases"; a test runner that "calculates accuracy metrics" | Track 2 content again. The template's hint line ("It is always better to add a few visual representations…") is still on the slide. |
| 5 | Process flow or use-case diagram | One sentence; no diagram. Says the pipeline "runs target AI models" | No diagram. Running solver models is not in the plan. The template's hint line is still there. |
| 6 | Wireframes / mock diagrams (optional) | "command-line and web dashboard interface" | No web dashboard is planned; the explainer says a command line is enough. |
| 7 | Architecture diagram | Empty | Needs the diagram |
| 8 | Technologies | "Python, open-source automation frameworks, Claude Code API, multimodal LLM APIs, and pytest or Harbor" | Vague, and includes Track 2 items |
| 9 | Estimated implementation cost (optional) | "organizer-provided Claude Code subscriptions, event model API credits" | The event page offers credits to finalists only and never mentions Claude Code subscriptions. If you have been told otherwise, that changes our cost plan; see [STATUS.md](STATUS.md). |
| 10 | Add as per the requirements of the hackathon | A list of deliverables | Fine as a start; should link to the real artefacts |
| 11 | Closing image | — | Nothing to do |

## 3. Proposed content

Written for the jury. Square brackets mark numbers that must come from real runs; none exist yet, and the
deck should not go out with a guessed figure. The claims follow the rules in [research/SOTA.md](research/SOTA.md):
no "first" or "only", and reused work is named.

### Slide 1

- **Team Name:** NEXKRIT
- **Problem Statement:** Track 1: Coding Task Factory
- **Team Leader Name:** *(to be added by the owner)*

### Slide 2: Brief about the idea

> Give it a working repository and it writes feature-development tasks like the discount-code example in the
> problem statement. For each task it proposes a feature that changes existing code, writes the requirements,
> builds a reference implementation, and writes the tests from the requirements alone.
>
> A task is accepted only if the reference passes, the untouched repository fails the new tests, a set of
> deliberately wrong implementations fails, and every test that passed before still passes. Each package
> carries a one-page record of those results that anyone can re-run with one command.

### Slide 3: Opportunity

> **How is it different?** Published tools mostly create tasks by removing an existing feature, or by taking
> the feature from a merged pull request. This pipeline invents the feature and still changes existing code,
> so the repository's own tests act as the regression check.
>
> **How does it solve the problem?** Audits of well-known coding benchmarks found many tasks with tests that
> were too strict, too weak or unclear. We check each task against those failure types before accepting it.
>
> **USP:** the evidence is visible per task. Every package shows which implementations its tests accept and
> reject, including a shortcut attempt, with the cost and the rejected candidates published too.

One line of credit at the foot: "Checks adapted from published practice (PROBE, SWE-ABS, Repo2RLEnv, IBM
swe-hints); full list of reused parts in the README."

### Slide 4: Features

Left half, five short lines; right half, a screenshot of one evidence card.

> - Feature tasks generated from any repository with a test suite
> - Tests written without sight of the reference solution
> - Three-state check per test: before, with the feature, feature removed
> - Wrong-implementation grid: stub, small code mutations, model-written wrong versions, one shortcut attempt
> - Funnel report: candidates proposed, rejected (with reason), accepted, and cost per accepted task

### Slide 5: Process flow

A left-to-right diagram, drawn from the pipeline in the [README](../README.md):

```
repository ─► analyse ─► propose feature ─► write requirements ─► implement reference
                                                   │                      │
                                                   ▼                      │ (hidden from test writer)
                                             write tests ◄────────────────┘
                                                   │
                                                   ▼
           validate: 3 states · reruns · stub · mutants · wrong versions
                          │                               │
                       accept                          reject ─► logged with reason
                          │
                          ▼
              package + evidence card ─► specialist review ─► author review
```

### Slide 6: Wireframes

Two screenshots, no mock-ups: the terminal running one generate-and-validate command, and the task gallery
page on GitHub with one evidence card open.

### Slide 7: Architecture

Boxes and arrows for the components in [ARCHITECTURE.md](ARCHITECTURE.md): repository loader and analyser;
model roles (proposer, implementer, test writer, wrong-version writer) each in a container; validation
runner; packager; cost and time ledger; reviewer panel on a different model family. Draw it once the
foundation code exists so it shows what was built.

### Slide 8: Technologies

> Python 3.11 · Git · Docker containers per repository · the repository's own test runner with per-test
> results · model APIs chosen per role: [models, after the first trial] · small adapted parts from
> Repo2RLEnv (Apache-2.0), credited in the README

List only what the final code uses.

### Slide 9: Estimated cost

> [N] accepted tasks from [M] candidates. Total model spend [₹/$ X]; cost per accepted task [₹/$ Y];
> median time per task [Z] minutes. Figures are taken from the pipeline's own logs.

### Slide 10: As per the hackathon requirements

> - Public repository: [link] · Demo video: [link]
> - Sample packages: [N] on the supplied repository, [K] on a second repository with unchanged prompts
> - Validation evidence: one record per task, re-runnable without an API key
> - Manual edits: [count], each logged · Reused components: listed in the README
> - Limitations: [three honest lines, from ARCHITECTURE.md]

## 4. When to fill it in

Slides 1–3 can be written now. Slides 4–10 depend on screenshots and numbers from the working pipeline, so
they belong to 4–5 Dec in the schedule ([research/IDEAS.md §4](research/IDEAS.md)). Before sending: delete
the two template hint lines on slides 4 and 5, and check the fonts render.
