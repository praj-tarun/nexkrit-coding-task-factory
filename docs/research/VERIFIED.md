# Verification of the facts in SOTA.md §9

Checked on **2026-11-19** against the original sources. Papers were read in full from the arXiv HTML
(downloaded and text-searched, not through a page reader). Repositories were cloned and their files read.
The two OpenAI posts and the two Vals pages were fetched directly. One source (tbench.ai) could only be
read through a page reader; it is marked where used.

Verdicts: CONFIRMED / CONFIRMED WITH CAVEAT / PARTLY WRONG / WRONG / COULD NOT VERIFY.

## Summary

| Fact | Verdict | Corrected statement to use |
|---|---|---|
| **F1** FeatureBench factory is removal-only and cannot invent features | **CONFIRMED WITH CAVEAT** | "The only adapter FeatureBench ships (`featurebench`, Level 1, Python/pytest, CPU-only) creates tasks by deleting existing tested code. The factory itself is adapter-driven and advertises 'any coding task format'; nothing shipped or announced invents features." Do not say "cannot". |
| **F2** TaskPilot is the only automatic forward generator; no code, no yield, no human audit | **PARTLY WRONG** | TaskPilot details hold (generator code not released, no yield, no human audit). But it is **not the only one**: SWE-Future, FeatureLoop, Hugging Face Repo2RLEnv `code_instruct` and TensorBench also forward-generate. Repo2RLEnv is open source and already publishes yield, cost and per-task wrong/alternative probes. The "first open pipeline to publish a funnel…" claim does **not** survive as worded. |
| **F3a** OpenAI Feb 2026: 59.4% of 138, 35.5% narrow, 18.8% wide | **CONFIRMED WITH CAVEAT** | "In an audit of 138 SWE-bench Verified problems that o3 did not consistently solve (27.6% of the set, not a random sample), OpenAI found 59.4% had material test or description flaws." |
| **F3b** OpenAI Jul 2026: ~30% of SWE-bench Pro broken; four classes; recommendation retracted | **CONFIRMED** | "~30%" is OpenAI's own estimate for the 731-task public split: 27.4% (agent review) to 34.1% (human review). |
| **F4** TestPrism 59.67% → 28.00% | **CONFIRMED** | Same agent (Claude Fable 5.1 in Claude Code), same 300 tasks: Reference Acceptance Rate 59.67%, Joint Success Function 28.00%. Tasks are not all repository tasks. |
| **F5** STING 380 vs 50 of 500 | **CONFIRMED WITH CAVEAT** | Numbers exact. The tool is now called **PROBE** (renamed in v2, ASE 2026). "Exposed" means at least one variant passed all existing tests; some survivors may be equivalent programs. |
| **F6** Interface effect 25.9→8.4, 10.0→3.3, +12–19 points | **CONFIRMED WITH CAVEAT** | All three numbers are in the papers. The SWE-bench Pro ablation removes requirements **and** interface together; the FeatureBench one is 3 vs 1 of 30 tasks; the +12–19 is on 68 tasks, one run each. |
| **F7** mini-SWE-agent ties or beats vendor harnesses | **CONFIRMED WITH CAVEAT** | Verified numbers exact (Vals, archived 2026-09-01). mini-SWE-agent cost about 2–3x more per task and ran about 4x longer. The Terminal-Bench pair compares two different sites and versions (4.0 vs 4.1) and is not a controlled comparison. |
| **F8** Change2Task and SWE-gen details | **CONFIRMED** | 79.6% is of 1,130 *construction-eligible* changes, not of mined PRs. Change2Task's "Feature Addition" is reconstruction of a merged PR, not invention. |

Three findings outside the list matter as much as the list itself:

1. **Hugging Face Repo2RLEnv is missing from all five reports.** It is open (Apache-2.0), outputs Harbor
   tasks, has 24 generators, and already does several things SOTA.md lists as open. See F2.
2. **Automatic interface sections already exist** (IBM `swe-hints`, the code behind arXiv 2610.22760).
   Opening O3 is not open as described.
3. **STING is now PROBE.** Cite it by the new name.

---

## F1. FeatureBench "Universal Coding Data Factory"

**Verdict: CONFIRMED WITH CAVEAT.**

Source: repository `https://github.com/LiberCoders/FeatureBench`, cloned at commit `08b25d9`
(2026-10-30). Files read: `README.md`, `docs/generate.md`, `docs/build.md`, `docs/discover.md`,
`docs/reference/data-organization.md`, `configs/default/adapters/featurebench.yaml`, and the factory
source under `codeworld/` (about 34,000 lines of Python).

