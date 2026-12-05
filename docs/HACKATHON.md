# Innodata AI Hackathon: Track 1, Coding Task Factory

> Sources:
> - Official event page, saved 2026-11-19: [raw/hackathon-page.txt](raw/hackathon-page.txt) (text extracted from
>   [raw/Innodata AI Hackathon.html](raw/Innodata%20AI%20Hackathon.html))
> - Explainer session notes (19 Nov): [raw/hackathon-info.txt](raw/hackathon-info.txt)
> - Live page: https://hack2skill.com/event/innodata/
>
> Quotes come word for word from the event page. Lines marked *(explainer)* come from the session notes.

> **The organisers' participant guide arrived on 5 Dec** ([raw/participant-guide.txt](raw/participant-guide.txt)).
> Where it differs from the sections below, the guide wins:
> - **Repository:** exactly one of `pallets/click`, `colinhacks/zod` or `open-source-parsers/jsoncpp`. Django,
>   Flask, FastAPI, React, Java and Kotlin projects are not permitted. We use click (decision 23).
> - **Base commit:** a real, recent, stable commit (a release tag is ideal) where the suite passes. Record the
>   40-character hash in `task.toml` as `base_commit`. Generated features must not exist upstream.
> - **Tasks:** five substantively different tasks from the one repository. They must be new features or changes
>   to existing behaviour, never bug fixes.
> - **Interface:** Harbor 0.25 (`pip install "harbor==0.25.*"`), decision 24. A package holds:
>   - `instruction.md`
>   - `solution/` (a patch)
>   - `tests/`, with `fail_to_pass.json` and `pass_to_pass.json`
>   - `environment/Dockerfile`
>   - `task.toml`
> - **Validation:** `harbor run -p <task> -a nop -k 1 -o <out> --no-delete -y` must give 0.0, and the same with
>   `-a oracle` must give 1.0. The reward is 0.0 if any regression test fails; otherwise it is the share of
>   feature tests that pass. A null reward means the environment crashed.
> - **Deliverables:**
>   - runnable source code
>   - sample task packages tagged to their starting commits
>   - validation evidence: logs, metrics, failure cases and manual fixes; mutation testing is "strongly recommended"
>   - a technical explanation: design decisions, assumptions, reused components, model choices and variation strategy
>   - a walkthrough video
> - **Judging:** submissions are run in a standardised Docker environment, and automated reliability counts for
>   more than manual corrections. Every tool and model used must be declared. Finalists present live on 20 Dec.

---

## 1. Key dates & logistics

| Date | Milestone |
|---|---|
| 10 Nov 2026 | Hackathon launch, registrations open |
| 19 Nov 2026 | Problem statement explainer (both tracks) |
| **6 Dec 2026 (Sun)** | **Registration & prototype submissions close** |
| 7 – 14 Dec 2026 | Evaluation: jury review & shortlisting |
| 15 Dec 2026 | Top 10 finalists announced |
| 16 Dec 2026 | Mentor–mentee connect for finalists |
| 20 Dec 2026 (Sun) | Grand Finale / Demo Day: live pitches in New Delhi |

| Item | Detail |
|---|---|
| Format | Hybrid: virtual build phase, then an in-person finale in New Delhi |
| Team size | 1–4 (solo allowed) |
| Eligibility | 18+ (students, developers, AI/ML professionals) |
| Tracks | **One track per team.** We are doing Track 1. |
| Fee | Free |
| Prizes | 🥇 ₹5,00,000 · 🥈 ₹3,00,000 · 🥉 ₹2,00,000 (₹10 Lakh total) + digital certificates |
| Finalist perks | Demo Day pitch, AI credits / model API access, mentor connect, finalist spotlights |
| Contact | support+innodata@hack2skill.com |

## 2. Problem statement (verbatim)

