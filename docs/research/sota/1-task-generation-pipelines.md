# SOTA survey 1: end-to-end automated SWE task-generation pipelines

> Researched 2026-11-19. Scope: systems that turn repositories into SWE-bench-style task packages
> (instruction + reference patch + tests + executable environment). Goes beyond
> [RELATED_WORK.md](../../RELATED_WORK.md) and [SWE_BENCH.md](../../SWE_BENCH.md), which already cover
> SWE-smith, SWE-rebench (v1), SWE-Gym and R2E-Gym.
>
> **How to read the evidence**
> - Every claim carries a source link. Numbers were extracted from the arXiv HTML / README by an automated
>   reader. For long papers only the first ~100k characters were read, so appendix-only details may be missing.
>   Re-check any number against the source before it goes into the deck.
> - **(derived)** = I computed it from numbers in the source; the source does not state it.
> - **[unverified]** = seen only in a search snippet or a secondary summary, not in the primary source.
> - **not found** = looked for it, the source does not say.

---

## (a) SOTA in 10 lines

1. **The field has split into three families.** (i) *Mine* real PRs and automate the environment (SWE-rebench V2, SWE-Universe, Scale-SWE, OpenSWE, SWE-Factory, SWE-gen). (ii) *Synthesize* bugs inside a working environment (SWE-smith, SWE-at-Scale, BugPilot, self-play SWE-RL). (iii) *Mask* existing tested code and ask the agent to re-implement it, which is how nearly all "feature" tasks are made (SWE-Flow, FeatureBench, SWE-Nexus, SWE-Hub).
2. **Scale record:** SWE-Universe, 807,693 environments from 52,960 repos, built by a custom-trained agent ([arXiv 2602.02361](https://arxiv.org/html/2602.02361v1), Feb 2026). No code or data release is stated. The largest *open* sets are Scale-SWE (100k, Python) and SWE-rebench V2 (32k issue-linked + 120k PR-derived, 20 languages).
3. **Yield from mined PRs is low and depends on the stage you count.** End-to-end it is roughly 2–8% of filtered candidates (SWE-Next 2.2%, SWE-rebench V2 7.1%, OpenSWE 7.9% derived, SWE-Bench++ 8.1%). The outlier is SWE-Universe at 75.9% "non-hacked" build success, using a proprietary model and a per-PR verifier script.
4. **Yield for synthesis inside a fixed environment is much higher:** SWE-smith 50.1% overall, SWE-at-Scale+ 94.0% "usability", Change2Task 79.6% of eligible PRs.
5. **Cheapest reported cost:** about 2.3 cents per SWE-smith candidate and about 5 cents per SWE-Factory instance attempt. The most expensive disclosed: OpenSWE at $19.66 per environment. Most 2026 papers do not report cost at all.
6. **Environment setup is "mostly working", not solved.** Agents' own papers report 60–78% build success, but the strict independent benchmark (Multi-Docker-Eval, fail-to-pass metric) tops out near 40%.
7. **Validation SOTA is still the gold-patch state check** (tests fail before, pass after, no regressions), plus reruns for flakiness and an LLM judge for issue clarity. Newer additions: verifier "hacking detection" (SWE-Universe), inverse mutation testing (self-play SWE-RL), pass/fail/pass on three states (Change2Task), and solver-judge-repairer loops (Longtail-SWE, Nov 2026).
8. **Human-judged validity is rarely reported.** Best found for a fully automated pipeline: 94/100 in Scale-SWE's own audit. Meanwhile OpenAI audited the two human-verified benchmarks and found them badly flawed: it dropped SWE-bench Verified (Feb 2026) and then retracted its recommendation of SWE-bench Pro (~30% broken, Jul 2026). The dominant defects are test/spec mismatches, which a state matrix cannot see.
9. **Trend for late 2026: close the loop with a solver.** TaskPilot (FrogNano, Sep 2026) generates issue + gold patch + hidden tests and keeps only tasks at the current policy's "learnability frontier"; Longtail-SWE repairs tasks using solver trajectories; SWE-gen classifies agent trials into good/bad success/failure.
10. **Gap for us:** nobody reports yield, cost or human-judged validity for *forward-generated* feature tasks (invent a new feature on an existing repo, implement it, write hidden tests). The one system that does it (TaskPilot) is for RL training, has no released code, and gives no validity numbers. Backward "feature removal" is no longer novel.

---

## (b) Timeline: from mining PRs to synthetic generation

| Date | System | What changed | Source |
|---|---|---|---|
| Oct 2023 | SWE-bench | Mine issue+PR pairs from 12 Python repos; environments built by hand | [arXiv 2310.06770](https://arxiv.org/abs/2310.06770) |
| Aug 2024 | SWE-bench Verified | Human filtering of 1,699 samples down to 500 | [OpenAI](https://openai.com/index/introducing-swe-bench-verified/) (via [SWE_BENCH.md](../../SWE_BENCH.md)) |
| Mar 2025 | SetUpAgent (SWEE-/SWA-Bench) | First LLM agent for historically accurate dependency setup; 885 instances / 366 repos | [arXiv 2503.07701](https://arxiv.org/abs/2503.07701) |
| Apr 2025 | Multi-SWE-bench | 7 languages; 1,632 instances kept from 2,456 candidates by 68 annotators; pipeline open-sourced | [arXiv 2504.02605](https://arxiv.org/abs/2504.02605) |
| Apr 2025 | SWE-Synth | Agent-simulated bug synthesis with repair trajectories | [arXiv 2504.14757](https://arxiv.org/abs/2504.14757) |
| Apr 2025 | SWE-smith | Bug injection inside one image per repo; 50k tasks for $1,360 | [arXiv 2504.21798](https://arxiv.org/html/2504.21798v2) |
| May 2025 | SWE-rebench (v1) | Fully automated mining with LLM install recipes; rolling decontaminated leaderboard | [arXiv 2505.20411](https://arxiv.org/abs/2505.20411) |
| May 2025 | SWE-bench-Live + RepoLaunch | Live benchmark, planned monthly updates; agentic setup | [arXiv 2505.23419](https://arxiv.org/html/2505.23419v2) |
| Jun 2025 | SWE-Flow | First test-driven *feature/incremental development* synthesis via runtime dependency graph | [arXiv 2506.09003](https://arxiv.org/html/2506.09003v2) |
| Jun 2025 | SWE-Factory | Multi-agent environment builder with memory pool; exit-code grading | [arXiv 2506.10954](https://arxiv.org/abs/2506.10954) |
| Sep 2025 | SWE-Mirror | Transplant real issues into repos that already have environments; 60,671 tasks | [arXiv 2509.08724](https://arxiv.org/abs/2509.08724) |
| Sep 2025 | SWE-bench Pro | Human-augmented, long-horizon, copyleft + commercial repos; 1,865 tasks | [arXiv 2509.16941](https://arxiv.org/html/2509.16941v2) |
| Oct 2025 | BugPilot | Bugs as side effects of an agent *adding a feature* (FeatAdd) | [arXiv 2510.19898](https://arxiv.org/html/2510.19898v2) |
| Dec 2025 | Multi-Docker-Eval | Independent benchmark for environment-building agents | [arXiv 2512.06915](https://arxiv.org/html/2512.06915v2) |
| Dec 2025 | SWE-Playground | Whole projects and tasks generated from scratch, no GitHub source | [arXiv 2512.12216](https://arxiv.org/html/2512.12216) |
| Dec 2025 | SWE-Bench++ | 11 languages; explicit handling of feature requests (tests that cannot build before the patch) | [arXiv 2512.17419](https://arxiv.org/html/2512.17419v1) |
| Dec 2025 | Self-play SWE-RL (SSR) | One policy injects and solves bugs; no issues or tests needed up front | [arXiv 2512.18552](https://arxiv.org/html/2512.18552v1) |
| Dec 2025 | SWE-gen | Open tool: merged PR in, validated Harbor task out (repo created 2025-12-25) | [GitHub](https://github.com/abundant-ai/SWE-gen) |
| Jan 2026 | SWE-smith JavaScript | First non-Python SWE-smith; 17% validation rate | [swebench.com blog, 2026-01-13](https://www.swebench.com/post-260113-swesmith-javascript.html) |
| Feb 2026 | SWE-Universe | 807,693 environments; custom-trained build agent; hacking detection | [arXiv 2602.02361](https://arxiv.org/html/2602.02361v1) |
| Feb 2026 | Scale-SWE | 100k Python tasks; agents write the F2P tests when the PR has none | [arXiv 2602.09892](https://arxiv.org/html/2602.09892v4) |
| Feb 2026 | FeatureBench | Feature-level tasks spanning multiple PRs, by test-driven masking | [arXiv 2602.10975](https://arxiv.org/html/2602.10975v1) |
| 23 Feb 2026 | OpenAI stops reporting SWE-bench Verified | 59.4% of 138 audited hard problems have flawed tests or descriptions | [OpenAI](https://openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/) |
| Feb 2026 | SWE-rebench V2 | Language-agnostic mining, 20 languages | [arXiv 2602.23866](https://arxiv.org/html/2602.23866v1) |
| Feb 2026 | SWE-Hub | "Data factory" covering bug-fix, cross-module regressions, and build-a-repo tasks | [arXiv 2603.00575](https://arxiv.org/html/2603.00575v1) |
| Mar 2026 | RepoLaunch (standalone paper) | Any language, Linux + Windows | [arXiv 2603.05026](https://arxiv.org/html/2603.05026v1) |
| Mar 2026 | daVinci-Env / OpenSWE | 45,320 environments, full cost disclosure ($891K) | [arXiv 2603.13023](https://arxiv.org/html/2603.13023) |
| Mar 2026 | SWE-Next | "Repo-quarter" environment reuse; 2,308 self-verifying tasks in 30 h | [arXiv 2603.20691](https://arxiv.org/html/2603.20691v1) |
| Jun 2026 | DeNovoSWE | 4,818 document-to-repository tasks, built without human annotation | [arXiv 2606.10728](https://arxiv.org/abs/2606.10728) |
| 8 Jul 2026 | OpenAI retracts SWE-bench Pro recommendation | ~30% of Pro tasks estimated broken | [OpenAI](https://openai.com/index/separating-signal-from-noise-coding-evaluations) |
| Jul 2026 | Change2Task | Undo a merged PR on *today's* code; five task families incl. feature addition | [arXiv 2607.28591](https://arxiv.org/abs/2607.28591) |
| Sep 2026 | FrogNano / TaskPilot | Online synthesis of issue + gold patch + hidden tests, tuned to the solver's frontier | [arXiv 2609.07925](https://arxiv.org/html/2609.07925) |
| Sep 2026 | EnvPilot | Experience-augmented setup agent, 75% on AES-Bench | [arXiv 2609.07357](https://arxiv.org/html/2609.07357) |
| Oct 2026 | SWE-Nexus | Composable implementation tasks from test execution, 6 languages | [arXiv 2610.20038](https://arxiv.org/abs/2610.20038) |
| Oct 2026 | SWE-at-Scale | Model fine-tuned on reversed real fixes to generate realistic bugs | [arXiv 2610.21359](https://arxiv.org/abs/2610.21359) |
| 30 Oct 2026 | FeatureBench "Universal Coding Data Factory" | Open `fb discover / build / generate` pipeline | [GitHub README](https://github.com/LiberCoders/FeatureBench) |
| Nov 2026 | Longtail-SWE | Solver-judge-repairer loop that fixes tests and descriptions instead of discarding tasks | [arXiv 2611.10304](https://arxiv.org/abs/2611.10304) |

**The arc in five moves**

1. **2023–2024, mine and hand-build.** Real PRs, manual environments, then human filtering (Verified).
2. **Early 2025, automate the environment.** SetUpAgent, SWE-rebench, RepoLaunch and SWE-Factory replace the manual step with an LLM agent plus a refine-from-logs loop.
3. **2025, synthesize inside a working environment.** SWE-smith, SWE-Synth, SWE-Mirror and BugPilot avoid the per-commit environment problem by building one image per repo and creating many tasks in it. SWE-Mirror's abstract gives the motivation: existing automated environment setup has low success rates and high overhead (paraphrased from [arXiv 2509.08724](https://arxiv.org/abs/2509.08724)).
4. **Early 2026, industrial scale.** Labs train models on 10^5–10^6 mined environments (SWE-Universe, Scale-SWE, OpenSWE, SWE-rebench V2). SWE-Universe says prior industrial efforts reached only 10^4–10^5 instances with undisclosed details ([search summary of arXiv 2602.02361](https://arxiv.org/abs/2602.02361), [unverified] wording).
5. **Late 2025–2026, beyond bug fixing and closing the loop.** Test-driven masking for feature tasks (SWE-Flow, FeatureBench, SWE-Nexus), reuse of modern environments (Change2Task), solver-in-the-loop calibration and repair (SSR, TaskPilot, Longtail-SWE). In parallel, audits show that even human-verified benchmarks are noisy (OpenAI, Feb and Jul 2026).

---

## (c) Comparison table

Abbreviations: F2P = fail-to-pass, P2P = pass-to-pass, env = environment. "Last push" is GitHub `pushed_at`, read on 2026-11-19.

### C1. Mining real PRs (automated environment setup)

| System | Date | Org | How tasks are generated | How validated | Scale | Yield / validity | Cost per task | Languages | Code + license |
|---|---|---|---|---|---|---|---|---|---|
| **SWE-rebench V2** | Feb 2026 (ICML 2026) | Nebius | Mine PRs; setup inferred once per repo by mini-SWE-agent + Qwen3-Coder-480B; LLM-generated log parsers; synthetic statements for PRs without issues | ≥1 F2P after applying test patch then solution; three LLM judges must all rate the issue adequate | 32,079 issue-linked tasks, 3,617 repos; 120k+ PR-derived | 583,809 filtered PRs → 41,349 with F2P (7.1%) → 32,079; ~20% of repos set up in one attempt; setup pass@10 62.7% | not stated | 20 | [repo](https://github.com/SWE-rebench/SWE-rebench-V2) MIT, last push 2026-11-17 (prompts, image builders, eval, Harbor converter; mining code not confirmed). Source: [arXiv 2602.23866](https://arxiv.org/html/2602.23866v1) |
| **SWE-Universe** | Feb 2026 | Qwen team (affiliation line not captured) | Per-PR build agent (mini-SWE-agent scaffold, custom Qwen-Next-80A3 model) writes an `evaluation.sh` verifier and iterates | Verifier exits non-zero on buggy state, zero on fixed state; in-loop LLM "hacking detector" rejects e.g. grep-based verifiers | 807,693 envs, 52,960 repos | 75.9% non-hacked success on ~1M candidate PRs; 78.44% on a 320-PR benchmark; quality judge 78.72% accurate vs human labels | not stated | Python, JS/TS, Go, Java, Rust, C/C++, C#, others | release not stated. Source: [arXiv 2602.02361](https://arxiv.org/html/2602.02361v1) |
| **Scale-SWE** | Feb 2026 | Renmin Univ., ByteDance BandAI, AweAI | Three agents: environment builder, unit-test creator (writes F2P tests when the PR has none), problem-statement writer | P2P and F2P pass on gold; F2P fail on buggy state; fixed test order; git-history sanitised | 100k tasks, 5.2k repos, from 6M PRs | **94/100 valid** in an audit by 4 PhD students; yield ≈1.7% of 6M PRs (derived) | not stated | Python | [repo](https://github.com/AweAI-Team/ScaleSWE) CC BY 4.0, data only, last push 2026-07-21. Source: [arXiv 2602.09892](https://arxiv.org/html/2602.09892v4) |
| **daVinci-Env / OpenSWE** | Mar 2026 | GAIR ([unverified] affiliation, from search summary) | Four agents: repo exploration, Dockerfile, eval script, test analysis; DeepSeek-V3.2; 64-node cluster | Tests fail with test-only patch, pass with full fix; agent checks passing runs are genuine (no hard-coded exit codes); difficulty filter keeps tasks solved 1–2 times out of 4 | 45,320 envs, 12.8k repos | 45,320 / 572,114 PRs = 7.9% (derived) | **$19.66 per env** ($891K total, $865K of it GPU) | Python | [repo](https://github.com/GAIR-NLP/OpenSWE) AGPL-3.0, last push 2026-11-04. Source: [arXiv 2603.13023](https://arxiv.org/html/2603.13023) |
| **SWE-Factory** | Jun 2025 (FSE 2026) | DeepSoftwareAnalytics | SWE-Builder: 4 agents (explorer, env manager, test manager, test analyst), memory pool of validated setups, max 5 iterations | Exit-code grading; automated F2P check; manual inspection recommended for error-to-pass cases | 2,809 Python training tasks; 671-issue benchmark | **50.2% valid** (337/671, GPT-4.1 mini); 42.0% DeepSeek-V3; exit-code F2P validation F1 0.99 vs manual labels | **$0.047 per instance attempt** (GPT-4.1 mini); $0.037 (DeepSeek-V3) | Python, Java, JS, TS | [repo](https://github.com/DeepSoftwareAnalytics/swe-factory) AGPL-3.0 for non-commercial use + separate commercial licence, last push 2026-05-12. Source: [arXiv 2506.10954](https://arxiv.org/html/2506.10954v3) |
| **SWE-bench-Live / RepoLaunch** | May 2025 / Mar 2026 | Microsoft | RepoLaunch: preparation, setup (bash + web search), verify, organize agents; emits rebuild/test commands and a log parser | F2P ≥1, P2P checked, repeated runs must agree; LLM check of task descriptions | Live: 1,319 tasks / 93 repos; MultiLang 413 / 234 repos; Windows 507 | Build success 60–77% by language (Table 1); validation retain 18.7% (Python) to 62.6% (Go) | not stated ("costs a lot of tokens") | Python, C/C++, C#, Java, JS/TS, Go, Rust; Linux + Windows | [RepoLaunch](https://github.com/microsoft/RepoLaunch) MIT, last push 2026-11-03; [SWE-bench-Live](https://github.com/microsoft/SWE-bench-Live) MIT, last push 2026-11-08. Sources: [arXiv 2505.23419](https://arxiv.org/html/2505.23419v2), [arXiv 2603.05026](https://arxiv.org/html/2603.05026v1) |
| **SWE-Bench++** | Dec 2025 | Turing | Template-guided Dockerfile synthesis (LLM fills dynamic parts, 5 build retries); regex then LLM log parsers | Three states (Base, Before, After); 3 builds + 3 test runs; LLM judge; then human verification of a subset. If "Before" cannot build, new tests passing in "After" count as F2P (feature case) | 11,133 tasks, 3,971 repos | 137,048 PRs → 28,513 dockerized (20.8%) → 11,133 (8.1%); 30.7% of tasks are features | not stated (~67 min per instance) | 11 | code URL not found; [project page](https://research.turing.com/swebench). Source: [arXiv 2512.17419](https://arxiv.org/html/2512.17419v1) |
| **SWE-Next** | Mar 2026 | Univ. of Waterloo and others | Run fixed test command on base and merged commits; one environment per repo-quarter; LLM-written statement | ≥1 test goes non-pass → pass, no previously passing test fails | 2,308 tasks, 311 repos | 2.2% of 102,582 commit pairs; 74.5% of pairs showed no test change | not stated (30 h, 639 GB) | Python | [repo](https://github.com/TIGER-AI-Lab/SWE-Next) Apache-2.0, last push 2026-05-28. Source: [arXiv 2603.20691](https://arxiv.org/html/2603.20691v1) |
| **SWE-gen** | Dec 2025 (blog Jan 2026) | Abundant AI | Reverse a merged PR to recreate the buggy state; Claude Code fills a Dockerfile + `test.sh` skeleton and iterates | Harbor NOP agent must get reward 0, Oracle must get 1; optional `analyze` runs agent trials and labels them GOOD/BAD SUCCESS/FAILURE | 1,000-task sets for JS/TS and Java; Rust, Go, C++ sets | not found (blog returned HTTP 403) | not found | any | [repo](https://github.com/abundant-ai/SWE-gen) Apache-2.0, last push 2026-07-13 |
| **Change2Task** | Jul 2026 (v3 16 Nov 2026) | Microsoft Research | Undo a merged PR on a healthy *modern* revision: L1 patch reversal, L2 code mapping, L3 agent reconstruction (≤4 attempts) | Target tests pass on healthy base, fail on task state, pass on restored state; regression tests pass in all three; repeated runs; two AI judges + manual adjudication | 900 public tasks (500 bug fix, 100 each feature addition, test generation, API migration, security repair); 1,000 on 11 private repos | **79.6%** of 1,130 eligible PRs; 80.5% vs 62.3% for SWE-smith PR Mirror on the same 621 candidates; both judges accept 92.7% | ~$1.90 per task (derived from $1,710 / 900) | Python, Java | [branch](https://github.com/microsoft/RepoLaunch/tree/change2task) MIT. Source: [arXiv 2607.28591](https://arxiv.org/html/2607.28591) |

### C2. Synthetic bug generation inside a fixed environment

| System | Date | Org | How tasks are generated | How validated | Scale | Yield / validity | Cost per task | Languages | Code + license |
|---|---|---|---|---|---|---|---|---|---|
| **SWE-smith** | Apr 2025 (NeurIPS 2025) | SWE-bench team | LM Modify, LM Rewrite, procedural AST mutation, Combine, PR Mirror | Bug must break ≥1 passing test; 2-minute test cap | 50,137 tasks, 128 repos | 50.1% overall (Combine 96.9%, LM Modify 56.0%, Procedural 40.2%, LM Rewrite 35.0%, PR Mirror 33.8%); JavaScript 17% | **2.32 cents per candidate**; $1,360 total; 2.54 cents per issue text | Python; JS added Jan 2026; more on HF | [repo](https://github.com/SWE-bench/SWE-smith) MIT, last push 2026-11-16. Sources: [arXiv 2504.21798](https://arxiv.org/html/2504.21798v2), [JS blog](https://www.swebench.com/post-260113-swesmith-javascript.html) |
| **SWE-Mirror** | Sep 2025 | ByteDance (inferred from author emails) | Abstract a real issue, then a test agent and a mirror agent re-create it in a different repo that already has an environment | Full suite under three states ([unverified], from secondary overview) | 60,671 tasks, 40 repos | not found | not found | Python, Rust, Go, JS ([unverified]) | not found. Source: [arXiv 2509.08724 abstract](https://arxiv.org/abs/2509.08724); details from [alphaXiv overview](https://www.alphaxiv.org/overview/2509.08724) [unverified] |
| **BugPilot** | Oct 2025 (ICLR 2026) | Microsoft Research, UNC | FeatAdd: SWE-agent + Claude Sonnet 4 invents and implements a feature; if existing tests break, that regression becomes a bug task | Existing tests fail after the change | FeatAdd 785 tasks (of 1,000-task comparison sets) | yield not stated; Claude Sonnet 4 solves 41.4% of FeatAdd vs 65.9% of SWE-smith | not stated (~2.29M tokens per instance, per [SWE-at-Scale A.2](https://arxiv.org/html/2610.21359)) | Python | release not confirmed ([debug-gym page](https://microsoft.github.io/debug-gym/)). Source: [arXiv 2510.19898](https://arxiv.org/html/2510.19898v2) |
| **SWE-at-Scale** | Oct 2026 | Shanghai Jiao Tong Univ. and others | Fine-tune Qwen3.5-9B on 13,407 reversed real fixes to emit bug-inducing diffs; "+" variant plans a bug pattern in natural language first | Patch applies, ≥1 pass-to-fail test, non-trivial change | not stated | **Usability 94.0%** ("+" variant), 72.6% base; human preference rate 61.2% vs real issues (3 engineers) | ~17.45k tokens per instance | Python | [repo](https://github.com/cslsolow/SWE-at-scale) no licence detected, last push 2026-10-16. Source: [arXiv 2610.21359](https://arxiv.org/html/2610.21359) |
| **Self-play SWE-RL (SSR)** | Dec 2025 (ICML 2026) | Meta FAIR, Meta TBD Lab, UIUC, CMU | One policy plays bug-injector and bug-solver; best strategy is removal + git-history reversion; failed fixes become "higher-order" bugs | 7 consistency checks incl. **inverse mutation testing** (reverting each buggy file alone must flip ≥1 failing test) | not stated | valid rate not stated | not stated | not stated | not found. Source: [arXiv 2512.18552](https://arxiv.org/html/2512.18552v1) |

### C3. Feature, implementation and from-scratch tasks

| System | Date | Org | How tasks are generated | How validated | Scale | Yield / validity | Cost per task | Languages | Code + license |
|---|---|---|---|---|---|---|---|---|---|
| **SWE-Flow** | Jun 2025 (ICML 2025) | Alibaba Qwen and partners ([unverified] affiliation) | Trace unit tests into a runtime dependency graph; build a development schedule; remove the functions each step needs; LLM writes the spec from the tests | Only tests passing in the installed environment are kept; solution = diff back to the original. Which tests must fail before: not stated | 16,061 train + 2,020 test | 74/150 projects (49%) usable | not stated | Python | [repo](https://github.com/Hambaobao/SWE-Flow) MIT, last push 2025-06-29. Source: [arXiv 2506.09003](https://arxiv.org/html/2506.09003v2) |
| **FeatureBench** | Feb 2026 (ICLR 2026) | CASIA, Huawei | Pick F2P/P2P test files, trace them, LLM separates top-level tested objects from helpers, BFS removes code not exercised by P2P tests (3,000–5,000 line cap); prompt includes interface signatures | Masked repo passes all P2P and fails F2P; re-applying the patch passes everything | 200 tasks, 3,825 envs, 24 repos | funnel not stated; env setup manual (~3 min per repo) in v1; classifier precision 81.03% | not stated | Python | [repo](https://github.com/LiberCoders/FeatureBench) MIT, last push 2026-10-30; factory added 2026-10-30. Source: [arXiv 2602.10975](https://arxiv.org/html/2602.10975v1) |
| **SWE-Nexus** | Oct 2026 | NUS, Shanghai AI Lab, Tsinghua | Selector agent picks test files; trace agent maps tests to production functions; bodies are stubbed; compatible tasks are *composed* (2–9 test files); query agent writes problem statement + requirements | All scoring points pass on original repo and ≥1 fails on masked repo; re-checked after composition; literal-leakage checks | 600 tasks (116 atomic, 484 composite), 105 repos | funnel not stated; human validation not stated | not stated | Go, Python, JS, TS, Java, Kotlin | not found. Source: [arXiv 2610.20038](https://arxiv.org/html/2610.20038) |
| **SWE-Hub** | Feb 2026 | Baidu Qianfan | Four parts: Env Agent, SWE-Scale (SWE-smith-style bugs via tree-sitter), Bug Agent (cross-module regressions + symptom-style issues with anti-leak filter), SWE-Architect (hollow out a coverage-defined scope, generate a requirements doc) | Non-empty pass-to-fail set; hidden tests for build-a-repo | not stated | not stated | not stated | 9+ claimed for env agent | release not stated. Source: [arXiv 2603.00575](https://arxiv.org/html/2603.00575v1) |
| **TaskPilot (in FrogNano)** | Sep 2026 | Microsoft Research Montréal | From a real repo snapshot, a model **jointly generates problem statement, gold patch and hidden F2P tests**; covers bug fix, feature request, refactor, migration, performance. Candidates outside the solver's target solve-rate band are refined or dropped | F2P fail on snapshot and pass with gold patch; existing P2P suite stable | ~1,500 environments (~300 tasks per iteration) | not stated | not stated | Python-heavy | release not stated. Source: [arXiv 2609.07925](https://arxiv.org/html/2609.07925) |
| **SWE-Playground** | Dec 2025 | CMU, Tsinghua | LLM proposes a project, decomposes it into PR-sized tasks, scaffolds stubs, writes tests, then implements; bug-fix, test-writing and library-from-scratch variants derived | Unit tests as reward; original tests swapped back in after implementation to limit reward hacking | 28 projects, 704 trajectories | not stated | not stated | Python | [repo](https://github.com/neulab/SWE-Playground) MIT, last push 2026-01-11. Source: [arXiv 2512.12216](https://arxiv.org/html/2512.12216) |
| **DeNovoSWE** | Jun 2026 | AweAI / Renmin Univ. ([unverified] affiliation) | Sandboxed agentic workflow builds document-to-repository tasks; divide-and-conquer with critic-and-repair | not read in detail | 4,818 tasks | not found | not found | not found | [unverified] repo. Source: [arXiv 2606.10728 abstract](https://arxiv.org/abs/2606.10728) |

### C4. Human-verified reference points (not automated, for calibration)

| System | Date | Org | Construction | Scale | What audits found | Source |
|---|---|---|---|---|---|---|
| **SWE-bench Verified** | Aug 2024 | OpenAI + SWE-bench | 93 developers filtered 1,699 → 500 | 500 | OpenAI (23 Feb 2026): of 138 hard problems audited, 59.4% had material test or description flaws (35.5% narrow tests, 18.8% wide tests); all frontier models tested showed contamination | [OpenAI](https://openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/) |
| **Multi-SWE-bench** | Apr 2025 | ByteDance Seed ([unverified] affiliation) | 68 annotators kept 1,632 of 2,456 candidates (66% retained, derived) | 1,632 (a NeurIPS version reportedly lists 2,132, [unverified]) | not found | [arXiv 2504.02605](https://arxiv.org/abs/2504.02605) |
| **SWE-bench Pro** | Sep 2025 | Scale AI | Engineers build environments by hand; humans rewrite problem statements, add requirements and interface sections, and vet each F2P test | 1,865 (731 public, 858 held-out, 276 commercial), 41 repos; avg patch 107.4 lines, 4.1 files | OpenAI (8 Jul 2026): ~30% broken (pipeline flagged 27.4%, human annotation 34.1%). Epoch (1 Sep 2026) rates it "Flawed" and lists a 100-task audit finding issues in 83 | [arXiv 2509.16941](https://arxiv.org/html/2509.16941v2), [OpenAI](https://openai.com/index/separating-signal-from-noise-coding-evaluations), [Epoch](https://epoch.ai/benchmarks/swe-bench-pro/review) |
| **Longtail-SWE** | Nov 2026 | Nebius (SWE-rebench org) | Automated solver-judge-repairer loop revises tests and descriptions | 202 hard + 269 easy, 13 long-tail languages | n/a (new) | [arXiv 2611.10304](https://arxiv.org/abs/2611.10304), [repo](https://github.com/SWE-rebench/LongTail-SWE) MIT + CC BY 4.0 |

---

## (d) Best reported numbers today

Read these as "best reported by the authors themselves". No two papers use the same denominator.

### 1. Yield (% of candidates that validate)

| Setting | Best number | Runner-up / context | Source |
|---|---|---|---|
| Mined PRs, per-PR agent build | **75.9%** non-hacked success on ~1M candidate PRs (SWE-Universe, proprietary model) | 78.44% on a 320-PR benchmark; Claude Opus 4.5 77.81%, Qwen3-Coder-480B 48.75% on the same benchmark | [arXiv 2602.02361](https://arxiv.org/html/2602.02361v1) |
| Mined PRs, open models and code | **50.2%** (SWE-Factory, GPT-4.1 mini, 671 issues from 12 well-known repos) | An earlier version reported 33.5% with Gemini-2.5-flash ([unverified], search snippet) | [arXiv 2506.10954](https://arxiv.org/html/2506.10954v3) |
| Mined PRs, end-to-end funnel in the wild | **7–8%** of filtered candidates: SWE-rebench V2 7.1%, OpenSWE 7.9% (derived), SWE-Bench++ 8.1% | SWE-Next 2.2%; SWE-rebench V2 is ~0.11% of raw PRs (derived) | [2602.23866](https://arxiv.org/html/2602.23866v1), [2603.13023](https://arxiv.org/html/2603.13023), [2512.17419](https://arxiv.org/html/2512.17419v1), [2603.20691](https://arxiv.org/html/2603.20691v1) |
| PR undone on modern code | **79.6%** of 1,130 construction-eligible PRs (Change2Task) | SWE-smith PR Mirror 62.3% on the same 621 bug-fix candidates. SWE-smith's own paper reports 33.8% for PR Mirror on its own pool | [arXiv 2607.28591](https://arxiv.org/html/2607.28591), [arXiv 2504.21798](https://arxiv.org/html/2504.21798v2) |
| Synthetic bugs | **94.0%** usability (SWE-at-Scale+, up to 5 attempts per file) | SWE-smith Combine 96.9% (merges already-valid bugs), SWE-smith overall 50.1%, SWE-smith JavaScript 17% | [arXiv 2610.21359](https://arxiv.org/html/2610.21359), [arXiv 2504.21798](https://arxiv.org/html/2504.21798v2), [JS blog](https://www.swebench.com/post-260113-swesmith-javascript.html) |
| Feature tasks (masking or forward) | **not found.** FeatureBench, SWE-Nexus, SWE-Flow and TaskPilot report no per-candidate yield | SWE-Flow: 74 of 150 projects usable | [2602.10975](https://arxiv.org/html/2602.10975v1), [2610.20038](https://arxiv.org/html/2610.20038), [2506.09003](https://arxiv.org/html/2506.09003v2), [2609.07925](https://arxiv.org/html/2609.07925) |

### 2. Human-judged validity rate

| What was judged | Number | Source |
|---|---|---|
| Fully automated pipeline, random sample judged by humans | **94 of 100 valid** (Scale-SWE; four senior PhD students, authors' own audit) | [arXiv 2602.09892](https://arxiv.org/html/2602.09892v4) |
| Automated F2P validation vs manual labels | F1 **0.99** (SWE-Factory v3 abstract). Full text: precision 100%, recall 98.3% over 1,201 instances. An earlier version reported precision 0.92 / recall 1.00 ([unverified], search snippet) | [arXiv 2506.10954](https://arxiv.org/abs/2506.10954) |
| AI judges + manual adjudication | Two model judges directly accept 92.7% of the final Change2Task corpus; two engineers agree with each other on 84.0% of 150 labels (κ = 0.713) | [arXiv 2607.28591](https://arxiv.org/html/2607.28591) |
| LLM quality judge accuracy vs human labels | 78.72% (SWE-Universe). SWE-rebench V2's best-F1 prompt: accuracy 0.69, F1 0.50; its high-precision setting: precision 0.83, recall 0.10 | [2602.02361](https://arxiv.org/html/2602.02361v1), [2602.23866](https://arxiv.org/html/2602.23866v1) |
| Realism of synthetic issues | Human preference rate 61.2% in pairwise comparison with SWE-bench Verified issues (SWE-at-Scale+) | [arXiv 2610.21359](https://arxiv.org/html/2610.21359) |
| Human-verified benchmarks, re-audited | SWE-bench Pro: ~30% broken. SWE-bench Verified: 59.4% of the audited hard subset flawed | [OpenAI Jul 2026](https://openai.com/index/separating-signal-from-noise-coding-evaluations), [OpenAI Feb 2026](https://openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/) |
| Human retention rate when filtering mined candidates | Multi-SWE-bench kept 66% (derived); Verified kept ~29% (500 of 1,699) | [arXiv 2504.02605](https://arxiv.org/abs/2504.02605), [SWE_BENCH.md](../../SWE_BENCH.md) |
| Synthetic feature tasks | **not found.** FeatureBench had one engineer revise prompts on 30 Lite tasks; no validity rate | [arXiv 2602.10975](https://arxiv.org/html/2602.10975v1) |

Take-away: an honest "human-judged validity" figure for a fully automated pipeline exists in exactly one paper found (n = 100).

### 3. Cost per valid task

| System | Reported | Per *valid* task | Source |
|---|---|---|---|
| SWE-smith | 2.32 cents per candidate on average; procedural and Combine cost 0; total $1,360 for 50,137 tasks | ~2.7 cents (derived), plus 2.54 cents per issue text | [arXiv 2504.21798](https://arxiv.org/html/2504.21798v2) |
| SWE-Factory | $0.047 per instance attempt (GPT-4.1 mini), $0.037 (DeepSeek-V3), 23–30 min each | ~$0.09 (derived: 0.047 / 0.502) | [arXiv 2506.10954](https://arxiv.org/html/2506.10954v3) |
| EnvPilot (setup only) | $0.063 per setup task (DeepSeek-V3) | n/a | [arXiv 2609.07357](https://arxiv.org/html/2609.07357) |
| Change2Task | $1,710 for 900 tasks with shared bases ($1,917 with separate environments) | ~$1.90 (derived) | [arXiv 2607.28591](https://arxiv.org/html/2607.28591) |
| OpenSWE | $891K for 45,320 environments, self-hosted GPUs | $19.66 (stated) | [arXiv 2603.13023](https://arxiv.org/html/2603.13023) |
| SWE-at-Scale | ~17.45k tokens per instance (vs ~2.29M for BugPilot FeatAdd) | not stated in dollars | [arXiv 2610.21359](https://arxiv.org/html/2610.21359) |
| SWE-Universe, SWE-rebench V2, Scale-SWE, SWE-Bench++, FeatureBench, SWE-Nexus, TaskPilot, SSR | **not stated** | | see table (c) |

Take-away: the cheapest tasks are procedural bugs. No feature-task pipeline reports a dollar cost, and the only token figure for a feature-driven method (FeatAdd) is two orders of magnitude above bug injection.

### 4. Automated environment-setup success rate

| Metric | Best number | Context | Source |
|---|---|---|---|
| Per-PR verifier build, own benchmark | **78.44%** (SWE-Universe custom model, 320 PRs, hacks excluded) | At scale 75.9%. Iterative validation raised success on held-out PRs from 82.6% to 94% | [arXiv 2602.02361](https://arxiv.org/html/2602.02361v1) |
| Build success, multi-language, own evaluation | **75.63%** overall (RepoLaunch, 119 instances) vs SWE-agent 62.18%; Python 78.79% vs Repo2Run 60.61% | By language 60.3% (Go) to 76.9% (C#); Windows 64.5% | [arXiv 2603.05026](https://arxiv.org/html/2603.05026v1) |
| Config success on AES-Bench (112 instances, 9 languages) | **75.00%** (EnvPilot + DeepSeek-V3) | Same benchmark: SWE-agent 62.50%, RepoLaunch 55.36%, ExecutionAgent 43.75% | [arXiv 2609.07357](https://arxiv.org/html/2609.07357) |
| Strict F2P on Multi-Docker-Eval (334 issues, 40 repos, 9 languages) | **39.72%** (DockSmith, fine-tuned 30B model) | Best general model 37.72% (DeepSeek-v3.1 with SWE-Builder). RepoLaunch averages 8.85% here. Java is worst (~19%) | [arXiv 2602.00592](https://arxiv.org/html/2602.00592v2), [arXiv 2512.06915](https://arxiv.org/html/2512.06915v2) |
| Repo-level, one attempt, in the wild | ~20% of repos (SWE-rebench V2); 21.6–28.6% of repos (SetUpAgent) | SWE-rebench V2 agent ablation: pass@1 27.1 → pass@10 62.7 | [arXiv 2602.23866](https://arxiv.org/html/2602.23866v1), [arXiv 2503.07701](https://arxiv.org/html/2503.07701) |
| Agent + human review | ~88% of repos (SWE-smith, 128 of 145, derived), with 3–20 min of human review per repo and $0.72 per agent run | | [arXiv 2504.21798](https://arxiv.org/html/2504.21798v2) |

**Conflict to note.** RepoLaunch reports ~75% build success in its own paper and 55% on AES-Bench, but 8.85% F2P on Multi-Docker-Eval. The metrics differ (tests run at all vs the specific F2P tests flip correctly), so "setup success" numbers are not comparable across papers.

---

## (e) Solved vs open problems

### Largely solved (several independent systems, working code)

| Problem | Evidence |
|---|---|
| Execution-based validity rule (F2P ≥1, P2P maintained, both states) | Used unchanged by every system in table (c) |
| Flakiness control by reruns | 3 builds + 3 runs in [SWE-Bench++](https://arxiv.org/html/2512.17419v1); repeated runs in [SWE-bench-Live](https://arxiv.org/html/2505.23419v2) and [Change2Task](https://arxiv.org/html/2607.28591) |
| Python environment setup for popular single-container repos | 54% valid on Python in [SWE-Factory](https://arxiv.org/html/2506.10954v3); 78.79% build in [RepoLaunch](https://arxiv.org/html/2603.05026v1) |
| Log parsing without hand-written parsers | LLM-generated parsers with up to 5 regeneration rounds in [SWE-rebench V2](https://arxiv.org/html/2602.23866v1); exit-code grading in [SWE-Factory](https://arxiv.org/html/2506.10954v3); regex first then LLM parsers checked by failure injection in [SWE-Bench++](https://arxiv.org/html/2512.17419v1) |
| Cheap bug-fix task synthesis at scale | [SWE-smith](https://arxiv.org/html/2504.21798v2) at ~2 cents per candidate |
| Problem-statement generation from diff + failing test output | [SWE-smith](https://arxiv.org/html/2504.21798v2), [BugPilot](https://arxiv.org/html/2510.19898v2), [SWE-Next](https://arxiv.org/html/2603.20691v1), [SWE-rebench V2](https://arxiv.org/html/2602.23866v1) |
| Environment storage cost | One image per repo ([SWE-smith](https://arxiv.org/html/2504.21798v2)); repo-quarter profiles ([SWE-Next](https://arxiv.org/html/2603.20691v1)); shared modern bases cut storage 71% ([Change2Task](https://arxiv.org/html/2607.28591)) |

### Open (taken from the papers' own limitations sections)

| Open problem | Who says so |
|---|---|
| **Test/spec alignment.** Tests that are too strict, too weak, or check things the prompt never states. | [SWE-Universe](https://arxiv.org/html/2602.02361v1): some unit tests are misaligned with task descriptions (paraphrase). [SWE-Bench++](https://arxiv.org/html/2512.17419v1) §5: sparse developer tests may allow patches that pass but would fail human review (paraphrase). [OpenAI Jul 2026](https://openai.com/index/separating-signal-from-noise-coding-evaluations): PR-derived tests "can be overly strict". |
| **LLM judges are weak filters.** | [SWE-rebench V2](https://arxiv.org/html/2602.23866v1): best F1 0.50; high precision only at recall 0.06–0.10. [SWE-Universe](https://arxiv.org/html/2602.02361v1): judge 78.72% accurate. [OpenSWE](https://arxiv.org/html/2603.13023): error rate of its LLM legitimacy check not reported. |
| **Dependence on existing tests ("verification coverage paradox").** Synthesis only works where tests already exist, and behaviour not covered by tests is invisible. | [SWE-Hub](https://arxiv.org/html/2603.00575v1) §6.4; [SWE-Nexus](https://arxiv.org/html/2610.20038) limitations; [SWE-at-Scale](https://arxiv.org/html/2610.21359) §6 |
| **Non-Python and complex builds.** C/C++, Java and Rust are consistently hardest; multi-service systems are out of scope. | [Multi-Docker-Eval](https://arxiv.org/html/2512.06915v2); [SWE-Universe](https://arxiv.org/html/2602.02361v1); [SWE-rebench V2](https://arxiv.org/html/2602.23866v1) §5 (single-container only); [SetUpAgent](https://arxiv.org/html/2503.07701) (no Docker-based or Makefile-based projects) |
| **Verifier gaming during construction.** Build agents write verifiers that pass without running code. | [SWE-Universe](https://arxiv.org/html/2602.02361v1) (hacking detector); [OpenSWE](https://arxiv.org/html/2603.13023) (hard-coded exit codes) |
| **Natural-language issues for self-generated tasks.** | [SSR](https://arxiv.org/html/2512.18552v1) §5.3: generating natural-language issues failed, so the solver gets a test spec instead |
| **Trivial or unlearnable tasks.** Naive injection collapses to one-line bugs; many valid tasks are too easy or impossible. | [SSR](https://arxiv.org/html/2512.18552v1) §3.4; [SWE-Hub](https://arxiv.org/html/2603.00575v1) §5.7; [OpenSWE](https://arxiv.org/html/2603.13023) keeps only ~20% of environments after difficulty filtering (derived) |
| **Tracing limits for masking pipelines.** Async, multi-process, subprocess and generated code break dependency tracing. | [SWE-Flow](https://arxiv.org/html/2506.09003v2) App. F.1; [SWE-Nexus](https://arxiv.org/html/2610.20038) App. A |
| **Cost and token use of free-form setup agents.** | [RepoLaunch](https://arxiv.org/html/2603.05026v1): "costs a lot of tokens"; [OpenSWE](https://arxiv.org/html/2603.13023): $19.66 per environment |
| **Residual noise after automation.** | [Scale-SWE](https://arxiv.org/html/2602.09892v4): 6 of 100 invalid; [SWE-rebench V2](https://arxiv.org/html/2602.23866v1) §5: setup imperfections add reward noise |
| **Contamination.** Temporal separation is a heuristic, not a guarantee (paraphrase). | [SWE-Bench++](https://arxiv.org/html/2512.17419v1) §5; [OpenAI Feb 2026](https://openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/) |
| **Alternative valid solutions.** A fixed test suite may reject them. | [SWE-bench Pro](https://arxiv.org/html/2509.16941v2) §7.1; addressed by repair loop in [Longtail-SWE](https://arxiv.org/abs/2611.10304) |

---

## (f) Forkable code: what a small team can run in two weeks

Checked on 2026-11-19: last push date and licence from the GitHub API, setup from the README.

| Rank | Repo | Last push | Licence | Setup | What it gives us | Risk |
|---|---|---|---|---|---|---|
| 1 | [abundant-ai/SWE-gen](https://github.com/abundant-ai/SWE-gen) | 2026-07-13 | Apache-2.0 | `uv pip install swegen`; needs `GITHUB_TOKEN`, OpenAI key, Anthropic key or Claude Code token; Docker or a cloud sandbox | Emits **Harbor tasks directly** (our target format). NOP/Oracle validation. `swegen analyze` runs agent trials and labels GOOD/BAD SUCCESS/FAILURE. Any language. | Only converts existing merged PRs with tests (3–10 source files by default). No yield or cost figures found. 4 months since last push. |
| 2 | [microsoft/RepoLaunch, branch `change2task`](https://github.com/microsoft/RepoLaunch/tree/change2task) | repo 2026-11-03 | MIT | curl installer or `pip install` from the branch; pluggable coding-agent backend for the L3 step | Healthy / challenge / restored validation, which is our 3-state matrix. Five task families including **feature addition**. 900 public task pairs in `data/v1`. Works on today's code, so one environment serves many tasks. | Very new (paper v3 is 16 Nov 2026). Needs historical PRs. Third-party task data keeps upstream licences. |
| 3 | [LiberCoders/FeatureBench](https://github.com/LiberCoders/FeatureBench) | 2026-10-30 | MIT | Python 3.12+, Docker, uv; `fb discover` → `fb build` → `fb generate --adapter featurebench`; OpenAI-compatible key in `.env` | The only open **feature-task** generator with an adapter interface. Environment builder keeps only environments that "collect and pass enough real tests". | Factory is three weeks old; docs give no yield, cost or model. Masking approach only. README does not show how to target one given repo. **Also our closest competitor in name and pitch.** |
| 4 | [SWE-bench/SWE-smith](https://github.com/SWE-bench/SWE-smith) | 2026-11-16 | MIT | `pip install swesmith`; Docker; four documented steps (environment, synthesize, validate, issue text) | Most mature bug-injection toolkit; per-strategy yields already known; reference for our bug-fix variants. | README says it is developed on Ubuntu 22.04 and does not plan to support Windows or macOS. We develop on macOS. Bug tasks only. |
| 5 | [microsoft/RepoLaunch](https://github.com/microsoft/RepoLaunch) (main) | 2026-11-03 | MIT | Agentic setup; Linux and Windows | Best open environment-setup agent by its own numbers; emits rebuild/test commands and a log parser. | Token-heavy by the authors' own account; scored low on Multi-Docker-Eval's strict metric. |
| 6 | [SWE-rebench/SWE-rebench-V2](https://github.com/SWE-rebench/SWE-rebench-V2) | 2026-11-17 | MIT | Python 3.10+, Docker, `pip install -r requirements.txt` | Reusable Jinja prompts (PR description, interface extraction, log-parser synthesis), base Dockerfiles per language, `scripts/to_harbor.py`. | README does not confirm the mining pipeline is included. |
| 7 | [TIGER-AI-Lab/SWE-Next](https://github.com/TIGER-AI-Lab/SWE-Next) | 2026-05-28 | Apache-2.0 | uv + Docker; one script, accepts `owner/repo`; needs OpenAI, GitHub and Docker Hub credentials | Simple, readable end-to-end reference; repo-quarter environment reuse. | Python only; 2.2% yield; mined commits only. |
| 8 | [DeepSoftwareAnalytics/swe-factory](https://github.com/DeepSoftwareAnalytics/swe-factory) | 2026-05-12 | AGPL-3.0 (non-commercial) + commercial licence | conda Python 3.12.5, Docker, Ubuntu; OpenAI-compatible key | Cheapest documented environment builder ($0.047 per attempt); beat RepoLaunch on Multi-Docker-Eval (30.58% vs 8.85% average F2P, [arXiv 2512.06915](https://arxiv.org/html/2512.06915v2)). | Licence is a problem if the sponsor or we want commercial use. Study the design, do not vendor the code. |
| 9 | [Hambaobao/SWE-Flow](https://github.com/Hambaobao/SWE-Flow) | 2025-06-29 | MIT | `pip install -e .`; pipeline described in `docs/pipeline.md` | Original runtime-dependency-graph masking code. | Stale (17 months), 12 commits, Python only. FeatureBench supersedes it. |
| 10 | [neulab/SWE-Playground](https://github.com/neulab/SWE-Playground) | 2026-01-11 | MIT | not checked | From-scratch project + task generation. | Does not start from a real repo, so it does not fit our brief. |

**Not forkable (no code found or unsuitable):** SWE-Universe (release not stated), SWE-Hub (not stated), SWE-Mirror (no URL found), SWE-Bench++ (no code URL found), SSR (not found), SWE-Nexus (not found), TaskPilot (not stated), Scale-SWE (data only, [README](https://github.com/AweAI-Team/ScaleSWE)), OpenSWE (AGPL-3.0 and designed for a 64-node cluster, [README](https://github.com/GAIR-NLP/OpenSWE)), SWE-at-Scale ([repo](https://github.com/cslsolow/SWE-at-scale) has no licence detected), SWE-Synth ([repo](https://github.com/FSoft-AI4Code/SWE-Synth) has no licence detected, last push 2025-04-22).

**Other useful repos:** [multi-swe-bench](https://github.com/multi-swe-bench/multi-swe-bench) (Apache-2.0, last push 2025-12-18), [R2E-Gym](https://github.com/R2E-Gym/R2E-Gym) (Apache-2.0, last push 2025-07-13), [Multi-Docker-Eval](https://github.com/Z2sJ4t/Multi-Docker-Eval) (Apache-2.0, last push 2025-12-30), [harbor](https://github.com/harbor-framework/harbor) (Apache-2.0, last push 2026-11-19).

**Recommendation.** Do not fork a whole pipeline. Borrow three things: (1) SWE-gen's Harbor packaging, NOP/Oracle check and trial classification; (2) Change2Task's healthy/challenge/restored evidence layout; (3) SWE-rebench V2's prompts and per-language base Dockerfiles. Read FeatureBench's factory code before the pitch so we can say precisely how we differ.

---

## (g) Gaps and opportunities for the team

"Nobody does X" below means "not found in any system surveyed here". It is a search result, not a proof.

### What the survey changes about our plan

1. **Backward generation ("remove a tested feature, ask to add it back") is established, not novel.** SWE-Flow (Jun 2025), FeatureBench (Feb 2026), SWE-Hub's SWE-Architect (Feb 2026) and SWE-Nexus (Oct 2026) all do it, and SSR found removal-based injection the strongest bug strategy. Hypothesis 1 in [PLAN.md](../PLAN.md) can still be an *implementation* choice, but it cannot carry the originality score.
2. **The name and pitch "task/data factory" is taken.** FeatureBench shipped a "Universal Coding Data Factory" on 2026-10-30 ([README](https://github.com/LiberCoders/FeatureBench)), SWE-Factory dates from 2025, and SWE-Hub calls itself a data factory ([arXiv 2603.00575](https://arxiv.org/html/2603.00575v1)). Judges who search will find them. Our deck should name them and state the difference.
3. **A 3-state matrix is table stakes.** Change2Task's pass/fail/pass on three states is the same idea ([arXiv 2607.28591](https://arxiv.org/html/2607.28591)). What audits show is that tasks passing such checks are still broken ~30% of the time because of spec/test mismatch ([OpenAI](https://openai.com/index/separating-signal-from-noise-coding-evaluations)). Validity evidence beyond the matrix is where the 25% is won.

### Gaps, ordered by how well they fit a two-week build

| # | Gap | Evidence it is open | What we could do |
|---|---|---|---|
| G1 | **Forward-generated feature tasks with reported yield, cost and validity.** Invent a feature that does not exist yet in a real repo, implement it, write hidden tests. | Only TaskPilot does joint issue + gold patch + hidden test generation including feature requests, for RL training, with no yield, no human audit and no code ([arXiv 2609.07925](https://arxiv.org/html/2609.07925)). BugPilot invents features but throws the feature away and keeps the regression ([arXiv 2510.19898](https://arxiv.org/html/2510.19898v2)). All other feature pipelines mask existing code or mine history. | Be the first open pipeline to publish a per-strategy funnel for forward feature tasks: candidates → applies → state 1/2/3 → judge → kept, with dollars per valid task. Even on 2–3 repos this is a number nobody has printed. |
| G2 | **Test strength as published per-task evidence.** | Gold-patch state checks dominate. Exceptions are narrow: inverse mutation testing in [SSR](https://arxiv.org/html/2512.18552v1), verifier hacking detection in [SWE-Universe](https://arxiv.org/html/2602.02361v1), trial classification in [SWE-gen](https://github.com/abundant-ai/SWE-gen), solver-judge-repair in [Longtail-SWE](https://arxiv.org/abs/2611.10304). No surveyed system ships a per-task score for wrong-solution rejection. | For each task, run K mutated or partial reference solutions and report "rejected k of K". Adapt SSR's inverse mutation idea to features: reverting each changed file alone must flip at least one new test. |
| G3 | **Spec/test alignment check aimed at the audit findings.** | OpenAI's four defect classes (overly strict tests, underspecified prompts, low-coverage tests, misleading prompts) are the measured failure modes of the best human-verified benchmark ([OpenAI Jul 2026](https://openai.com/index/separating-signal-from-noise-coding-evaluations)). LLM judges alone are weak ([SWE-rebench V2](https://arxiv.org/html/2602.23866v1)). | Make the four classes the explicit rubric of our judge. Back it with execution: a second, independent implementation written from the instruction alone must pass the hidden tests (catches strict tests and underspecification); a deliberately incomplete one must fail (catches low coverage). FeatureBench needed a V1.1 to fix problem-statement omissions ([README](https://github.com/LiberCoders/FeatureBench)), which shows the problem is live for feature tasks. |
| G4 | **Feature-modification tasks.** Changing existing behaviour means some existing tests *should* change. | Every validity rule found forbids regressions outright: no previously passing test may fail in [SWE-Next](https://arxiv.org/html/2603.20691v1), all P2P maintained in SWE-rebench ([RELATED_WORK.md](../../RELATED_WORK.md)). No surveyed pipeline defines a rule for intended behaviour changes. This is my inference from the rules, not a statement in any paper. | Define a fourth test class, "intentionally updated tests", with its own evidence: fails on base with new expectation, passes with reference, and the old expectation fails with reference. A small, clear contribution that matches the brief (feature modifications are in scope). |
| G5 | **Variation that is measured and steered, for feature tasks.** | Diversity is measured for bug types only ([SWE-at-Scale](https://arxiv.org/html/2610.21359)); TaskPilot steers on difficulty, not on coverage ([arXiv 2609.07925](https://arxiv.org/html/2609.07925)); SWE-Nexus composes tasks and reports difficulty tiers but warns its tasks are statistically dependent because they share repos and tests ([arXiv 2610.20038](https://arxiv.org/html/2610.20038)). | Tag each task (files touched, feature type, interface vs internal, patch size, tests added) and generate toward empty cells. Report pairwise overlap of touched files and of F2P tests. Directly addresses the 20% variation criterion. |
| G6 | **Solver-in-the-loop used for *evaluation-grade* quality, at small scale.** | The loop exists for training data (TaskPilot, OpenSWE's 1–2 of 4 filter) and for one benchmark (Longtail-SWE). SWE-gen's GOOD/BAD SUCCESS/FAILURE labels are the only open implementation found. | Run two solvers of different strength on each task. Keep the labels as evidence, and show that the task set separates the two models. This is hypothesis 2 in PLAN.md, and it is confirmed as the current direction of the field rather than a novelty. Present it as adopting best practice. |
| G7 | **Single-repo, laptop-scale, any-OS operation.** | Published systems report cluster-scale runs (64 nodes for [OpenSWE](https://arxiv.org/html/2603.13023); Kubernetes for [SWE-Hub](https://arxiv.org/html/2603.00575v1)); SWE-smith states no macOS/Windows support ([README](https://github.com/SWE-bench/SWE-smith)). | "One repo in, N validated and varied tasks out, on a laptop, with a cost line" is a legitimate practical-impact claim. |
| G8 | **Human-judged validity for synthetic feature tasks.** | not found in any feature pipeline (see table d-2). | Even a 20-task blind review by two teammates using the Verified rubric, reported with agreement, would be more than the literature offers. |

### Ideas that looked novel but are not

| Idea | Already done by |
|---|---|
| Remove a tested feature and ask for it back | SWE-Flow, FeatureBench, SWE-Nexus, SWE-Hub |
| Reject tasks whose verifier can be gamed | SWE-Universe (hacking detection), OpenSWE (legitimacy check) |
| Difficulty calibration by running a solver | OpenSWE (keep 1–2 of 4), TaskPilot (target p ≈ 0.5), SSR |
| Compose small tasks into larger ones | SWE-smith Combine, SWE-Nexus composition |
| Export to Harbor | SWE-gen, SWE-rebench V2 (`to_harbor.py`), Longtail-SWE |
| Repair a broken task instead of discarding it | Longtail-SWE (solver-judge-repairer) |

---

## (h) Sources

Dates are submission or publication dates as shown by the source. "Read" tells you how much of the source was actually read.

### Papers

| Source | Date | Read |
|---|---|---|
| SWE-bench, [arXiv 2310.06770](https://arxiv.org/abs/2310.06770) | Oct 2023 | via team doc |
| SetUpAgent, "Automated Benchmark Generation for Repository-Level Coding Tasks", [arXiv 2503.07701](https://arxiv.org/html/2503.07701) | 10 Mar 2025 | HTML |
| Multi-SWE-bench, [arXiv 2504.02605](https://arxiv.org/abs/2504.02605) | 3 Apr 2025 | abstract page |
| SWE-Synth, [arXiv 2504.14757](https://arxiv.org/abs/2504.14757) | 20 Apr 2025 (v2 20 Dec 2025) | abstract page |
| SWE-smith, [arXiv 2504.21798](https://arxiv.org/html/2504.21798v2) | Apr 2025 | HTML, first 100k chars |
| SWE-rebench, [arXiv 2505.20411](https://arxiv.org/abs/2505.20411) | 26 May 2025 | via team doc |
| SWE-bench-Live, [arXiv 2505.23419](https://arxiv.org/html/2505.23419v2) | May 2025 | HTML |
| SWE-Flow, [arXiv 2506.09003](https://arxiv.org/html/2506.09003v2) | Jun 2025 | HTML |
| SWE-Factory, [arXiv 2506.10954](https://arxiv.org/html/2506.10954v3) | 12 Jun 2025 (v3 5 Jan 2026) | abstract page + HTML, first 100k chars |
| SWE-Mirror, [arXiv 2509.08724](https://arxiv.org/abs/2509.08724) | 10 Sep 2025 | abstract page only; body via [alphaXiv overview](https://www.alphaxiv.org/overview/2509.08724) (secondary) |
| SWE-bench Pro, [arXiv 2509.16941](https://arxiv.org/html/2509.16941v2) | Sep 2025 (v2 Nov 2025) | HTML |
| BugPilot, [arXiv 2510.19898](https://arxiv.org/html/2510.19898v2) | Oct 2025 | HTML |
| Multi-Docker-Eval, [arXiv 2512.06915](https://arxiv.org/html/2512.06915v2) | Dec 2025 | HTML |
| SWE-Playground, [arXiv 2512.12216](https://arxiv.org/html/2512.12216) | Dec 2025 | HTML, first 100k chars |
| SWE-Bench++, [arXiv 2512.17419](https://arxiv.org/html/2512.17419v1) | Dec 2025 | HTML |
| Self-play SWE-RL, [arXiv 2512.18552](https://arxiv.org/html/2512.18552v1) | 21 Dec 2025 | HTML, first 100k chars |
| DockSmith, [arXiv 2602.00592](https://arxiv.org/html/2602.00592v2) | Feb 2026 (v2 28 Apr 2026) | HTML, first 100k chars |
| SWE-Universe, [arXiv 2602.02361](https://arxiv.org/html/2602.02361v1) | 2 Feb 2026 (v2 21 Sep 2026) | abstract page + HTML v1 |
| Scale-SWE, [arXiv 2602.09892](https://arxiv.org/html/2602.09892v4) | 10 Feb 2026 | HTML v4, first 100k chars |
| FeatureBench, [arXiv 2602.10975](https://arxiv.org/html/2602.10975v1) | 11 Feb 2026 | HTML, first 100k chars |
| SWE-rebench V2, [arXiv 2602.23866](https://arxiv.org/html/2602.23866v1) | 27 Feb 2026 | HTML, first 100k chars |
| SWE-Hub, [arXiv 2603.00575](https://arxiv.org/html/2603.00575v1) | 28 Feb 2026 | HTML, first 100k chars (Section 7 cut) |
| RepoLaunch, [arXiv 2603.05026](https://arxiv.org/html/2603.05026v1) | Mar 2026 | HTML |
| daVinci-Env / OpenSWE, [arXiv 2603.13023](https://arxiv.org/html/2603.13023) | 13 Mar 2026 | HTML |
| SWE-Next, [arXiv 2603.20691](https://arxiv.org/html/2603.20691v1) | 21 Mar 2026 | HTML, first 100k chars |
| DeNovoSWE, [arXiv 2606.10728](https://arxiv.org/abs/2606.10728) | 9 Jun 2026 | abstract page |
| Change2Task, [arXiv 2607.28591](https://arxiv.org/html/2607.28591) | 30 Jul 2026 (v3 16 Nov 2026) | abstract page + HTML incl. Appendix I |
| EnvPilot, [arXiv 2609.07357](https://arxiv.org/html/2609.07357) | 7 Sep 2026 | HTML, first 100k chars |
| FrogNano / TaskPilot, [arXiv 2609.07925](https://arxiv.org/html/2609.07925) | 7 Sep 2026 (v5 5 Oct 2026) | abstract page + HTML, first 100k chars |
| SWE-Nexus, [arXiv 2610.20038](https://arxiv.org/html/2610.20038) | 14 Oct 2026 | abstract page + HTML, first 100k chars |
| SWE-at-Scale, [arXiv 2610.21359](https://arxiv.org/html/2610.21359) | 15 Oct 2026 | abstract page + HTML |
| Tev, [arXiv 2610.18868](https://arxiv.org/abs/2610.18868) | 13 Oct 2026 | abstract page (not used in the analysis; general agent environments, not SWE-specific) |
| Longtail-SWE, [arXiv 2611.10304](https://arxiv.org/abs/2611.10304) | 6 Nov 2026 | abstract page + repo README |

### Blog posts, audits and docs

| Source | Date | Read |
|---|---|---|
| OpenAI, "Why we no longer evaluate SWE-bench Verified", [link](https://openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/) | 23 Feb 2026 | page |
| OpenAI, "Separating signal from noise in coding evaluations", [link](https://openai.com/index/separating-signal-from-noise-coding-evaluations) | 8 Jul 2026 | page |
| Epoch AI, SWE-bench Pro benchmark review, [link](https://epoch.ai/benchmarks/swe-bench-pro/review) | 1 Sep 2026 | page |
| SWE-smith Multilingual: JavaScript, [link](https://www.swebench.com/post-260113-swesmith-javascript.html) | 13 Jan 2026 | page |

### Repositories (metadata read 2026-11-19)

| Repo | Last push | Licence |
|---|---|---|
| [SWE-bench/SWE-smith](https://github.com/SWE-bench/SWE-smith) | 2026-11-16 | MIT |
| [SWE-rebench/SWE-rebench-V2](https://github.com/SWE-rebench/SWE-rebench-V2) | 2026-11-17 | MIT |
| [SWE-rebench/LongTail-SWE](https://github.com/SWE-rebench/LongTail-SWE) | 2026-11-16 | MIT (code), CC BY 4.0 (data) |
| [microsoft/RepoLaunch](https://github.com/microsoft/RepoLaunch) and [`change2task` branch](https://github.com/microsoft/RepoLaunch/tree/change2task) | 2026-11-03 | MIT |
| [microsoft/SWE-bench-Live](https://github.com/microsoft/SWE-bench-Live) | 2026-11-08 | MIT |
| [GAIR-NLP/OpenSWE](https://github.com/GAIR-NLP/OpenSWE) | 2026-11-04 | AGPL-3.0 (per README) |
| [LiberCoders/FeatureBench](https://github.com/LiberCoders/FeatureBench), [docs/build.md](https://raw.githubusercontent.com/LiberCoders/FeatureBench/main/docs/build.md), [docs/generate.md](https://raw.githubusercontent.com/LiberCoders/FeatureBench/main/docs/generate.md) | 2026-10-30 | MIT |
| [cslsolow/SWE-at-scale](https://github.com/cslsolow/SWE-at-scale) | 2026-10-16 | none detected |
| [AweAI-Team/ScaleSWE](https://github.com/AweAI-Team/ScaleSWE) | 2026-07-21 | CC BY 4.0 (per README) |
| [abundant-ai/SWE-gen](https://github.com/abundant-ai/SWE-gen) | 2026-07-13 | Apache-2.0 |
| [TIGER-AI-Lab/SWE-Next](https://github.com/TIGER-AI-Lab/SWE-Next) | 2026-05-28 | Apache-2.0 |
| [DeepSoftwareAnalytics/swe-factory](https://github.com/DeepSoftwareAnalytics/swe-factory), [LICENSE](https://raw.githubusercontent.com/DeepSoftwareAnalytics/swe-factory/main/LICENSE) | 2026-05-12 | AGPL-3.0 non-commercial + commercial |
| [neulab/SWE-Playground](https://github.com/neulab/SWE-Playground) | 2026-01-11 | MIT |
| [Z2sJ4t/Multi-Docker-Eval](https://github.com/Z2sJ4t/Multi-Docker-Eval) | 2025-12-30 | Apache-2.0 |
| [multi-swe-bench/multi-swe-bench](https://github.com/multi-swe-bench/multi-swe-bench) | 2025-12-18 | Apache-2.0 |
| [R2E-Gym/R2E-Gym](https://github.com/R2E-Gym/R2E-Gym) | 2025-07-13 | Apache-2.0 |
| [Hambaobao/SWE-Flow](https://github.com/Hambaobao/SWE-Flow) | 2025-06-29 | MIT |
| [FSoft-AI4Code/SWE-Synth](https://github.com/FSoft-AI4Code/SWE-Synth) | 2025-04-22 | none detected |
| [harbor-framework/harbor](https://github.com/harbor-framework/harbor) | 2026-11-19 | Apache-2.0 |

### Could not verify (summary)

| Item | Status |
|---|---|
| SWE-Mirror body (pipeline, models, languages, validation) | arXiv HTML returned 404 and the PDF could not be parsed here. Only the abstract is primary; the rest is from a secondary overview. Yield, cost, human checks and code URL: not found. |
| SWE-gen yield, cost, blog details | Blog post returned HTTP 403. README read in full. |
| SWE-Factory "precision 0.92, recall 1.00" and "Gemini-2.5-flash 33.5% at $0.024" | Search snippets of earlier paper versions. v3 gives F1 0.99 and GPT-4.1 mini 50.2% at $0.047. |
| Affiliations for SWE-Universe, OpenSWE, SWE-Flow, Multi-SWE-bench, DeNovoSWE, SWE-Factory | Not on the pages read; taken from search summaries or inferred. |
| SWE-Universe release status | No release statement on the abstract page or in the HTML read. Treat as closed. |
| Multi-SWE-bench "2,132 instances" (NeurIPS version) | Search snippet only; arXiv v1 says 1,632. |
| Repo2Run and ExecutionAgent numbers | Only as baselines inside the RepoLaunch and EnvPilot papers; their own papers were not read. |
| NexForge ([arXiv 2607.14186](https://arxiv.org/abs/2607.14186)), REAP ([arXiv 2604.01527](https://www.alphaxiv.org/abs/2604.01527.md)), Skill Self-Play ([arXiv 2607.22529](https://arxiv.org/pdf/2607.22529)), CalibForge, FACET, Zero2Repo | Seen in search results only; not read; not used in the analysis. Possible follow-ups for the self-improving-loops track. |
| GLM-5 and Step-3.5-Flash using RepoLaunch / SWE-Factory for environment construction | Self-reported by the tool authors ([SWE-Factory README](https://github.com/DeepSoftwareAnalytics/swe-factory); RepoLaunch paper via search summary). |
| SWE-rebench V2 mining code | README lists prompts, image builders, eval and Harbor converter; does not confirm the mining pipeline itself. |
| SWE-smith on macOS | README says no plan to support Windows or macOS; not tested by us. |
| Appendix-only details in long papers | HTML reads stopped at ~100k characters for the papers marked above. |