**Release date and licence.** Commit `3113dde` "feat: add a universal coding data factory", 2026-10-30
20:00 +0800, followed by "bump version to 0.3.0". PyPI `featurebench` 0.3.0 uploaded 2026-10-30. `LICENSE`
is MIT. (Oddity: the copyright line is SWE-bench's, "Copyright (c) 2023 Carlos E Jimenez, John Yang…".)

**CLI.** Confirmed: `fb discover`, `fb build`, `fb generate … --adapter featurebench`, plus `fb configure`
and `fb --resume`.

**Generation strategies.** One. The only adapter package is `codeworld/adapters/featurebench/`, described
in its own docstring as "Built-in FeatureBench Level 1 adapter". It is masking-based:

- `masking.py`: "FeatureBench Top/Specific/P2P planning and full-object structural deletion."
- `docs/reference/data-organization.md`: `gold_patch` = "Patch that restores the masked production code."
- The gold patch is literally the reverse diff of the deletion (`session.git_diff("-R", "--binary")`).
- The problem statement is written by an "Issue Author" agent from the original code, and its prompt says
  "do not invent requirements".
- Python only: `_ensure_supported_environment` raises "FeatureBench adapter requires a Python environment".
  Tests are `pytest`. GPU-requiring repos are rejected. (`fb discover` and `fb build` do cover other
  languages; the README's "language-agnostic" refers to those stages.)
- The paper's Level 2 (build from scratch) is not in the released adapter.

**Is there an adapter interface?** Yes, and it is generic. `codeworld/adapters/base.py` defines:

```python
class AdapterGenerator(Protocol):
    def generate(self, environment: EnvironmentRecord, context: GeneratorContext
    ) -> AsyncGenerator[TaskRecord, None]: ...
class TaskQualityGate(Protocol):
    async def check(self, task, payload, context) -> QualityGateResult: ...
```

`TaskQualityGate`'s docstring: "Apply Adapter-owned quality semantics without prescribing a Gold
representation." `codeworld/adapters/__init__.py` calls the package "Adapter SDK and built-in adapters".
An adapter that invents features would fit this interface. Two practical limits: adapters are discovered
only as sub-packages of `codeworld.adapters` (no plugin entry point, so a third party must fork or vendor),
and there is no guide to writing one.

**Roadmap on synthetic or new features.** None found in the README, docs, configs or source (searched for
roadmap, synthetic, invent, planned, new feature). But the README does say: "to continuously turn GitHub
repositories into validated training data for any coding task format", and reports "internal mixed-task RL
experiments using data from our Universal Coding Data Factory". More adapters may exist privately. This is
an inference, not a statement in the repo.

**Validation it runs** (from `generator.py`, `quality.py`, `quality_gate.py`):

1. Build stage keeps only environments that "collect and pass enough real tests".
2. Clean baseline run of the selected tests before any masking.
3. After masking, in a fresh container, each test is classified at pytest node-ID level: "A
   baseline-passing point that now fails, skips, errors, or disappears is F2P"; still-passing selected
   tests are P2P.
4. Threshold gates: gold patch 200–1000 added lines (600+ preferred), F2P ≥ 1, P2P ≥ 10, F2P ratio ≤ 0.7,
   seed-file pass rate ≤ 0.9, test collection must not break, F2P tests must be hideable.
5. Final "Gold-closure" gate: the gold patch applies to the masked workspace, touches no test files, and
   all required F2P + P2P tests pass.

Not present: any solver run (class docstring: "never prepare a solution rollout"), mutation or
wrong-solution checks, alternative-solution checks, flakiness reruns.

**Evidence per task.** `tasks.jsonl` holds prompt, gold patch, hidden-tests patch, F2P list, P2P list,
timeout, and three metrics (gold patch lines/files, F2P/P2P counts, top-object count and coverage). Per run:
`failures.jsonl`, events and diagnostics under `.featurebench/`, agent cost metrics, and agent trajectories
(kept for failures by default). No yield or cost figures are published in the README or docs.

**How an inventing-and-certifying project would differ.**

| | FeatureBench factory (as shipped) | A project that invents features and certifies tests |
|---|---|---|
| Source of the feature | Existing code, deleted | New behaviour the repo never had |
| Reference solution | The deleted code (human-written, public upstream) | Agent-written |
| Tests | The repo's own tests (human-written) | Agent-written, so they need proof |
| Instruction | LLM-written from the original code | Written before or alongside the solution |
| Evidence | 3-state result + size metrics | Plus wrong-solution, alternative-solution and solver evidence |
| Task size | 200–1000 line patches | Any |
| Languages (generate) | Python | Any the team supports |

**Overlap.** Repo discovery, environment building, hidden tests, fail-before/pass-after validation with a
regression set, an interface description in the prompt, per-run failure records and cost metrics, the
"factory" name and pitch. FeatureBench's tests and reference are human-written, which is a strength the
team should acknowledge, not only a limit.

**Corrected statement.** "FeatureBench's factory ships one adapter, which creates tasks by removing
existing tested Python code. Its architecture allows other adapters, and none that invents features has
been released or announced."

---

## F2. TaskPilot, and other systems that forward-generate feature tasks

**Verdict: PARTLY WRONG.** The TaskPilot details mostly hold. The claim that it is the only such system
does not.

### TaskPilot

Source: `https://arxiv.org/html/2609.07925` (v5, 5 Oct 2026; v1 7 Sep 2026), "FrogNano: Training a 4B
Coding Agent via Online Task Synthesis", Microsoft Research Montréal. Also `https://github.com/microsoft/FrogNano`
(cloned) and `https://microsoft.github.io/debug-gym/`.

| Part of the claim | Finding | Quote |
|---|---|---|
| Jointly generates issue + gold patch + hidden tests | Confirmed | "a task-generation model produces a problem statement, gold patch, and hidden fail-to-pass (F2P) tests" |
| Forward, not by removal | Confirmed | "A candidate is executable if its F2P tests fail on the original snapshot and pass after applying the gold patch, while the existing pass-to-pass (P2P) suite remains stable." |
| Includes feature requests | Confirmed | "Across iterations 2–4, feature requests account for 16.7%–19.7%… In iteration 5… feature requests rise to 24.0%" |
| For RL training | Confirmed | "post-trained exclusively via RL on around 1,500 SWE environments with synthetic tasks" |
| No released code | Confirmed with caveat | The released repo says: "This repository provides the Leaf harness and evaluation tooling". No TaskPilot code is in it. Model weights are released. The paper states no release plan for TaskPilot. Hugging Face could not be searched from this machine. |
| No yield figures | Confirmed | Only "approximately 300 synthetic tasks" per iteration. No count of candidates generated, refined or discarded. |
| No human validity audit | Confirmed | None described. |
| "No validity numbers" (SOTA.md wording) | Overstated | It reports an automatic statistic: "problem-statement/test coverage rises from 28.1% to 34.3%", then 37.6%. That is the share of stated requirements matched to at least one grading test, and it is low. |

The paper does not say how features are chosen or which model generates the tasks.

### Other systems

| System | Forward-invents on a real repo? | Automatic? | Yield | Cost | Validity evidence | Agent solve rates | Code |
|---|---|---|---|---|---|---|---|
| **Repo2RLEnv `code_instruct`** (Hugging Face; on PyPI since May 2026) | Yes, but as a **new standalone module** that uses the repo's API ("don't modify existing files") | Yes | **136 seeds → 100 tasks, 73.5%**, with per-repo table and rejection reasons | **$3.78 per 100 tasks, about $0.04 each** | Test fails without / passes with solution; test-strength gate; separate quality loop (below) | 5-task sample only | **Open, Apache-2.0** |
| **SWE-Future** (Baidu, arXiv 2606.18733, Jun 2026) | Yes. "The 200 released tasks do not have target PRs"; 60 are feature tasks | Described as a "multi-agent workflow"; no human review is described | A "Forecast-to-task selection funnel" for forecasts (80 repos → 260 families → 151 validated). **No task-level yield**: failing rows are "revised or replaced" | None | F2P gate, selected P2P, leakage review. Authors: tests "may be less precise than tests written by long-term maintainers" | None | No link in paper |
| **FeatureLoop** (Tencent, arXiv 2610.35488, Oct 2026) | Yes, grounded in public issues; targets already implemented upstream are removed | Agents author; **humans decide** ("final accept, revise, or discard decision") | **123 executable candidates → 61 accepted** | Solver token costs only | Separate test and reference authors; "contract-valid alternatives" and "targeted faulty variants" on **selected** candidates | 12 models, best 72.1% | No link in paper |
| **TensorBench** (arXiv 2606.05570, Jun 2026; abstract only) | Apparently: "199 feature-addition and refactoring tasks" on one repo. A search summary says 194 were LLM-written; that detail is second-hand | Apparently | Not stated in abstract | Not stated | Graded by existing tests plus tests the *solving agent* adds. No reference solution | 22.1%–64.8% | Not checked |
| **BugPilot FeatAdd** (arXiv 2510.19898) | Agent invents a feature, but the kept task is the **bug** it caused | Yes | Not stated | Not stated | Existing tests fail | Yes, as bug tasks | No repo link in paper |
| **SWE-Playground** (arXiv 2512.12216) | No. "synthetically generates projects and tasks from scratch" | Yes | Not stated | Not stated | Tests as reward | Training gains only | Not re-checked |
| **CooperBench** (arXiv 2601.13295) | New features, **hand-written**: "Eight co-authors… created new features, unit tests, and ground-truth code"; tests written "without the help of coding assistants" | No | n/a | n/a | Human | Yes | Not re-checked |
| **Scale-SWE** (arXiv 2602.09892) | No. Mined from 6M pull requests; agents write tests | Yes | From PR counts only | Not stated | "94 instances were valid" of 100 audited | Yes | Not re-checked |

**Repo2RLEnv's quality loop** matters separately. From `docs/concepts/quality.mdx` in
`https://github.com/huggingface/repo2rlenv` (cloned; v0.9.0 released 2026-09-15, v0.9.6 on 2026-11-10):

> "Verified | `repo2rlenv quality run`, recorded as an evaluation label | Instruction, verifier and leakage
> were reviewed. The verifier rejects a wrong solution and accepts a valid alternative, and a blind solver's
> attempt was reviewed as legitimate. All of this is bound to the current bundle hash"

> "The reviewer writes two probes: a plausibly wrong solution and a valid alternative… The wrong solution
> must fail and the alternative must pass."

It also keeps per-stage cost ledgers (`docs/data/experiment-economics.json`), and its CodeMidas recipe
(removal-based, after arXiv 2609.22068) records an "assertion-to-requirement map" and runs an adversarial
attempt plus four solver attempts per task. Neither Repo2RLEnv nor CodeMidas appears anywhere in the five
reports.

### Does "first open pipeline to publish a funnel … for forward-invented feature tasks with per-task test-quality evidence" survive?

**No, not as worded.** Each half has a prior example:

- Open pipeline + forward-invented tasks + published yield and cost: Repo2RLEnv `code_instruct`
  (source: `docs/pipelines/code_instruct.md`, section "Yield and cost").
- Per-task wrong-solution and valid-alternative evidence, open: Repo2RLEnv `quality run`.
- Candidate → accepted funnel for forward-authored feature tasks with both probes: FeatureLoop (123 → 61).
- A funnel figure for forward-synthesised tasks: SWE-Future.

**What I did not find** (a search result, not proof of absence): one open pipeline that does all of these
together: (a) invents a feature that **changes existing code** in a real repository and keeps a regression
set, (b) produces reference and hidden tests with no human review, (c) attaches a per-task evidence bundle
with *several* wrong solutions and *several* valid alternatives, and (d) publishes a funnel with cost per
accepted task.

**Safe wording.** Drop "first". Say: "Existing open tools either invent stand-alone exercises (Repo2RLEnv
`code_instruct`), rebuild removed code (FeatureBench, CodeMidas), or depend on human review (FeatureLoop).
We invent features that change existing code, and ship each task with a pool-based test-quality record and
a cost-per-accepted-task funnel." Name the neighbours on the slide. If a "to our knowledge" claim is wanted,
limit it to the four-part combination above and date it.

---

## F3. OpenAI audits

### (a) February 2026: SWE-bench Verified

**Verdict: CONFIRMED WITH CAVEAT.** Source:
`https://openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/`, dated February 23, 2026.

- Sample: "We conducted an audit of 138 SWE-bench Verified problems that OpenAI o3 did not consistently
  solve over 64 independent runs. Each case was independently reviewed by at least six experienced software
  engineers. If an expert flagged an issue, it was re-verified by an additional team."
- Elsewhere: "We audited a 27.6% subset of the dataset that models often failed to solve and found that at
  least 59.4% of the audited problems have flawed test cases that reject functionally correct submissions".
- "We found that 59.4% of the 138 problems contained material issues in test design and/or problem
  description".
- "35.5% of the audited tasks have strict test cases that enforce specific implementation details,
  invalidating many functionally correct submissions, which we call narrow test cases."
- "18.8% of the audited tasks have tests that check for additional functionality that wasn't specified in
  the problem description, which we call wide test cases."
- "The remaining 5.1% of tasks had miscellaneous issues".
- "This is why we have stopped reporting SWE-bench Verified scores".

Caveat: the 138 were chosen because a strong model failed them. 59.4% is the flaw rate among hard problems,
not across the benchmark. Across all 500 it implies at least 82 flawed tasks (about 16%), and the post makes
no claim about the other 362.

### (b) July 2026: SWE-bench Pro

**Verdict: CONFIRMED.** Source:
`https://openai.com/index/separating-signal-from-noise-coding-evaluations/`, dated July 8, 2026.

- Subtitle: "we find widespread task issues in SWE-Bench Pro and estimate that ~30% of the tasks are broken."
- Scope: the "731-task public split".
- Method: "This filter flagged 286 potentially broken tasks." Then two reviews of that subset: "Our datapoint
  analysis pipeline flagged 200 (27.4%) broken tasks, while the human annotation campaign identified 249
  (34.1%)." "Each task was reviewed by five engineers."
- Four categories, exact wording: "**Overly strict tests** enforce specific implementation details not
  specified in the prompt…", "**Underspecified prompts** omit requirements that hidden tests enforce and that
  are not reasonably inferable.", "**Low-coverage tests** under check the requested feature, so incomplete
  fixes can pass.", "A **misleading prompt** points models toward the wrong behavior or contradicts what
  tests require."
- Retraction: "Given the issues uncovered in this analysis, we retract our earlier recommendation to adopt
  SWE-Bench Pro."

Notes: only the 286 flagged tasks were reviewed in depth, so both percentages are lower bounds for the
public split. The private and commercial splits were not audited. Footnotes say "overly strict" was
previously called "narrow" and "underspecified prompts" previously "wide".

---

## F4. TestPrism

**Verdict: CONFIRMED.** Source: `https://arxiv.org/html/2610.12289` (v2, 8 Nov 2026), "TestPrism:
Rethinking Test Evaluation Beyond a Single Reference".

- Abstract: "Across fourteen baseline coding agent configurations, Joint Success Function reaches only
  28.00%, whereas single reference success reaches 59.67%."
- Table 2 row: Claude Fable 5.1 | RAR 59.67% | VAR 72.67% | IRR 79.33% | … | JSF 28.00%.
- **Reference Acceptance Rate (RAR)**: "measures single reference fail to pass success over the fixed N=300
  tasks" (tests fail on the initial state and pass on the reference).
- **Joint Success Function (JSF)**: "requires the generated tests to fail on the initial program state,
  accept every valid candidate, and reject every invalid candidate." Per task: the reference plus "four
  valid alternatives and five invalid implementations".
- Agent: "Claude, Kimi, and Qwen models use Claude Code, Kimi Code, and Qwen Code" (native harnesses).
- Dataset: "300 test tasks from 17 sources across six programming languages, covering repository
  maintenance, algorithmic programming, and performance optimization".

Caveats: both numbers are for the best of 14 configurations. The task set mixes repository tasks with
algorithmic and optimisation problems, so it is not a pure repository-level result. "Roughly halves" is fair.

---

## F5. STING (now PROBE)

**Verdict: CONFIRMED WITH CAVEAT.** Source: `https://arxiv.org/html/2604.01518` (v2, 6 Aug 2026).

- **Name change.** v1 (2 Apr 2026) is "Are Benchmark Tests Strong Enough? Mutation-Guided Diagnosis and
  Augmentation of Regression Suites" and calls the tool STING. v2 is "Probe to Generate: Program
  Variant-Guided Test Augmentation for Repository-Level Repair Benchmarks", calls it **PROBE**, and is
  accepted at ASE 2026. The numbers are identical in both versions.
- Table 3, "Affected SWE-bench instances": Operator-based "50 / 500 (10.0%)", LLM-based "380 / 500 (76.0%)",
  combined "385 / 500 (77.0%)".
- Text: "LLM-based mutation accounts for the majority, affecting 380 instances with 1,915 variants.
  Meanwhile, operator-based mutation affects 50 instances with 209 variants, of which 5 are not covered by
  LLM-based variants."
- "Exposed" means: at least one generated variant of the reference patch "passes all existing regression
  tests". Setup: SWE-bench Verified, 10 LLM variants per instance from GPT-5-mini, 32 operators applied
  inside the patch region.

Caveat, from the paper's threats section: "Some surviving variants may be semantically equivalent to the
oracle patch, which would overstate the prevalence of test gaps." Survivors were filtered automatically,
not all checked by hand. So "380 instances have weak tests" is an upper-leaning estimate.

---

## F6. Effect of the interface section

**Verdict: CONFIRMED WITH CAVEAT** (all three numbers exact; each needs its condition stated).

**SWE-bench Pro.** Source: `https://arxiv.org/html/2509.16941v2` (14 Nov 2025), Table 3, "Comparison of
model performance with and without human augmentations":

| Model | Problem Statement, Requirements, Interface | Problem Statement Only |
|---|---|---|
| OpenAI GPT-5 (high) | 25.9% | 8.40% |
| Claude Opus 4.1 | 22.7% | 8.20% |

Caveats: the ablation removes the requirements list **and** the interface together, so it does not isolate
the interface. It ran under tighter limits ("max turn limit of 50 and max cost of $2"), which is why GPT-5
(high) shows 25.9% here and 41.8% in the main table. The authors' explanation: "Since unit tests expect a
narrow set of solutions, verifiers are prone to false negatives".

**FeatureBench.** Source: `https://arxiv.org/html/2602.10975v1`, Table 7, "Without Interface":
Gemini-3-Pro-Preview "3.3 (-6.7)" % resolved; GPT-5.1-Codex "16.7 (-3.3)". Caveat: "we randomly selected 30
instances from the full set to create a streamlined lite set". So 10.0% → 3.3% is **3 tasks → 1 task**, and
20.0% → 16.7% is 6 → 5. Too small to quote as a percentage without the count.

**arXiv 2610.22760.** Source: `https://arxiv.org/html/2610.22760v1` (16 Oct 2026), "Between Spoilers and
Guesswork" (IBM, RPI): "On SWE-bench Pro, Declaration increases resolve rates over the empty baseline from
10.3% to 29.4% for DeepSeek, from 2.9% to 14.7% for MiniMax, and from 55.9% to 73.5% for GPT 5.6 Luna."
That is +19.1, +11.8 and +17.6 points. "Declaration" gives each identifier's name, kind, file, new-file
status and signature. Caveats: a 68-instance subset (only tasks whose tests reference a new identifier),
and the authors warn of "the single trajectory per instance and the limited sizes of some evaluation
subsets".

**Related correction.** The same paper generates these hints automatically from the gold patch and test
patch, and the code is public: "The source code of our hint generation pipeline and the resulting hints are
available open-source: https://github.com/IBM/swe-hints/" (repository confirmed to exist). SOTA.md opening
O3 says automatic interface sections are "Done by hand elsewhere". That is wrong.

---

## F7. mini-SWE-agent against vendor harnesses

**Verdict: CONFIRMED WITH CAVEAT.**

**SWE-bench Verified.** Source: `https://www.vals.ai/benchmarks/swebench`, read 2026-11-19. Page header:
"Archived Benchmark… Updated 9/1/2026".

| Model | Harness | Score | Std. error | Cost / test | Duration / test |
|---|---|---|---|---|---|
| Claude Opus 4.8 | Mini-SWE-agent | 88.60% | 1.42 | $1.92 | 9m27s |
| Claude Opus 4.8 | Claude Code | 85.80% | 1.56 | $0.67 | 2m15s |
| GPT 5.5 | Mini-SWE-agent | 82.60% | 1.70 | $1.36 | 7m06s |
| GPT 5.5 | Codex | 76.40% | 1.90 | $0.65 | 108.54s |
| GPT 5.5 | Factory | 76.20% | 1.91 | $1.13 | 6m50s |

(Standard errors are from the page's embedded data, not the visible table.)

Caveats:
- These are the only two same-model pairs on the page.
- The Opus gap (2.8 points) is about 1.3 combined standard errors, so "ties" is the accurate word. The
  GPT 5.5 gap (6.2 points) is about 2.4. (My calculation, treating runs as independent.)
- mini-SWE-agent cost about **2–3x more per task** and took about **4x longer** than the vendor tool. A
  simple loop is defensible on accuracy, not on cost.
- Vals archived the benchmark as saturated, and OpenAI considers it contaminated (F3a).
- "~100 lines" is the project's README claim, "Just some 100 lines of python for the agent class". The
  current `agents/default.py` is roughly 190 lines, and the package around it is larger.

**Terminal-Bench.** Two different sources:
- `https://www.vals.ai/benchmarks/terminal-bench-4`, read 2026-11-19, "Updated 11/18/2026": Claude Fable 5.2
  and Claude Opus 5.5, both Mini-SWE-agent, both **65.15%**. This is Terminal-Bench **4.0**, 66 tasks,
  "avg@3", $12–15 per task.
- `https://www.tbench.ai/leaderboard/terminal-bench/4.0`, read 2026-11-19 **through a page reader only** (the
  site is blocked on this machine): the heading is Terminal-Bench **4.1**; "Opus 5.5(max) | Claude Code |
  65.8% ± 3.1%" and "Fable 5.2(max) | Claude Code | 65.8% ± 2.8%".

Caveats: different benchmark versions (4.0 vs 4.1), different operators and infrastructure, different
effort settings. The two figures sit well inside each other's error bars, but this is not a same-conditions
comparison. Terminal-Bench 4 is also not repository work: its tasks span science, ML, hardware, operations
and media.

**Corrected statement.** "On Vals' SWE-bench Verified runs, the same model scored as well or better in
mini-SWE-agent as in its vendor's own tool (two pairs), at 2–3x the cost per task. There is no controlled
comparison on feature tasks."

---

## F8. Change2Task and SWE-gen

**Verdict: CONFIRMED.**

**Change2Task.** Sources: `https://arxiv.org/html/2607.28591` (v3, 16 Nov 2026) and branch `change2task` of
`https://github.com/microsoft/RepoLaunch` (cloned; last commit 2026-10-09 "Promote Change2Task to standalone
release").

- Three-state validation: "On healthy modern base H, target and regression checks pass. On task state C,
  target checks expose the specified task condition while regression checks continue to pass. After applying
  G, both check sets pass on restored state H′… Repeated runs reject unstable cases." The README draws the
  same Healthy / Challenge / Restored diagram.
- Feature-addition family: "Five task families: Bug Fix, Feature Addition, Test Generation, API Migration,
  and Security Repair." Paper: "a missing capability for Feature Addition".
- Yield, Table 5: Overall 1,130 eligible, 900 final, **79.6%**. Feature: 122 eligible, 100 final, 82.0%.
- Licence: `LICENSE` is MIT. README: "Change2Task-authored code and metadata are released under the MIT
  License. Third-party task material retains its benchmark and upstream repository terms".

Caveats: 79.6% is of "construction-eligible source changes", which already have PR evidence, executable
checks and a healthy base. A second cohort in the appendix shows the full funnel: "500 tasks from 16,601
discovered PR candidates: 2,736 meet static eligibility… 760 are attempted, and 703 pass". And its "Feature
Addition" rebuilds a missing capability from a **merged historical PR** on a modern base. It is backward
reconstruction, not invention. 74 of the 100 feature tasks needed the agent route (L3).

**SWE-gen.** Source: `https://github.com/abundant-ai/SWE-gen` (cloned; last commit 2026-07-13).

- Licence: `LICENSE` is Apache 2.0; `pyproject.toml` has `license = {text = "Apache-2.0"}`.
- README: "Convert merged GitHub PRs into Harbor tasks automatically." "Each task reverses a merged PR to
  recreate the buggy state, verifies tests fail on baseline, and pass after applying the fix."
- "`swegen validate` — Validate existing task (NOP + Oracle)". Pipeline step 5: "Run NOP (reward=0) and
  Oracle (reward=1) agents".
- `swegen analyze` labels trials GOOD_SUCCESS / BAD_SUCCESS / GOOD_FAILURE / BAD_FAILURE / HARNESS_ERROR.

Caveats for borrowing: it needs Claude Code plus `ANTHROPIC_API_KEY`, `OPENAI_API_KEY` and `GITHUB_TOKEN`;
by default it requires a linked issue and 3–10 changed source files; the README frames it around "real bug
fixes"; no commits since July 2026. Whether either tool runs on the team's machine was not tested.

---

## Other things found while checking

- **Network.** This machine sits behind a filtering proxy. `huggingface.co`, `tbench.ai` and raw `.py`
  downloads from `raw.githubusercontent.com` were blocked; `git clone` from GitHub, arXiv, openai.com,
  vals.ai and PyPI worked. Hands-on trials that pull Hugging Face datasets may fail from here.
- **BenchEvolver** (cited in SOTA.md §2 for "97.7% vs 79.3%"): its abstract says it works on LiveCodeBench
  and SciCode, which are stand-alone coding problems. The ordering result may not carry over to repository
  tasks. Abstract only; the two numbers were not checked.
- **Not checked:** Hugging Face for released TaskPilot, FeatureLoop or SWE-Future data; code release for
  TensorBench, CooperBench, SWE-Playground and Scale-SWE; whether SWE-gen or Change2Task run locally.

---

> **Addendum, 2026-11-19.** A deeper read of Repo2RLEnv is in [sota/6-repo2rlenv.md](sota/6-repo2rlenv.md).
> It found a closer neighbour than `code_instruct`: the `extend` family of `trajectory_to_env` (added
> 2026-11-11) builds feature-request tasks that change an existing project, with a regression set, interface
> notes and an operator-mutant kill-rate gate. Its features come from recorded agent sessions, so the gap
> described below (invention that changes existing code) still stands, but it is narrower than this file says.

## Consequences for the team's direction

### Safe to say

- OpenAI stopped reporting SWE-bench Verified and retracted its SWE-bench Pro recommendation, with the
  exact figures and the sampling caveat (F3).
- A fail-before/pass-after check is not enough: the best agent's tests drop from 59.67% to 28.00% when they
  must also accept valid alternatives and reject invalid ones (F4).
- LLM-written variants reveal far more weak tests than operator mutants: 380 vs 50 of 500 (F5), citing PROBE.
- Tasks need a stated interface. Quote the SWE-bench Pro table as "requirements and interface removed" and
  the +12–19 points as "on 68 tasks" (F6).
- The FeatureBench adapter that ships only masks existing Python code (F1).
- A bash-only loop matches vendor tools on accuracy for bug-fix tasks (F7).
- Change2Task (MIT) and SWE-gen (Apache-2.0) are licensed for borrowing (F8).

### Must be reworded

- "FeatureBench **cannot** invent a feature" → "FeatureBench's shipped adapter does not; its factory accepts
  other adapters."
- "59.4% of Verified is flawed" → "59.4% of 138 hard problems that o3 failed".
- "STING" → "PROBE (formerly STING)".
- "Removing the interface section drops…" → "removing requirements and interface drops…". Give FeatureBench
  Lite as "3 of 30 → 1 of 30", or leave it out.
- "A simple loop is enough" → add "at 2–3x the token cost on Vals' runs". Drop the Terminal-Bench pair or
  label it as two different leaderboards.
- "79.6% yield" for Change2Task → "of eligible changes".
- "TaskPilot has no validity numbers" → "no human audit and no yield; it reports 28–38% requirement-to-test
  coverage".

### Must be dropped

- **"First open pipeline to publish a funnel for forward-invented feature tasks with per-task test-quality
  evidence."** Repo2RLEnv, FeatureLoop and SWE-Future each already cover part of it (F2).
- **SOTA.md §1 point 4, "Only TaskPilot does it automatically."** At least four other systems do.
- **SOTA.md §1 point 5, "Nobody ships per-task proof of test quality."** Repo2RLEnv's `quality run` ships a
  wrong-solution probe, a valid-alternative probe and a reviewed blind rollout per task, bound to a content
  hash. FeatureLoop runs both probe types on selected tasks.
- **Opening O3 as "done by hand elsewhere."** IBM's `swe-hints` generates interface hints automatically,
  and is open.
- **Opening O6 as unoccupied.** Repo2RLEnv publishes per-stage cost ledgers and yield tables.

### What this does to the direction

1. **Read Repo2RLEnv before deciding anything.** It is the closest open competitor, closer than FeatureBench,
   and the reports missed it. It is Apache-2.0 and emits Harbor tasks, so it may also be the best thing to
   borrow from (quality loop, evaluation labels, cost ledger).
2. **The remaining gap is narrower but real.** I found no open pipeline that invents a feature which
   *changes existing code* in an application repo, keeps a regression set, needs no human review, and
   certifies the tests with *pools* of wrong and alternative solutions. `code_instruct` writes a stand-alone
   file and uses one probe of each kind. This is a search result, not proof.
3. **Pitch the combination, not a "first".** Name Repo2RLEnv, FeatureBench, FeatureLoop and TaskPilot on the
   slide and state the difference from each in one line. A judge who finds Repo2RLEnv after hearing "nobody
   does this" will discount everything else.
4. **Originality now rests more on O4 and O5** (behaviour-based variation, feature-modification tasks with an
   "expected to change" test class). Neither was contradicted by anything I read, but neither was on the
   verification list, so they have not been checked against Repo2RLEnv's 24 generators either.
5. **The organisers' brief still fits.** A discount-code feature on a shopping cart changes existing code,
   which is exactly what `code_instruct` and the removal-based tools do not produce.