> Using a supplied working software repository and task interface, your team will build one reusable strategy
> for generating realistic feature-development tasks suitable for evaluating AI coding systems.
>
> Each task package should contain clear, achievable requirements, a reference implementation, and tests that
> verify the new feature while protecting existing functionality. Packages must identify their starting
> repository version and follow the supplied task interface.
>
> Reference implementations and tests must work with the repository's language, framework, dependencies, and
> execution environment. Validation evidence should show that implementations satisfy the requirements, feature
> tests detect missing or incorrect behavior, and regression checks protect existing functionality.

**The big question:** *How can we automatically create realistic software-development tasks that are clear,
solvable, and reliably testable?*

**In short:** turn a real codebase into new, testable coding tasks that fairly challenge AI coding systems.

### What you'll build
- Clear, achievable requirements for a new feature
- A reference implementation that runs in the repo's stack
- Feature tests plus regression checks for existing code
- Packages tagged to their starting repo version

### How to stand out
- Prove each implementation meets its requirements
- Show tests catch missing or incorrect behaviour
- Vary behaviour, rules or interactions, not just names
- **Meaningful variation beats a high task count**

### What you'll submit (track-specific)
- A reusable task-generation pipeline
- Sample task packages
- Validation evidence: tests, runs and results
- **A live demo generating and validating a package**

### Example
> A shopping-cart app gets a generated task to add discount codes with eligibility rules and spending
> thresholds, plus tests that prove it works.

## 3. What we are building: a factory, not a single task

- A **reusable, automated pipeline** that takes a repository as input and outputs **multiple distinct** task packages.
- It **must not be hardcoded** to one repo. It has to "generalise beyond one hand-prepared example".
- *(explainer)* Organisers supply 3 target repos and we pick one. The factory should still work on the others.
- Flow: **supplied repo → factory → N task packages → automatic validation (pass/fail evidence) → live demo**.
- A CLI or lightweight app is enough (FAQ). Aim for a focused, reliable prototype, not a production product.

### Task types to generate *(explainer)*
1. **New feature** implementations (the page focuses on "feature-development tasks")
2. **Feature modifications / requirement changes** (e.g. voucher/discount support on an e-commerce site)
3. **Bug fixes**
4. Architectural / performance tasks are welcome too. Custom guardrails count in our favour; security-task rules are TBC.

## 4. Task package anatomy *(explainer; the official interface spec is still to come)*

Modelled on the SWE-bench-style folder layout (`.toml`, Markdown, JSON, `.diff`):

```
<task-id>/
├── task.toml            # metadata: source repo, base commit/version, task type, test commands
├── instruction.md       # clear, unambiguous spec of the feature / change / bug fix
├── solution/
│   └── solution.diff    # reference implementation (original repo → solved state)
├── tests/
│   └── tests.diff       # new/updated tests that verify the feature
└── validation/
    └── evidence.json    # 3-state validation matrix results + logs
```

