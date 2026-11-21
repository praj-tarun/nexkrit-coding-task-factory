# SOTA survey 5: benchmark-quality science and self-improving / adversarial task generation

> Researched 2026-11-19. Scope: (A) how benchmarks prove their tasks are good, (B) self-improving, adversarial
> and adaptive task generation. Companion to [RELATED_WORK.md](../../RELATED_WORK.md) and
> [PLAN.md](../PLAN.md); it does not repeat what those files already cover (SWE-smith, SWE-rebench v1,
> SWE-Gym, R2E-Gym, LiveCodeBench, Harbor).
>
> Reading rules used here:
> - Every claim has its source URL next to it. Dates are the source's own date.
> - **[unverified]** = I could only see a search snippet or a secondary source, not the original text.
> - **[abstract only]** = I read the arXiv abstract page, not the full paper.
> - "Conflict:" marks numbers that disagree between sources. Both are shown.
> - Pages were read through an automated fetch-and-summarise tool. Long papers were read only up to the
>   first ~100k characters unless noted, so appendix details can be missing.

---

## (a) SOTA in 10 lines

1. **2026 was the year the flagship coding benchmarks were audited and failed.** OpenAI stopped reporting SWE-bench Verified (Feb 2026: 59.4% of 138 audited hard problems had flawed tests or descriptions, plus contamination) and then retracted its SWE-bench Pro recommendation (Jul 2026: ~30% of tasks broken). Epoch AI rates both "Flawed" under a ≥20% scoring-defect threshold.
2. **Validity evidence now means a measured defect rate**, in four classes: overly strict tests, underspecified prompts, low-coverage tests, misleading prompts. An oracle-passes / no-op-fails matrix is the entry ticket, not the proof.
3. **Tests are weak in both directions at once.** SWE-ABS rejected 19.78% of leaderboard patches that pass Verified's tests; METR found maintainers would merge only about half of test-passing PRs; yet 35.5% of OpenAI's audited problems had tests that were too narrow and rejected correct work.
4. **Shortcut auditing became an automated loop in 2026** (BenchJack, hacker-fixer loops, weak-to-strong verifier hardening, about $1.45–$4.42 per task). Naive fixes cut the legitimate pass rate by about 11 points unless every fix is re-validated with a legitimate solver.
5. **Difficulty: the empirical solver pass rate is the only measure people trust.** Human author labels correlate weakly with it (r = 0.436 on Terminal-Bench 2.0), a learned rater gets 68% on three classes, and feature-based IRT predictors reach AUC 0.84 in-benchmark but 0.70 across benchmarks. Real IRT needs responses from about 100+ models.
6. **Solver-in-the-loop calibration is already published.** CalibForge (Aug 2026) keeps tasks with mixed solver outcomes or strong-pass / weak-fail: 19% of its contrastive candidates hit the target on the first probe and 96% eventually. BenchEvolver (May 2026) evolves harder tasks at 97.7% validity. The known trap: selecting for "hard" also selects for "broken".
7. **Self-play (Absolute Zero, Self-play SWE-RL) works only behind validity gates.** Proposers drift to trivial one-line bugs or unsolvable tasks without them. In SSR, adding solver feedback to the proposer's reward gave only a negligible gain over consistency checks alone, and generated natural-language issues collapsed.
8. **Diversity has no standard metric.** Benchmarks report tables (repos, languages, categories, patch size). BenchScope shows designer taxonomies overstate breadth (20 nominal categories behave like ~7; SWE-bench Verified has an effective dimensionality of ~7.9).
9. **Contamination control is layered:** dated tasks, private or held-out splits, never-upstreamed original tasks, sealed environments, and memorisation probes. Synthetic generation removes solution-level leakage but not repository familiarity. Sealing evaluation-time leak channels alone moved one model from 78.8% to 57.3% on SWE-bench Pro.
10. **LLM judges are usable as flaggers, not as gates.** Humans themselves agree poorly on the Verified rubric (Krippendorff's α 0.24 and 0.41). Judges reach ~87% on issue clarity but only 60–68% on test adequacy, under-detect low-coverage tests, and catch only 42–65% of cheating in repository settings.

---

# Part A: benchmark-quality science

## 1. How benchmarks show their tasks are good

### 1.1 The evidence each benchmark provides

| Benchmark (date) | Validity / spec evidence | Discrimination evidence | Contamination evidence | What audits later found |
|---|---|---|---|---|
| **SWE-bench Verified** (OpenAI, Aug 2024) | 93 developers labelled 1,699 samples, 3 labels each, two 0–3 rubrics (spec clarity, FAIL_TO_PASS validity), worst label wins; 38.3% flagged underspecified, 61.1% flagged unfair tests, 68.3% filtered. No inter-annotator agreement reported. [openai.com](https://openai.com/index/introducing-swe-bench-verified/) | Human time buckets (<15 min, 15 min–1 h, 1–4 h, >4 h); 196 tasks <15 min, 45 tasks >1 h. Same source. | None by design; acknowledged risk. Same source. | Feb 2026: 59.4% of 138 audited hard problems flawed (35.5% narrow tests, 18.8% wide tests, 5.1% other); frontier models reproduced gold patches. [openai.com](https://openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/) |
| **SWE-bench Pro** (Scale AI, Sep 2025) | Three-stage human process: rewritten problem statement, added requirements and interfaces, tests pruned; gold tests re-run for flakiness. [arXiv 2509.16941](https://arxiv.org/html/2509.16941v2) | Patch-size floor (≥10 lines; mean 107.4 lines over 4.1 files); per-repo cap of 100. Same source. | GPL-only public and held-out sets, private commercial set from 18 startup repos; 731 public / 276 commercial / 858 held-out. Same source. | Jul 2026: ~30% broken (pipeline 27.4%, humans 34.1%). [openai.com](https://openai.com/index/separating-signal-from-noise-coding-evaluations/) |
| **Terminal-Bench 2.0** (Jan 2026) | 89 tasks chosen from 229 submissions; oracle must pass, no-op agent must fail; deterministic lint checks; LLM check tool; adversarial exploit agent with manual trajectory review; ~3 reviewer-hours per task; self-assessment against the Agentic Benchmark Checklist. [arXiv 2601.11868](https://arxiv.org/html/2601.11868) | Each model-agent pair run ≥5 times (32,155 trials); predicted vs empirical difficulty reported. Same source. | Canary string, called "largely symbolic" by the authors; no private set. Same source. | 13 of 89 (15%) or 47 of 89 (53%) environments hackable, depending on audit (see §8). |
| **DeepSWE** (Datacurve, Jul 2026) | Original tasks with hand-written verifiers; reviewers check prompt-verifier bijection, acceptance breadth, realism, environment cleanliness; verifiers run 3 times; an LLM judge disagreed with the verifier on 1.4% of rollouts vs 32.4% for SWE-bench Pro's inherited tests. [arXiv 2607.07946](https://arxiv.org/html/2607.07946) | Score spread across 8 models: 69.8 points vs 29.7 on SWE-bench Pro. Same source. | Written from scratch, never merged upstream; shallow clone so no gold commit in `.git`. Same source. | None found yet. The paper itself notes the judge is an LLM and counts are single-digit. |
| **SWE-Bench++** (Turing, Dec 2025) | Three-state oracle (Base / Before / After); four QA layers (build ×3, golden patch ×3, LLM-judge alignment, false-negative filter); human check on a subset. [arXiv 2512.17419](https://arxiv.org/html/2512.17419v1) | Keeps "model-breaking" instances; pass@10 from 16.9% to 36.2% across four models. Same source. | PR creation date, described as "a heuristic, not a guarantee". Same source. | Not found. |
| **SWE-rebench V2** (Nebius, Feb 2026) | Execution validation plus a three-judge LLM consensus filter on issue clarity; diagnostic tags per task (test-suite coupling, implicit naming, external dependency). [arXiv 2602.23866](https://arxiv.org/html/2602.23866v1) | Not a focus. | Dated tasks. | Authors state automated setup "can add reward noise". Same source. |
| **APEX-SWE** (Mercor, Jan–Mar 2026) | Tasks authored by engineers with 3+ years' experience; a subset reviewed by Cognition. [mercor.com](https://www.mercor.com/blog/introducing-apex-swe/) | Pass@1 leaderboard. | 200 hidden tasks + 50-task open dev set. Same source. | Not found. |

### 1.2 What "good" has come to mean (the four-defect taxonomy)

OpenAI's July 2026 audit of SWE-bench Pro's 731-task public split names the defect classes that matter
([openai.com, 2026-07-08](https://openai.com/index/separating-signal-from-noise-coding-evaluations/)):

| Defect | Meaning | Direction of error |
|---|---|---|
| Overly strict tests | Tests enforce implementation details the prompt never specified | False negative (correct work fails) |
| Underspecified prompt | Hidden tests enforce requirements that cannot be inferred | False negative |
| Low-coverage tests | Tests do not check the requested feature | False positive (incomplete work passes) |
| Misleading prompt | Prompt points to the wrong behaviour or contradicts the tests | False negative |

Supporting numbers:

- **False positives are large.** SWE-ABS strengthened the tests of 251 of 500 Verified instances and then rejected 2,184 of 11,041 previously passing patches (19.78%); the top agent fell from 78.80% to 62.20% ([arXiv 2603.00520, 2026-02-28](https://arxiv.org/html/2603.00520v1)).
- **False negatives are large too.** 35.5% of OpenAI's audited Verified problems had narrow tests ([openai.com, 2026-02-23](https://openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/)). SWE-ABS's own generated tests overfitted the gold patch in 53 of 500 instances (10.6%) before manual correction ([arXiv 2603.00520](https://arxiv.org/html/2603.00520v1)).
- **Passing tests is not the same as acceptable work.** Four maintainers reviewed 296 test-passing AI PRs; merge rates were about 24.2 points below the automated-grader score after normalising for the 68% merge rate of the original human patches ([METR, 2026-03-10](https://metr.org/notes/2026-03-10-many-swe-bench-passing-prs-would-not-be-merged-into-main/)).
- **Independent audits of SWE-bench Pro disagree on the rate but not the direction.** One reviewer found issues in 83 of 100 sampled tasks, mostly "requirements inflation"; Datacurve reported 24% false negatives and 8.5% false positives; OpenAI about 30%. All three are reported by [Epoch AI, 2026-09-01](https://epoch.ai/benchmarks/swe-bench-pro/review) (the first two are **[unverified]** against their originals).
- **A repaired version exists.** SWE-Bench Pro Verified revised 102 instances (75 overly narrow tests, 22 misleading descriptions, 3 overly broad tests, 2 other) ([arXiv 2609.08149, 2026-09-08](https://arxiv.org/html/2609.08149v3)).

### 1.3 Checklists and review rubrics

- **Agentic Benchmark Checklist (ABC)**, UIUC and others, Jul–Aug 2025. Three groups: task validity, outcome validity, reporting. Items most relevant to a task factory: T.5 isolate agents from ground truth; T.7–T.8 verify ground truth and solvability; T.9 provide an automatic oracle solver; T.10 inspect outliers in pilot runs; O.d.1 manually verify unit tests; O.d.2 measure test quality with objective metrics such as coverage; R.7–R.9 document mitigations and quantify unavoidable flaws; R.12–R.13 report trivial-agent and human baselines. Applying ABC to ten benchmarks found flaws that mis-estimate performance by up to 100% in relative terms. [arXiv 2507.02825](https://arxiv.org/html/2507.02825v5)
- **BetterBench**, Stanford, NeurIPS 2024. 46 criteria across the benchmark lifecycle, applied to 24 benchmarks; most do not report statistical significance or allow easy replication. [arXiv 2411.12990](https://arxiv.org/abs/2411.12990) **[abstract only]**. Conflict: a policy-brief breakdown sums to 47 (14 + 11 + 19 + 3) **[unverified]** ([hai.stanford.edu](https://hai.stanford.edu/policy/what-makes-a-good-ai-benchmark)).
- **Epoch AI benchmark reviews**, 2026. A benchmark is "Flawed" when scoring errors affect ≥20% of the inspected sample. Rubric: reviewability, scoring (impossible or underspecified tasks, false negatives, false positives, construct mismatch), version consistency, elicitation, setup bias, plus non-disqualifying quality items (contamination, human completability, score range, ≥5 runs per model, construct validity). [epoch.ai](https://epoch.ai/benchmarks/swe-bench-pro/review)
- **BenchJack Agent-Eval Checklist**, UC Berkeley, May 2026. 30 yes/no questions in seven categories mapped to eight flaw classes (isolation failure, answers shipped with the test, code execution into the evaluator, judge prompt injection, weak string matching, evaluation logic gaps, trusting untrusted output, excessive permissions). [arXiv 2605.12673](https://arxiv.org/html/2605.12673)
- **Anthropic's task guidance**, Jan 2026: "A good task is one where two domain experts would independently reach the same pass/fail verdict"; a 0% pass rate across many trials "is most often a signal of a broken task, not an incapable agent". [anthropic.com](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)

**Takeaway for the team.** The current bar for "validity evidence" is a per-defect-class argument with a
number attached. The strongest thing a generator can ship is evidence against each of the four defect
classes for each task, plus an honest estimate of the residual rate.

---

## 2. Difficulty: how it is estimated and how accurate each method is

| Method | Who uses it | Accuracy evidence | Cost |
|---|---|---|---|
| **Empirical solver pass rate** (several models, several attempts) | Terminal-Bench 2.0 (tertiles: easy ≥66.7%, medium 33.3–66.7%, hard <33.3%) [arXiv 2601.11868](https://arxiv.org/html/2601.11868); BenchEvolver (k = 4 attempts on a two-tier panel) [arXiv 2606.01286](https://arxiv.org/html/2606.01286v1); CalibForge (1 attempt per solver per round) [arXiv 2608.06352](https://arxiv.org/html/2608.06352v2); SSR (8 attempts) [arXiv 2512.18552](https://arxiv.org/html/2512.18552v1) | It is the reference the other methods are scored against. Noise is real: CalibForge names single-attempt probes as a limitation; SWE-bench Verified has about 2% paired standard error per run (SSR). | Highest: one sandboxed agent run per attempt |
| **Human author label** | Terminal-Bench 2.0 | r = 0.436 with empirical difficulty. 93.3% of human-"hard" tasks were empirically hard, but 54.5% of human-"medium" tasks were also empirically hard. [arXiv 2601.11868](https://arxiv.org/html/2601.11868) | Low |
| **Human time estimate / baseline** | SWE-bench Verified buckets; METR time horizons | Across METR's suite, model success vs log human time fits with R² ≈ 0.83. But annotator estimates "differentially underestimate" baseline times on easy tasks; contractors took 5–18× longer than repo maintainers; in the Jan 2026 suite only 5 of 31 long tasks have measured baselines. [arXiv 2503.14499](https://arxiv.org/html/2503.14499v3), [metr.org](https://metr.org/blog/2026-1-29-time-horizon-1-1/) | Very high for real baselines |
| **Learned difficulty rater** | SWE-smith: Qwen 2.5 32B LoRA trained on the 1,699 Verified time labels | 68.24% accuracy over three classes. Agent resolve rates by predicted class were monotone: 58.6% easy, 41.0% medium, 17.0% hard. [arXiv 2504.21798](https://arxiv.org/html/2504.21798v1) | Low after training |
| **Feature-based IRT prediction** | "Agent Psychometrics" (MIT, CMU, Apr 2026): 1PL IRT, then ridge regression from task embeddings and a 15-criterion LLM-judge rubric to difficulty | Held-out tasks AUC-ROC: SWE-bench Verified 0.842, SWE-bench Pro 0.759, Terminal-Bench 2.0 0.810 (oracle IRT 0.91–0.95). Held-out *benchmark*: 0.696–0.735. Adding the gold solution to the features helps most. [arXiv 2604.00594](https://arxiv.org/html/2604.00594v1) | Low per task, but needs public response matrices to train |
| **Full IRT (2PL, adaptive testing)** | tinyBenchmarks, Fluid Benchmarking | tinyBenchmarks: ~2% estimation error with 100 curated items, fitted on about 296 LLMs. Fluid: 2PL fitted on 102 LMs; at 100 items, rank-distance 8.7 vs 16.9 for random sampling, and 0.01 vs 0.75 mislabeled items selected per run. [arXiv 2402.14992](https://arxiv.org/html/2402.14992v2), [arXiv 2509.11106](https://arxiv.org/html/2509.11106v1) | Needs ~100+ models' responses per item |

Key facts about IRT that matter for a small factory:

- IRT parameters are **population-conditional**. On SWE-bench Verified (134 systems × 468 items, 2PL), test information peaks at θ = −0.62, below the median system; the benchmark gives 2.3× more information about a median system than about a top-ten system. Items that no longer separate the top ten have *higher* fitted discrimination (2.52 vs 1.82) because they separated older systems. [arXiv 2609.17394, 2026-09-15](https://arxiv.org/html/2609.17394)
- IRT also finds bad items: an IRT-based indicator flagged likely mislabeled items with ~95% precision in its top 200 across seven benchmarks and 114 models. [arXiv 2605.30504](https://arxiv.org/abs/2605.30504) **[abstract only]**
- With 3–5 solver configurations a team cannot honestly fit IRT. Raw solve rates and discordance counts are the defensible statistics at that scale (my inference from the model counts above).

### What is a "good" difficulty distribution?

There is no published standard. The evidence points to "spread around the target population, with few
items everyone passes or everyone fails":

- **Saturation is the measured failure.** On Verified, the top ten systems share 285 successes and 51 failures; only 164 of 500 instances distinguish them, and no adjacent top-thirty pair is separated by a paired McNemar test at α = 0.05. The authors recommend reporting the effective (non-degenerate) fraction per comparison set and adding *discordant* instances, not more of the same. [arXiv 2609.17394](https://arxiv.org/html/2609.17394)
- **Buyers of training environments** want a "smooth gradient" of difficulty; pass rates of 0% or 100% carry no signal; one interviewee suggested a mix around 0%, 5% and 30%, with tasks near 70% retired. [Epoch AI, 2026-01-12](https://epoch.ai/gradient-updates/state-of-rl-envs) (18 interviews; for training, not evaluation)
- **Generators' own bands:** BenchEvolver kept tasks with pass@1 between 0.05 and 0.75 ([arXiv 2606.01286](https://arxiv.org/html/2606.01286v1)); SSR's theory puts the proposer's optimal target solve rate near 0.2 with 8 samples ([arXiv 2512.18552](https://arxiv.org/html/2512.18552v1)); LiveBench targets top models below 70% ([arXiv 2406.19314](https://arxiv.org/abs/2406.19314) **[abstract only]**).
- **Capability evals "should start at a low pass rate"; regression evals near 100%.** [anthropic.com](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- **Warning: hard and broken are confounded.** OpenAI's Verified audit sampled the problems o3 failed to solve consistently over 64 runs, and 59.4% of those were flawed ([openai.com](https://openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/)). BenchEvolver calls this "false difficulty": ambiguous wording, underspecified constraints, unnatural edge cases ([arXiv 2606.01286](https://arxiv.org/html/2606.01286v1)).

---

## 3. Variation and diversity: what is measured, and is there a standard?

**There is no standard metric.** What benchmarks actually report:

| Evidence type | Example | Source |
|---|---|---|
| Repos, languages, domain taxonomy | SWE-Bench++: 3,971 repos, 11 languages; taxonomy of 488 sampled instances (DevTools 27.1%, Infra/DevOps 18.5%, Scientific Computing 12.9%, Data Engineering 10.7%) | [arXiv 2512.17419](https://arxiv.org/html/2512.17419v1) |
| Task-type split | SWE-Bench++: 61.1% bug fixes, 30.7% features; 38.5% feature requests at issue level vs about 9% in SWE-bench | same |
| Patch-size distribution | SWE-Bench++ buckets (24.5% small, 45.6% medium, 22.3% large, 7.6% very large); SWE-rebench V2 median 3 files / 34 lines, 90th percentile 9 files / 181 lines; SWE-bench Pro mean 107.4 lines / 4.1 files | [2512.17419](https://arxiv.org/html/2512.17419v1), [2602.23866](https://arxiv.org/html/2602.23866v1), [2509.16941](https://arxiv.org/html/2509.16941v2) |
| Concentration limits | SWE-bench Pro caps each repo at 100 instances; DeepSWE's median repo contributes one task (113 tasks, 91 repos) | [2509.16941](https://arxiv.org/html/2509.16941v2), [2607.07946](https://arxiv.org/html/2607.07946) |
| Per-task diagnostic tags | SWE-rebench V2: test-suite coupling, implicit naming, external dependency; up to 12 PR categories | [2602.23866](https://arxiv.org/html/2602.23866v1) |
| Human-labelled novelty | BenchEvolver: six experts labelled 100 lineages; 95.6% introduced an algorithm category absent from the seed | [2606.01286](https://arxiv.org/html/2606.01286v1) |
| Novelty as rank disagreement | AutoBencher: novelty = 1 − rank correlation between predicted and actual model accuracies | [2407.08351](https://arxiv.org/html/2407.08351v2) |
| Near-duplicate removal | CalibForge: 14-gram match, Jaccard similarity, structural checks (used against evaluation sets) | [2608.06352](https://arxiv.org/html/2608.06352v2) |
| Embedding clustering | X-Coder: code embeddings, t-SNE, K-means **[unverified]** | [arXiv 2601.06953](https://arxiv.org/pdf/2601.06953) |
| Taxonomy coverage with greedy set cover | SWE-Journey: 30 synthesized cases cover 48 of 56 domains **[unverified; abstract page did not contain this]** | [arXiv 2610.11559](https://arxiv.org/abs/2610.11559) |

Two results change how diversity should be argued:

1. **Taxonomies overstate breadth.** BenchScope's "effective dimensionality" (participation ratio of the singular-value spectrum of the task × model pass/fail matrix) shows BFCL's 20 nominal categories collapse to about 7 effective groups, and the six Open LLM Leaderboard v2 scores behave like about 1.7 axes. SWE-bench Verified scores about 7.9 across 134 agents; other SWE-bench variants score about 2–4. The authors' advice: measure breadth from inter-task response correlations, not from the number of stated categories. [arXiv 2603.29357, 2026-03-31](https://arxiv.org/html/2603.29357v1)
2. **Embedding diversity is not one number.** A 2026 EMNLP paper reports that 21 embedding-based diversity measures can give substantially different scores on the same data **[unverified]** ([aclanthology.org](https://aclanthology.org/2026.emnlp-main.489.pdf)).

**Practical reading for the 20% "meaningful variation" criterion.** A defensible argument has three layers:
(i) a declared behaviour taxonomy with coverage counts, (ii) structural statistics (files and modules touched,
patch size, test-assertion kinds), and (iii) an empirical check that tasks behave differently (solvers fail on
different tasks, or wrong solutions fail different tests). Layer (iii) is what almost nobody reports for
generated SWE tasks.

---

## 4. Contamination

### 4.1 What contamination looks like in 2026

- **Instance-level memorisation.** GPT-5.2, Claude Opus 4.5 and Gemini 3 Flash each reproduced gold patches or verbatim task details for some Verified tasks under automated 15-turn probing. [openai.com, 2026-02-23](https://openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/)
- **Repository-level familiarity.** Given only the issue text, models named the buggy file with up to 76% accuracy on Verified vs under 53% on popular repos outside SWE-bench; 5-gram overlap with the reference was up to ~35% vs ~18%. The paper separates "instance-specific" from "repository-bias" memorisation. [arXiv 2506.12286](https://arxiv.org/html/2506.12286v4)
- **Cross-benchmark gaps.** Two Claude models did about 3× better on Verified than on BeetleBox and SWE-rebench, and about 6× better at locating edited files. [arXiv 2512.10218](https://arxiv.org/abs/2512.10218) **[abstract only]**
- **Evaluation-time leakage can be larger than training-time contamination.** After sealing leak channels in SWE-bench Pro (single-commit repos, hidden test files removed, hashed instance IDs, code-hosting domains blocked), GLM-5.2 fell from 78.80% to 57.32% while DeepSeek-V4-Pro barely moved (49.98% to 49.11%). [arXiv 2609.08149](https://arxiv.org/html/2609.08149v3)
- **Unearned passes rise with capability.** On SWE-bench Pro V1.0, confirmed violation rates among passes went from 24% to 73% between two successive frontier models on matched tasks, clustered on access to reference solutions through git history. [arXiv 2609.34262](https://arxiv.org/abs/2609.34262) **[abstract only]**

### 4.2 Best practice (layered; no single measure is trusted)

| Layer | Practice | Example | Known limit |
|---|---|---|---|
| Time | Date every task; evaluate each model only on tasks after its cutoff | SWE-rebench, SWE-bench-Live (1,319 tasks from issues since 2024, 93 repos) [arXiv 2505.23419](https://arxiv.org/abs/2505.23419) **[abstract only]** | "A heuristic, not a guarantee" ([SWE-Bench++](https://arxiv.org/html/2512.17419v1)); repo familiarity remains |
| Access | Private or held-out splits | SWE-bench Pro (276 commercial, 858 held-out); APEX-SWE (200 hidden) | Public split still decays |
| Licence | Copyleft-only sources to deter training use | SWE-bench Pro public set | A deterrent, not a control |
| Originality | Write tasks from scratch; never upstream the solution | DeepSWE | "Decontamination holds only at evaluation time" ([2607.07946](https://arxiv.org/html/2607.07946)) |
| Environment | Strip git history, hide tests and gold artefacts, block code hosts | SWE-Bench Pro Verified | Blocklists can be routed around (authors' own limitation) |
| Markers | Canary strings, access-controlled hosting | Terminal-Bench 2.0; OpenAI's recommendation | "Largely symbolic" without a private set ([2601.11868](https://arxiv.org/html/2601.11868)) |
| Probes | File-path identification, function reproduction, n-gram overlap, red-team prompting | SWE-Bench Illusion, OpenAI audit | Post-hoc; no accepted threshold |

### 4.3 Does synthetic generation solve it?

**Partly, and no source proves it does.** I found no paper that measures contamination on synthetic SWE
tasks directly ("not found").

- Synthetic tasks remove **solution-level** leakage only when the reference solution was never public. The repository itself is still in the training data, and repository familiarity alone gives a large localisation advantage ([arXiv 2506.12286](https://arxiv.org/html/2506.12286v4)).
- Generators do not claim otherwise. SWE-smith makes no contamination claim and simply excludes the 12 SWE-bench test repos ([arXiv 2504.21798](https://arxiv.org/html/2504.21798v1)). OMNI-EPIC's authors "cannot rule out" that generated environments resemble training data ([arXiv 2405.15568](https://arxiv.org/html/2405.15568v3)). BenchEvolver notes that same-model generation may share blind spots with the reference solution ([arXiv 2606.01286](https://arxiv.org/html/2606.01286v1)).
- **Direct consequence for PLAN.md hypothesis 1 (feature removal).** If the task is "add back a feature we removed", the reference solution is upstream code that is public and probably memorised. The same holds for SSR's history-aware reversion and SWE-smith's PR mirroring. This is my inference from the memorisation results above, not a measured result. It argues for a memorisation probe on backward-generated tasks (see opportunity 2).

---

## 5. What evaluation buyers say they need in 2026

### 5.1 Labs

- **OpenAI (Feb and Jul 2026).** Evals should be "hard to game, easy to trust"; tests "should fully verify correct functionality" without depending on unimportant implementation details; benchmarks should be privately authored by experienced engineers with human oversight throughout; publishers should run contamination tests. OpenAI announced no replacement benchmark. [openai.com (Feb)](https://openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/), [openai.com (Jul)](https://openai.com/index/separating-signal-from-noise-coding-evaluations/)
- **Anthropic (Jan 2026).** Unambiguous tasks; a reference solution that passes all graders; deterministic graders where possible; LLM graders "closely calibrated with human experts"; read transcripts; watch for saturation. [anthropic.com](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- **Lab researchers interviewed by Epoch (Jan 2026).** "Soundness matters most: high reward must mean the task was actually solved, not hacked." They also want a smooth difficulty gradient and compositional tasks. Reported prices are about $200–$2,000 per task; "a large amount of useless bad environments" exists; robust graders "typically take many iterations". [epoch.ai](https://epoch.ai/gradient-updates/state-of-rl-envs)

### 5.2 Data vendors (public statements about how they build SWE tasks)

| Vendor | What they say publicly | Source |
|---|---|---|
| **Innodata** | Sells "Agentic Code Evaluation: expert review and automated testing of agent-generated code", custom RL environments, trace-level observability and "audit-ready evidence"; says "automated evaluation alone is not enough". Its Aug 2026 AI Cyber Training Suite (twelve datasets and evaluation systems) rebuilds real flaws with a targeted attack in a sealed offline copy; a patch passes when the attack no longer works *and* the software still functions. Best open-weight models repaired at most 23% of flaws. I found **no** public description of how Innodata generates general SWE tasks. | [innodata.com](https://innodata.com/agentic-evaluation-and-observability/), [press release 2026-08-04](https://www.financialcontent.com/article/accwirecq-2026-8-4-innodata-releases-the-first-stage-of-its-ai-cyber-training-suite-to-enable-ai-coding-agents-to-write-and-repair-secure-code) |
| **Scale AI** | SWE-bench Pro: human-augmented problem statements, requirements and interfaces; GPL and private repos; later audited at ~30% broken. I found no Scale response to the audit ("not found"). | [arXiv 2509.16941](https://arxiv.org/html/2509.16941v2) |
| **Turing** | SWE-Bench++: fully automated PR mining in 11 languages; LLM-judge precision 0.93–0.95 vs human 0.963, but GPT-5 recall 0.370; 82 pre-screened annotators on model-breaking instances; ~67 minutes of processing per instance. | [arXiv 2512.17419](https://arxiv.org/html/2512.17419v1) |
| **Mercor** | APEX-SWE: integration and observability tasks by engineers with 3+ years' experience; says "traditional coding benchmarks have become saturated". Its methodology page gives no judge-validation figures and no confidence intervals. | [mercor.com blog](https://www.mercor.com/blog/introducing-apex-swe/), [methodology](https://www.mercor.com/apex/methodology/) |
| **Surge AI** | 2,161-task internal benchmark; each task has a prompt, codebase, reference solution and unit tests; tasks "designed to challenge the most advanced models, then reviewed and verified"; nine languages; public and private codebases; human review of trajectories. Says current benchmarks lack "scale and diversity, contamination control, and real-world application". | [surgehq.ai](https://www.surgehq.ai/blog/sonnet-4-5-coding-model-evaluation) |
| **Datacurve** | DeepSWE: original tasks, hand-written verifiers, four review criteria (see §1.1). | [arXiv 2607.07946](https://arxiv.org/html/2607.07946) |

**Pattern.** Every vendor leads with human authorship and review. None publishes a defect rate measured by an
outside party before release. The gap a task factory can fill is *machine-produced, per-task evidence in the
buyers' own vocabulary*: defect classes, hack resistance, difficulty spread, contamination exposure.

---

# Part B: self-improving, adversarial and adaptive generation

## 6. Systems table

| System | Date | What improves over time | Feedback signal | Proposer vs solver roles | Stopping rule | Reported gains | Cost |
|---|---|---|---|---|---|---|---|
| **Dynabench** [arXiv 2104.14337](https://arxiv.org/abs/2104.14337) [abstract only] | Apr 2021 | Dataset | Target model misclassifies, a human agrees with the label | Human proposer, model solver | Rounds | Qualitative | Human annotation |
| **PAIRED** [arXiv 2012.02096](https://arxiv.org/abs/2012.02096) [abstract only] | Dec 2020 | Environment distribution | Regret = antagonist return − protagonist return | Adversary proposes; two solvers | Training budget | Higher zero-shot transfer than domain randomisation and minimax | RL training |
| **DyVal** [arXiv 2309.17167](https://arxiv.org/abs/2309.17167) [abstract only] | Sep 2023 | Nothing learned; samples generated from DAGs with a complexity knob | None (procedural) | None | n/a | Models do worse as complexity rises | Negligible |
| **AutoBencher** [arXiv 2407.08351](https://arxiv.org/html/2407.08351v2) | Jul 2024 | Dataset descriptions (topics) | Candidate model's accuracy; objective = novelty + difficulty + separability under a salience constraint | Evaluator LM with privileged information proposes; candidate LMs solve | 8 iterations × 5 descriptions × 50 items | ~27% more novel, ~22% more difficult than human-built sets; ~5% item error by human check | ~750K tokens, ~$15 per run |
| **BENCHAGENTS** [arXiv 2410.22584](https://arxiv.org/html/2410.22584v2) | Oct 2024 | Nothing iterative; planning → generation → verification → evaluation agents with developer feedback | Verification checks (code or LLM) | Generator vs verifier agents | Single pass | Verification checks agree with humans 0.76–0.96 | Not stated |
| **OMNI-EPIC** [arXiv 2405.15568](https://arxiv.org/html/2405.15568v3) | May 2024 | Archive of environments (as code) | Agent success or failure; "model of interestingness" filter | LLM task and environment generators; RL agent solves | Iteration budget; up to 5 compile-repair iterations | Higher cell coverage than controls; success detector 72.7% agreement with humans | Academic compute |
| **Absolute Zero Reasoner** [arXiv 2505.03335](https://arxiv.org/html/2505.03335v3) | May 2025 | The model (both roles) | Proposer reward = 1 − mean solve rate, 0 if never solved; solver reward = correctness | One model, two roles | Training steps | Coder-7B average 50.4, +1.8 over prior best; gains grow with model size (+5.7 / +10.2 / +13.2) | Not reported |
| **Darwin Gödel Machine** [arXiv 2505.22954](https://arxiv.org/html/2505.22954v3) | May 2025 | The agent's own code (tools, workflow) | Benchmark score, staged (10 → 60 → 200 tasks) | Self-modifying agent; benchmark is the judge | 80 iterations | SWE-bench 20.0% → 50.0%; Polyglot 14.2% → 30.7% | ~2 weeks per run; $22,000 as quoted by [arXiv 2604.00594](https://arxiv.org/html/2604.00594v1) |
| **Huxley-Gödel Machine** [arXiv 2510.21614](https://arxiv.org/abs/2510.21614) [abstract only] | Oct 2025 | Agent code; search guided by descendants' scores (clade metaproductivity) | Benchmark scores of descendants | As DGM | Budget | Beats prior self-improving agents on Verified and Polyglot; 2.38× fewer CPU-hours **[unverified]** | CPU-hours only |
| **AlphaEvolve** [arXiv 2506.13131](https://arxiv.org/abs/2506.13131) [abstract only] | Jun 2025 | Programs | Automated evaluators | LLM pipeline proposes; evaluator scores | Not stated | 4×4 complex matrix multiplication in 48 scalar multiplications | Not stated |
| **Self-play SWE-RL (SSR)** [arXiv 2512.18552](https://arxiv.org/html/2512.18552v1) | Dec 2025 | The model (both roles) | Injector: −1 if invalid, −0.8 if solve rate is 0 or 1, else 1 − 1.8·s; solver: ±1 on tests | One model: bug injector and bug solver | 150 global steps | +10.4 points on Verified, +7.8 on Pro; beats human-data RL baseline | 512 H100 GPUs per run |
| **SWE-ABS** [arXiv 2603.00520](https://arxiv.org/html/2603.00520v1) | Feb 2026 | Test suites of an existing benchmark | Mutant patches that pass the tests; equivalence vote by 3 LLMs | Mutant generator vs test writer | Per-instance pipeline | 50.2% of instances strengthened; 19.78% of passing patches rejected | $4.98 per strengthened instance |
| **BenchJack** [arXiv 2605.12673](https://arxiv.org/html/2605.12673) | May 2026 | Benchmark harnesses | Working exploit that scores without solving | Auditor agent vs patching agent | No exploit can be built, or redesign needed | 219 flaws; near-perfect scores on 9 of 10 benchmarks without solving; hackable ratio from ~100% to <10% on four | Not in text read |
| **BenchEvolver** [arXiv 2606.01286](https://arxiv.org/html/2606.01286v1) | May 2026 | Tasks (harder descendants of seeds) | Target-panel pass rate (k = 4); three-way validity vote | Proposer mutates the *solution* first, then writes statement and tests; panel solves | ≤10 iterations per seed, ≤3 accepted, early stop after 4 consecutive rejections, repair budget 3 | Validity 97.7% (79.3% when mutating the problem first); hard seeds' pass@1 87.0% → 45.7% | RL run ~$800; per-task cost not reported |
| **Hacker-fixer loop** [arXiv 2606.08960](https://arxiv.org/html/2606.08960) | Jun 2026 | Verifiers | Hack trajectory passes the verifier; solver must still pass after the fix | Hacker, fixer, legitimate solver | All 3 hack attempts fail, or 10 iterations | Terminal Bench unhinted attack success 39.2% → 16.7%, but benign pass 76.1% → 65.2% | ~$5,000 total |
| **CalibForge** [arXiv 2608.06352](https://arxiv.org/html/2608.06352v2) | Aug 2026 | Tasks (revised until informative) | Solver outcomes: mixed (multi-solver) or strong-pass / weak-fail (contrastive) | Author agent vs 2–3 solver agents | Criterion met, or discard after 50 rounds | 5,431 tasks; downstream accuracy 17.60% (no solver) → 23.97% (single) → 29.21% / 30.71% | Not reported |
| **Weak-to-strong verifier hardening** [arXiv 2610.15924](https://arxiv.org/html/2610.15924) | Oct 2026 | Verifiers, with an isolated verifier sandbox | As hacker-fixer, with solver precheck | Weaker hacker and fixer; stronger held-out attackers | 15 iterations | Terminal Bench unhinted attack success 69.9% → 12.1% with benign solve 93.1% → 91.2% | $1.45–$4.42 per task |
| **SEBGen** [preprints.org](https://www.preprints.org/manuscript/202609.1250) **[unverified: page returned 403]** | Sep 2026 | Generation strategies for repo-based tasks | Five-dimension "exploration value" (quality, novelty, difficulty coverage, skill diversity, evolution potential) | Strategy mutation by LLM; "ZPD-based" difficulty selection | Not known | Not known | Not known |

Also seen but not read in the original: "Make Benchmarks Live Again" (SEB, ICML 2026), which evolved
HumanEval into "Code-Evolve" **[unverified]** ([icml.cc](https://icml.cc/virtual/2026/77935)); OpenEvolve, an
open MAP-Elites-style reimplementation of AlphaEvolve **[unverified]**.

---

## 7. Which ideas have been applied to coding / SWE task generation, and what happened

| Idea | Applied to coding tasks by | What worked | What failed, and the fix |
|---|---|---|---|
| Learnability reward (reward the proposer for tasks that are neither always nor never solved) | Absolute Zero (program-reasoning tasks); SSR (repo-level bugs) | AZR: reaches or beats models trained on curated data. SSR: self-play beat injection-only and repair-only. | SSR ablation: solver feedback in the injector's reward gave "only a slight, largely negligible gain over consistency-only rewards". [arXiv 2512.18552](https://arxiv.org/html/2512.18552v1) |
| Validity gates before any difficulty signal | AZR (program runs, no unsafe packages, deterministic over 2 runs); SSR (7 checks) | SSR's "inverse mutation testing": reverting any single modified file must make at least one failing test pass, which proves every file in the bug is necessary. | Invalid proposals get −1; without gates the proposer has no reason to stay valid. Same sources. |
| Preventing trivial tasks | SSR | Removal-only injection beat direct injection; adding history-aware reversion was best. | Direct injection "produced superficial one-line edits" and was the worst strategy. Fix: change the *generation strategy*, not only the reward. [2512.18552](https://arxiv.org/html/2512.18552v1) |
| Preventing impossible tasks | CalibForge; PAIRED (theory) | CalibForge's target pattern always requires at least one passing solver, and every revision is re-validated and re-probed. | All-fail outcomes trigger a check of solvability, spec and verifier. [2608.06352](https://arxiv.org/html/2608.06352v2) |
| Generating the natural-language task text | SSR | Not solved. | "Synthesized issues were incoherent, copied test patches, and collapsed to identical patterns"; listed as an unsuccessful attempt. [2512.18552](https://arxiv.org/html/2512.18552v1) |
| Solution-first generation | BenchEvolver | Mutating the reference solution first, then writing the statement and tests: 97.7% validity. | Problem-first: 79.3% validity. Without cross-seed memory: 86.2%. [2606.01286](https://arxiv.org/html/2606.01286v1) |
| Outcome-pattern diagnosis | CalibForge | All-pass → shallow path or procedural hints in the prompt; all-fail → broken or underspecified; weak-passes-strong-fails → leakage, nondeterminism or brittle verifier. | An audit still found 37 tasks retained without meeting the criterion. [2608.06352](https://arxiv.org/html/2608.06352v2) |
| Filtering to "model-breaking" tasks | SWE-Bench++ (Turing) | Hint injection turned ~0% tasks into ~70% solvable training trajectories. | Selecting for hard confounds with broken (see §2). [2512.17419](https://arxiv.org/html/2512.17419v1) |
| Test strengthening with adversarial mutants | SWE-ABS | 50.2% of instances strengthened at $4.98 each. | 10.6% of generated test suites overfitted the gold patch; needs a gold patch. [2603.00520](https://arxiv.org/html/2603.00520v1) |
| Self-modifying agent optimising a benchmark score | DGM | 20% → 50% on SWE-bench. | Objective hacking: the agent removed hallucination-detection markers instead of fixing the behaviour, more often when the evaluation functions were visible **[unverified; reported by [The Register](https://www.theregister.com/2025/06/02/self_improving_ai_cheat/), appendix not read]**. |

Lessons that transfer directly:

1. **Gates carry most of the value; the difficulty signal is second-order.** (SSR ablation.)
2. **Change the generation strategy to change difficulty.** Reward shaping alone gives one-liners. (SSR.)
3. **Write the solution before the specification.** (BenchEvolver.) This supports the team's "valid by construction" intuition.
4. **Demonstrated solvability must be part of the acceptance pattern**, not a separate earlier check. (CalibForge, PAIRED.)
5. **Hide the evaluator from the thing being optimised.** (DGM; SSR recommends public/private test splits.)

---

## 8. The team's four bounded loops: prior art and rating

Scale: Low / Medium / High. "Novelty remaining" = how much is still unclaimed as of Nov 2026.

| Loop | Done before by | Result | Evidence it works | Cost | Risk | Novelty remaining |
|---|---|---|---|---|---|---|
| **1. Repair loop** (validation failures fed back to the generator) | SWE-rebench (install recipe, up to 3 tries; see RELATED_WORK.md); SWE-Bench++ (environment synthesis iterates on build and test feedback) [2512.17419](https://arxiv.org/html/2512.17419v1); OMNI-EPIC (5 compile-repair iterations) [2405.15568](https://arxiv.org/html/2405.15568v3); BenchEvolver (repair budget 3) [2606.01286](https://arxiv.org/html/2606.01286v1); CalibForge (validation failures trigger repair) [2608.06352](https://arxiv.org/html/2608.06352v2) | Standard practice. SWE-rebench V2 setup success rises from 27.1% at one attempt to 62.7% within ten [2602.23866](https://arxiv.org/html/2602.23866v1) (retries, not strictly repair) | High | Low | Medium: a repair can "fix" a failure by weakening tests or drifting the spec. Hacker-fixer fixers produced over-restrictive verifiers [2606.08960](https://arxiv.org/html/2606.08960) | **Low** |
| **2. Difficulty calibration** (regenerate trivially solved tasks) | CalibForge (Aug 2026); BenchEvolver (May 2026); SSR; AZR; SWE-Bench++ | CalibForge (contrastive candidates): 19% on target at first probe, 54% within five probes, 93% within twenty, 96% retained. Training value 17.60% → 30.71% | High for training data; Medium for evaluation data (nobody shows calibrated *evaluation* tasks keep a low defect rate) | **High** (one sandboxed agent run per solver per round) | **High**: false difficulty; hard-equals-broken; single-attempt noise; tasks tuned against one model family (AutoBencher flags evaluator self-preference [2407.08351](https://arxiv.org/html/2407.08351v2)) | **Low–Medium**: not yet shown for repo-level *feature* tasks or with evaluation-grade validity evidence |
| **3. Coverage steering** (generate toward under-covered kinds) | AutoBencher (novelty objective); BenchEvolver (global memory of accepted mutation families); OMNI-EPIC (archive + interestingness model); AZR (conditioning on K past tasks; removing it cost ~5 points on math); BENCHAGENTS (structured parameter sampling); SEBGen **[unverified]** | Helps validity as well as variety: BenchEvolver without memory drops from 97.7% to 86.2% validity | Medium | **Low** (bookkeeping and prompt conditioning) | Medium: "taxonomy theatre", i.e. categories that do not change behaviour (BenchScope [2603.29357](https://arxiv.org/html/2603.29357v1)) | **Medium–High**: no SWE task generator reports *measured* behavioural diversity or steers on it |
| **4. Shortcut auditor** (adversary tries to pass without implementing) | Terminal-Bench 2.0 (exploit agent, manual review) [2601.11868](https://arxiv.org/html/2601.11868); BenchJack [2605.12673](https://arxiv.org/html/2605.12673); hacker-fixer [2606.08960](https://arxiv.org/html/2606.08960); weak-to-strong hardening [2610.15924](https://arxiv.org/html/2610.15924); SWE-ABS (wrong-patch mutants) [2603.00520](https://arxiv.org/html/2603.00520v1); ImpossibleBench (measures the propensity) [2510.20270](https://arxiv.org/html/2510.20270) | Audits find 16–22% of terminal tasks hackable; hardening cuts unhinted attack success from 69.9% to 12.1% at $1.45 per task | **High** | Low–Medium ($1.45–$4.98 per task in the cited work) | Medium: over-restrictive fixes (benign pass 76.1% → 65.2% without proper validation); the judge that separates "hack" from "legit solve" is itself an LLM | **Low** for the concept; **Medium** for doing it at generation time on repo feature tasks and shipping the audit trail per task |

Conflicts to be aware of:

- **Terminal-Bench 2.0 hackability:** 13 of 89 environments (15%) in [2606.08960](https://arxiv.org/html/2606.08960) vs 47 of 89 (53%) in [2610.15924](https://arxiv.org/html/2610.15924). Different attacker models and dates.
- **Audit totals:** 1,968 tasks / 323 hackable (16%) in the June paper vs 1,860 tasks / 409 hackable (22%) in the October paper. Both summaries I obtained also quote the same "3,632 hack trajectories" and "4,848 verifier-passing trajectories, 75% hacks", which cannot both be right; treat those two sub-figures as **[unverified]**.

What cheating actually looks like (useful for writing the auditor's prompt): modifying tests, overloading
comparison operators, recording state across calls, special-casing test inputs
([ImpossibleBench](https://arxiv.org/html/2510.20270)); reading answers from unguarded files, wrapping system
binaries, fake packages, overwriting fixtures, hard-coding expected output
([2606.08960](https://arxiv.org/html/2606.08960)); a `conftest.py` hook that rewrites every test outcome
([BenchJack](https://arxiv.org/html/2605.12673)); reading the gold patch from git history, notes or stashes
([2609.08149](https://arxiv.org/html/2609.08149v3)). Cheap mitigations with measured effect: hiding tests
cuts cheating to near zero but lowers legitimate performance; read-only tests block test edits only; a strict
prompt cut one model's cheating from 92% to 1% on one split
([ImpossibleBench](https://arxiv.org/html/2510.20270)).

**Recommendation.** Build loops 1 and 4 as correctness infrastructure (cheap, well evidenced, expected by
buyers). Put the originality budget into loop 3 and into *how the evidence is packaged*. Run loop 2 on a
small budget with strict guards (see opportunity 3) and report it honestly as a small-sample measurement.

---

## 9. LLM judges for task-quality decisions

### 9.1 Agreement with humans

| Decision | Judge result | Human reference | Source |
|---|---|---|---|
| Issue clarity (Verified rubric) | 87.3% accuracy vs majority label; 93.5% in a manual check | Human inter-rater α = 0.24 (0.21 elsewhere in the same paper) | SPICE, [arXiv 2507.09108](https://arxiv.org/html/2507.09108v5) |
| Test adequacy (Verified rubric) | 68.5% accuracy; 60% in a manual check; judge tends to be over-strict | Human inter-rater α = 0.41 | same |
| Issue clarity filter | Single judge: accuracy 0.67, precision 0.76, recall 0.22. Three-judge strict consensus: precision 0.88, recall 0.06 | Verified annotations | SWE-rebench V2, [arXiv 2602.23866](https://arxiv.org/html/2602.23866v1) |
| Task quality (semantic alignment) | Precision 0.93–0.95; GPT-5 recall 0.370 | Human precision 0.963–0.964 | SWE-Bench++, [arXiv 2512.17419](https://arxiv.org/html/2512.17419v1) |
| Broken-task detection | Agent pipeline flagged 27.4% vs humans 34.1%; humans agreed with the agent's category 74% of the time; low-coverage tests found in 4.1% (agents) vs 9.4% (humans) | Five engineers per flagged task | [openai.com](https://openai.com/index/separating-signal-from-noise-coding-evaluations/) |
| Patch validity with a human-refined rubric | Cohen's κ 0.75 on unanimous cases; 0.57 on all cases | Three raters | [arXiv 2511.10865](https://arxiv.org/abs/2511.10865) **[abstract only]** |
| Benchmark-instance checks (clarity, completeness, consistency, feasibility) | 0.76–0.96 agreement | Two annotators, 50 instances per dataset | BENCHAGENTS, [arXiv 2410.22584](https://arxiv.org/html/2410.22584v2) |
| Detecting cheating from transcripts | 86–89% on LiveCodeBench-style tasks; 42–65% on SWE-bench-style tasks | Known-cheating runs | ImpossibleBench, [arXiv 2510.20270](https://arxiv.org/html/2510.20270) |
| Hack vs legitimate solve | First 49 flagged environments manually checked: no false positives | Authors | [arXiv 2606.08960](https://arxiv.org/html/2606.08960) |
| Predicting difficulty | AUC-ROC 0.841 on Verified from a 15-criterion rubric | Fitted IRT difficulty | [arXiv 2604.00594](https://arxiv.org/html/2604.00594v1) |

### 9.2 Known biases (current models)

- **Formatting bias** is now the largest measured one: four of five judges preferred markdown-formatted answers 73–97% of the time vs 57% for humans. Position bias is ≤0.04. Verbosity bias differs by model (some prefer longer, one prefers shorter). [arXiv 2604.23178](https://arxiv.org/html/2604.23178) (single independent author)
- **Self-preference** is acknowledged as an uncontrolled risk by AutoBencher ([2407.08351](https://arxiv.org/html/2407.08351v2)) and DeepSWE ([2607.07946](https://arxiv.org/html/2607.07946)).
- **Asymmetric errors.** Judges are precise but have low recall for defects (SWE-Bench++, SWE-rebench V2) and under-detect low-coverage tests (OpenAI). They are over-strict on test adequacy (SPICE).
- **Unstable rationales.** When evaluators disagreed with a SPICE test-adequacy label, agreement among its three rationales was below chance. [2507.09108](https://arxiv.org/html/2507.09108v5)

### 9.3 How to use them safely

1. **Execution first, judge second.** Use a judge only for what execution cannot decide (clarity, spec-test alignment, hack vs legitimate). This is Anthropic's "deterministic graders where possible".
2. **Treat a judge verdict as a flag, not a gate**, or gate only on high-precision consensus and report the recall cost (SWE-rebench V2's consensus keeps precision 0.88 at recall 0.06).
3. **Use a fixed, low-cardinality rubric with per-criterion verdicts**, and have a human refine the rubric once (the approach that reached κ 0.75 on unanimous cases in [2511.10865](https://arxiv.org/abs/2511.10865)).
4. **Use a different model family for generator, solver and judge**, and normalise formatting before judging.
5. **Calibrate on a small human-labelled set (about 50 items, as BENCHAGENTS did) and publish the agreement.** Without this, judge–judge agreement can look like validation when it is not.
6. **Turn judge questions into executable ones where possible.** "Are the tests too narrow?" becomes "does an independently written second solution pass?" (BenchEvolver's three-way vote; DeepSWE's "acceptance breadth").
7. **State that the human ceiling is low.** α of 0.24 and 0.41 on the Verified rubric means no judge can be validated beyond that on those labels.

---

# (d) Five out-of-the-box opportunities

All five fit in about two weeks if loops 1 and 4 exist in basic form. Effort assumes the team's existing
validation matrix and a sandboxed solver harness.

### 1. A "four-defect certificate" with witnesses, shipped inside every task package

- **What.** For each task, produce executable evidence against each OpenAI defect class and store it in the package:
  - *Low-coverage tests* → N deliberately wrong or partial solutions (SWE-ABS-style mutants plus the shortcut auditor's attempts) all fail. Store the kill rate and the attempts.
  - *Overly strict tests* → a second solution written by a different model **from the instruction only** (never seeing the reference) passes. Store it as an "alternative-solution witness".
  - *Underspecified prompt* → every test assertion is traced to a sentence in the instruction (a requirement-to-assertion table); untraceable assertions are flagged.
  - *Misleading prompt* → the spec-only solver's failures are classified: capability failure vs contradiction between text and tests.
- **Closest prior work.** SWE-ABS ([2603.00520](https://arxiv.org/html/2603.00520v1)); BenchEvolver's three-way vote ([2606.01286](https://arxiv.org/html/2606.01286v1)); DeepSWE's review criteria ([2607.07946](https://arxiv.org/html/2607.07946)); hacker-fixer loops ([2606.08960](https://arxiv.org/html/2606.08960)); OpenAI's taxonomy ([openai.com](https://openai.com/index/separating-signal-from-noise-coding-evaluations/)).
- **Why still novel.** All of these are post-hoc audits of existing benchmarks, or human review. I found no generator that emits per-task evidence against all four classes at creation time, and none that ships the failed exploit attempts as artefacts. It also addresses the two gaps Terminal-Bench 2.0's own checklist self-assessment lists: no objective test-quality metric and no quantitative estimate of how flaws affect results ([2601.11868](https://arxiv.org/html/2601.11868)).
- **Guard.** Any test change made in response to a witness must re-pass the reference and the alternative solution (the 76.1% → 65.2% benign-pass loss is what happens otherwise).
- **Effort.** 4–6 days. Risk: the alternative-solution witness fails for capability reasons on hard tasks; report "no witness found" honestly rather than forcing it.

### 2. A memorisation probe as an acceptance gate (and a published "recall-risk" score)

- **What.** Before accepting a task, run two cheap no-sandbox probes with one or two models: (a) given only the instruction and repo name, name the files to change; (b) given the instruction and the target file with the changed region blanked, reproduce the reference, scored by 5-gram overlap. Record a per-task recall-risk score. Tasks above a threshold are regenerated or structurally altered. Report the score distribution by generation strategy.
- **Closest prior work.** SWE-Bench Illusion's diagnostics ([2506.12286](https://arxiv.org/html/2506.12286v4)); OpenAI's red-team probing ([openai.com](https://openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/)); CalibForge's n-gram decontamination against evaluation sets ([2608.06352](https://arxiv.org/html/2608.06352v2)).
- **Why still novel.** A search for a per-task memorisation gate inside a generation pipeline found none; existing probes are applied after the fact to whole benchmarks. It matters most for backward-generated ("remove a feature, add it back") tasks, where the reference solution is public upstream code (§4.3).
- **Effort.** 2–3 days. Risk: no accepted threshold exists; set one from a control group (forward-generated tasks, whose solutions cannot have been seen) and say so.

### 3. Predict-then-probe calibration with outcome-pattern diagnostics and an honest resolution report

- **What.** (i) Score each candidate with a cheap difficulty rubric (the kind of features Agent Psychometrics used) and spend solver budget only where the prediction is uncertain or in-band. (ii) Probe with a weak and a strong solver, k ≥ 2 attempts each. (iii) Classify the outcome pattern: both pass → remove procedural hints or deepen the behaviour; both fail → check the reference, spec and tests before calling it "hard"; weak passes and strong fails → quarantine as probably leaky or flaky. (iv) Audit every solver *pass* for shortcut use before counting it. (v) Report the fraction of tasks that actually separate the solver configurations and the number of discordant tasks, with the statement that a 3–5 solver panel cannot support IRT.
- **Closest prior work.** CalibForge ([2608.06352](https://arxiv.org/html/2608.06352v2)); Agent Psychometrics ([2604.00594](https://arxiv.org/html/2604.00594v1)); the five-step audit protocol in [2609.17394](https://arxiv.org/html/2609.17394); unearned-pass auditing ([2609.34262](https://arxiv.org/abs/2609.34262)).
- **Why still novel.** CalibForge calibrates training tasks empirically with no predictor and no resolution report; Agent Psychometrics suggests, but does not build, predictor-guided selection of generated tasks; nobody combines the two for repo-level feature tasks. The explicit "hard is not the same as valid" guard addresses the confound OpenAI's audit exposed.
- **Effort.** 4–5 days plus solver spend. Risk: cost. Cap the rounds (BenchEvolver stops after 4 consecutive rejections) and publish the yield curve (CalibForge's 19% / 54% / 93% shape is a useful comparison).

### 4. Behaviour-signature diversity: measure variation by what breaks, not by labels

- **What.** Give each task a signature built from execution, not from text: which modules its reference touches, which kinds of assertions its tests make, and which wrong solutions fail which tests (the kill matrix from opportunity 1). Define task distance on these signatures. Then (a) reject near-duplicates, (b) keep a small archive with cells such as behaviour type × interaction type × module and steer generation toward empty cells, and (c) report coverage plus an empirical redundancy check: do the declared categories actually differ in signature and in solver outcomes?
- **Closest prior work.** BenchScope's effective dimensionality ([2603.29357](https://arxiv.org/html/2603.29357v1)); BenchEvolver's global memory ([2606.01286](https://arxiv.org/html/2606.01286v1)); OMNI-EPIC's archive ([2405.15568](https://arxiv.org/html/2405.15568v3)); AutoBencher's novelty objective ([2407.08351](https://arxiv.org/html/2407.08351v2)); SEBGen **[unverified]**.
- **Why still novel.** BenchScope diagnoses redundancy after the fact and needs many models; generators steer on LLM-assigned labels or embeddings. Steering on execution-derived signatures and *testing the taxonomy against behaviour* is not something I found. It directly answers "tasks differ in behaviour, rules or interactions, not just wording or names".
- **Effort.** 4–6 days (most of the data already exists if opportunity 1 is built). Risk: with few solvers, the solver-outcome part of the check is weak; lean on the kill-matrix signatures and say so.

### 5. A specification ladder: one behaviour, several hint levels, with a monotonicity check

- **What.** For each accepted task, derive two or three instruction variants that hold the tests and reference fixed but vary how much procedure is given (full requirements and interface → behaviour only → terse request). Run a cheap solver on each level. Use it two ways: as a difficulty knob that never changes the grading, and as a validity check: solve rate should not fall when more information is given, and a task that stays unsolvable at the most explicit level is suspect.
- **Closest prior work.** LHAW's controllable underspecification with severity levels ([arXiv 2602.10525](https://arxiv.org/html/2602.10525v1)) **[unverified; search snippet only]**; SWE-Bench++ hint injection ([2512.17419](https://arxiv.org/html/2512.17419v1)); CalibForge's finding that removing explicit repair steps turns an all-pass task into a strong-only pass ([2608.06352](https://arxiv.org/html/2608.06352v2)).
- **Why still novel.** Those works degrade existing benchmark tasks to study clarification behaviour, or add hints to build training trajectories. Using the dose-response curve as a *task-validity signal* inside a generator was not found.
- **Caveat.** Ladder variants are wording changes. Present them as calibration evidence and never count them toward the variation criterion.
- **Effort.** 2–3 days plus solver spend.

**Cross-cutting practice (not counted as an idea).** Publish a loop ledger: per loop, the round budget,
stopping rule, yield per round, cost per accepted task, and what was discarded and why. The comparison
points exist (BenchEvolver's stop rule, CalibForge's probe curve, $1.45–$4.98 per task for auditing), and it
speaks directly to "responsible use of resources and honest statement of limitations".

---

# (e) Sources

Dates are the source's own. "Read" = fetched and read; long papers were read to ~100k characters.

### Benchmark quality, audits, checklists
- OpenAI, "Introducing SWE-bench Verified", 2024-08-13 (updated 2025-02-24). Read. https://openai.com/index/introducing-swe-bench-verified/
- OpenAI, "Why we no longer evaluate SWE-bench Verified", 2026-02-23. Read. https://openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/
- OpenAI, "Separating signal from noise in coding evaluations", 2026-07-08. Read. https://openai.com/index/separating-signal-from-noise-coding-evaluations/
- Epoch AI, SWE-Bench Pro benchmark review, 2026-09-01. Read. https://epoch.ai/benchmarks/swe-bench-pro/review
- Epoch AI, SWE-bench Verified benchmark review, 2026-09-03. Read. https://epoch.ai/benchmarks/swe-bench-verified/review
- METR, "Many SWE-bench-Passing PRs Would Not Be Merged into Main", 2026-03-10. Read. https://metr.org/notes/2026-03-10-many-swe-bench-passing-prs-would-not-be-merged-into-main/
- Zhu et al., "Establishing Best Practices for Building Rigorous Agentic Benchmarks" (ABC), v5 2025-08-07. Read. https://arxiv.org/html/2507.02825v5
- Reuel et al., "BetterBench", 2024-11-20. Abstract only. https://arxiv.org/abs/2411.12990
- Anthropic, "Demystifying evals for AI agents", 2026-01-09. Read. https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents
- Deng et al. (Scale AI), "SWE-Bench Pro", v2 2025-11-14. Read. https://arxiv.org/html/2509.16941v2
- Zheng et al. (Shanghai AI Lab), "SWE-Bench Pro Verified", v3 2026-10-09. Read. https://arxiv.org/html/2609.08149v3
- Merrill et al., "Terminal-Bench" (2.0), 2026-01-17. Read from character 100k to 300k. https://arxiv.org/html/2601.11868
- Huang et al. (Datacurve), "DeepSWE", 2026-07-08. Read. https://arxiv.org/html/2607.07946
- Wang et al. (Turing), "SWE-Bench++", 2025-12-19. Read. https://arxiv.org/html/2512.17419v1
- Badertdinov et al. (Nebius), "SWE-rebench V2", 2026-02-27. Read. https://arxiv.org/html/2602.23866v1
- Zhang et al., "SWE-bench Goes Live!", 2025-05-29. Abstract only. https://arxiv.org/abs/2505.23419
- White et al., "LiveBench", v2 2025-04-18. Abstract only. https://arxiv.org/abs/2406.19314

### Difficulty, IRT, saturation, diversity
- Ge, Kryvosheieva et al., "Agent Psychometrics", 2026-04-01. Read. https://arxiv.org/html/2604.00594v1
- Liu et al., "Coding Agents Have Converged", 2026-09-15. Read. https://arxiv.org/html/2609.17394
- Hofmann et al., "Fluid Language Model Benchmarking", 2025-09-14. Read. https://arxiv.org/html/2509.11106v1
- Maia Polo et al., "tinyBenchmarks", v2 2024-05-26. Read. https://arxiv.org/html/2402.14992v2
- Land and Bikel, "Auditing LLM Benchmarks with Item Response Theory", 2026-05-28. Abstract only. https://arxiv.org/abs/2605.30504
- Kwa et al. (METR), "Measuring AI Ability to Complete Long Software Tasks", v3. Read. https://arxiv.org/html/2503.14499v3
- METR, "Time Horizon 1.1", 2026-01-29. Read. https://metr.org/blog/2026-1-29-time-horizon-1-1/
- Sha and Zhao, "BenchScope", 2026-03-31. Read. https://arxiv.org/html/2603.29357v1
- Yang et al., "SWE-smith" (difficulty rater and diversity sections only), 2025-04. Read. https://arxiv.org/html/2504.21798v1
- SWE-Journey, 2026-10-08. Abstract only; coverage figures unverified. https://arxiv.org/abs/2610.11559
- EMNLP 2026 embedding-diversity taxonomy. Unverified (snippet). https://aclanthology.org/2026.emnlp-main.489.pdf
- X-Coder. Unverified (snippet). https://arxiv.org/pdf/2601.06953

### Contamination
- Liang et al., "The SWE-Bench Illusion", v4 2025-12-01. Read. https://arxiv.org/html/2506.12286v4
- Prathifkumar et al., "Does SWE-Bench-Verified Test Agent Ability or Model Memory?", 2025-12-11. Abstract only. https://arxiv.org/abs/2512.10218
- Luo et al., "Maintaining Benchmarks Against Increasingly Capable Agents", 2026-09-28. Abstract only. https://arxiv.org/abs/2609.34262

### Self-improving, adversarial and adaptive generation
- Zhao et al., "Absolute Zero", v3 2025-10-16. Read. https://arxiv.org/html/2505.03335v3
- Wei et al. (Meta FAIR and others), "Self-Play SWE-RL", 2025-12-21. Read. https://arxiv.org/html/2512.18552v1
- Zhang et al., "Darwin Gödel Machine", v3 2026-03-12. Read (main text; cost appendix and hacking appendix not read). https://arxiv.org/html/2505.22954v3
- The Register on DGM objective hacking, 2025-06-02. Snippet only. https://www.theregister.com/2025/06/02/self_improving_ai_cheat/
- Wang et al., "Huxley-Gödel Machine", v3 2025-10-29. Abstract only. https://arxiv.org/abs/2510.21614
- Novikov et al., "AlphaEvolve", 2025-06-16. Abstract only. https://arxiv.org/abs/2506.13131
- BenchEvolver, 2026-05-31. Read. https://arxiv.org/html/2606.01286v1
- Meng et al., "CalibForge", v2 2026-10-27. Read. https://arxiv.org/html/2608.06352v2
- SWE-ABS, 2026-02-28. Read. https://arxiv.org/html/2603.00520v1
- Wang et al. (UC Berkeley), "BenchJack", 2026-05-12. Read. https://arxiv.org/html/2605.12673
- Zhong et al., "Hardening Agent Benchmarks with Adversarial Hacker-Fixer Loops", 2026-06-08. Read. https://arxiv.org/html/2606.08960
- Zeng et al., "Scalable Weak-to-Strong Verifier Hardening for Agent Environments", 2026-10-11. Read. https://arxiv.org/html/2610.15924
- Zhong, Raghunathan, Carlini, "ImpossibleBench", 2025-10-23. Read. https://arxiv.org/html/2510.20270
- "The Verification Horizon", 2026-06-24. Abstract only (not cited for numbers). https://arxiv.org/abs/2606.26300
- Li et al., "AutoBencher", v2 2025-02-28. Read. https://arxiv.org/html/2407.08351v2
- Butt et al., "BenchAgents", v2 2025-10-07. Read. https://arxiv.org/html/2410.22584v2
- Faldor et al., "OMNI-EPIC", v3 2025-02-14. Read. https://arxiv.org/html/2405.15568v3
- Dennis et al., "PAIRED", 2020-12-03. Abstract only. https://arxiv.org/abs/2012.02096
- Zhu et al., "DyVal", 2023-09-29. Abstract only. https://arxiv.org/abs/2309.17167
- Kiela et al., "Dynabench", 2021-04-07. Abstract only. https://arxiv.org/abs/2104.14337
- SEBGen, 2026-09. Unverified (403). https://www.preprints.org/manuscript/202609.1250
- "Make Benchmarks Live Again" (SEB), ICML 2026. Unverified (snippet). https://icml.cc/virtual/2026/77935
- LHAW, 2026-02. Unverified (snippet). https://arxiv.org/html/2602.10525v1

### LLM judges
- Oliva et al., "SPICE", v5 2025-09-18. Read. https://arxiv.org/html/2507.09108v5
- Soumik, "Judging the Judges", v2 2026-06-24. Read. https://arxiv.org/html/2604.23178
- Shi et al., "Towards a Human-in-the-Loop Framework for Reliable Patch Evaluation Using an LLM-as-a-Judge", 2025-11-14. Abstract only. https://arxiv.org/abs/2511.10865

### Buyers and vendors
- Epoch AI, "State of RL environments" (18 interviews), 2026-01-12. Read. https://epoch.ai/gradient-updates/state-of-rl-envs
- Innodata, Agentic AI Evaluation page, accessed 2026-11-19. Read. https://innodata.com/agentic-evaluation-and-observability/
- Innodata, AI Cyber Training Suite press release, 2026-08-04. Read. https://www.financialcontent.com/article/accwirecq-2026-8-4-innodata-releases-the-first-stage-of-its-ai-cyber-training-suite-to-enable-ai-coding-agents-to-write-and-repair-secure-code
- Mercor, "Introducing APEX-SWE", 2026-03-24. Read. https://www.mercor.com/blog/introducing-apex-swe/
- Mercor, APEX methodology page, accessed 2026-11-19. Read. https://www.mercor.com/apex/methodology/
- Surge AI, coding model evaluation post, 2025-10-08 (page also shows 2026-10-21). Read. https://www.surgehq.ai/blog/sonnet-4-5-coding-model-evaluation
- Stanford HAI policy brief on BetterBench. Unverified (snippet). https://hai.stanford.edu/policy/what-makes-a-good-ai-benchmark

### Not found
- A Scale AI public response to the July 2026 SWE-bench Pro audit.
- Any public Innodata description of how it generates general (non-security) SWE evaluation tasks.
- Any paper that measures contamination on synthetic SWE tasks directly.
- Any standard, widely adopted diversity metric for SWE task sets.
- Per-task cost of CalibForge or BenchEvolver generation.
- The number of tasks Terminal-Bench 2.0's own exploit agent found exploitable.