- The reference solution **may be AI-generated** inside the pipeline, as long as validation proves it works.
- This layout matches the **Harbor** task format, which has a SWE-bench adapter. See
  [RELATED_WORK.md §1](RELATED_WORK.md#1-harbor-task-format-likely-basis-of-the-task-interface).
- ⚠️ The repository, target models, rules, **interface specification and submission formats** "will be shared
  with registered participants" (FAQ). Once they arrive, update `packaging/` to match exactly.

## 5. Mandatory validation matrix (every package) *(explainer)*

| # | State | Tests run | Expected |
|---|---|---|---|
| 1 | **Baseline**: untouched original repo | existing tests | **PASS** |
| 2 | **Reference applied**: solution + new tests | new tests + existing tests | **PASS** |
| 3 | **Feature removed**: new tests, no solution | new tests | **FAIL** |

State 2 also acts as the **regression check**: existing tests must keep passing once the solution is applied.

## 6. Judging criteria (Track 1, verbatim)

| Weight | Criterion | What the jury looks for |
|---|---|---|
| 25% | Working implementation and repeatability | Pipeline runs end to end on the supplied repository and generalises beyond one hand-prepared example. |
| 25% | Validity and validation evidence | Tasks are solvable; reference implementations pass; feature tests detect missing or wrong behaviour; regression checks protect existing functionality. |
| 20% | Meaningful variation | Tasks differ in behaviour, rules or interactions, not just wording or names. |
| 15% | Original approach and engineering judgement | Design choices, sensible scope, responsible use of resources and honest statement of limitations. |
| 15% | Practical impact and communication | Value for evaluating AI coding systems; clarity of the demo. |

*(explainer)* Example of weak variation: changing a banner from "Black Friday Sale" to "Christmas Sale".

## 7. Rules & resources (FAQ)

- **Language/tools:** any suitable language (e.g. Python). Open-source libraries and frameworks are welcome, but
  **list the components we reused** in the technical explanation.
- **AI access:** the page says "Organiser-provided model API access and dedicated AI credits for finalists,
  within the event's usage limits". Every other mention on the page also says "for finalists", and finalists
  are named on 15 Dec, after the submission date. Plan to pay for model usage during the build.
- **Models:** no restriction. *(explainer)* "No restrictions or mandatory tools"; any language, model or API.
- **Shared with registered participants** (not yet in hand): the working repositories, the task interface,
  submission formats, rules and "target models". What "target models" means for Track 1 is not explained.
- **Mentors and expert sessions:** finalists only, from 16 Dec.
- **Deck template:** in hand since 20 Nov; see [DECK.md](DECK.md).
- **Hardware:** no special hardware needed. A standard dev machine is enough.
- **Manual fixes** to generated outputs are allowed, but **record every manual step or correction** in the
  technical explanation.
- **API keys:** the page currently reads *"Yes, include API keys, passwords or login credential's in your
  submission"*. That looks like a typo for "No, don't". ⚠️ **We will NOT commit secrets.** Keys go in `.env`
  (gitignored), and we'll ask support to confirm.

## 8. Submission checklist

From the FAQ ("What do we need to submit?"):
- [ ] **Runnable source code**: clean repository with clear setup and execution instructions
- [ ] **Sample outputs**: generated artifacts and results judges can inspect directly
- [ ] **Validation evidence**: automated tests, benchmarks and evaluation metrics
- [ ] **Technical explanation & demo**: architecture breakdown plus a walkthrough demo

*(explainer)* Also required:
- [ ] Public GitHub repository
- [ ] Demo video link
- [ ] Presentation deck built **strictly on the official template** from the Hack2skill dashboard
      (template: [Innodata _ IDEA SUBMISSION.pptx](Innodata%20_%20IDEA%20SUBMISSION.pptx); slide plan: [DECK.md](DECK.md))

## 9. Reference benchmarks to study *(explainer)*

Full write-up: [SWE_BENCH.md](SWE_BENCH.md) and [RELATED_WORK.md](RELATED_WORK.md).

- **SWE-bench** (Princeton, 2023): 2,000+ real GitHub issues
- **SWE-bench Verified** (with OpenAI): ~500 human-verified, contamination-free tasks
- **LiveCodeBench** (UC Berkeley): 600+ continuously updated problems that resist training-data leakage

## 10. Open questions / waiting on organisers

- [x] Target repositories: per the team owner (2026-11-20), any well-known public GitHub repository may be used. See [STATUS.md](STATUS.md).
- [ ] Interface specification & submission formats: none in hand; we use the layout in §4 until one appears
- [ ] Target models and rules
- [ ] Restrictions on security-related tasks
- [ ] Execution environment expectations (Docker? specific runtime versions?)
- [ ] Confirm the API-key FAQ wording with support
- [ ] Whether any model access or subscription is provided before the finals
- [x] The "idea submission" deck is due on 6 Dec with the rest (owner, 2026-11-20)
