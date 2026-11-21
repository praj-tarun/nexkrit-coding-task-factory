# SOTA survey 2: feature-development tasks (benchmarks, construction, solve rates)

> Researched 2026-11-19. Companion to [RELATED_WORK.md](../../RELATED_WORK.md) and [SWE_BENCH.md](../../SWE_BENCH.md); this file does not repeat SWE-bench, SWE-smith, SWE-rebench v1, SWE-Gym, R2E-Gym, LiveCodeBench or Harbor basics.
>
> **Reading rules.** Every claim carries its source URL. `[unverified]` = I only saw it in a search snippet, an abstract, or another paper's table, not in the primary text. `CONFLICT` = sources disagree, both shown.
> Quotes were extracted from the primary pages through an automated page reader that returns short excerpts. Spot-check any quote against the paper before putting it on a slide.
> Model names such as "GPT-6 Astra" or "Claude Opus 5.5" are reported exactly as the cited source prints them.

---

## (a) SOTA in 10 lines

1. Feature benchmarks fall into three construction families: **mined feature PRs** (FEA-Bench, NoCode-bench/Doc2Feat-Bench, FeatBench, RACE-bench, SWE-EVO, FeatureArc), **removal-based** (FeatureBench, SWE-Dev, SWE-Flow, Commit0: delete working code that existing tests cover, ask the agent to put it back), and **authored/synthesised new features** (FeatureLoop, SWE-Future, CooperBench stage II, LongCLI-Bench).
2. Removal-based is the dominant *automated* recipe because the 3-state matrix comes for free: the repo's own tests are the F2P tests, the deleted code is the gold patch, and the remaining tests are P2P (FeatureBench, https://arxiv.org/html/2602.10975v1).
3. Truly **inventing a feature that never existed** is rare: SWE-Future (Baidu, Jun 2026) generates 60 feature tasks with agent-written tests and gold patches but reports no agent solve rates; FeatureLoop (Tencent, Oct 2026) does it with heavy human review and discards half its candidates (123 → 61).
4. The **interface problem** has three accepted answers: (i) put an explicit Interface section (import path + signature) in the instruction (FeatureBench, SWE-bench Pro, FeatureArc, Scale-SWE, FEA-Bench); (ii) only allow tasks that modify existing functions so no new names are needed (FeatBench); (iii) test through public observation points such as CLI, HTTP or UI (FeatureLoop, SWE-Lancer, LongCLI-Bench).
5. Removing the interface section costs a lot: SWE-bench Pro drops from 25.9% to 8.4% (GPT-5 high) without requirements + interface (https://arxiv.org/html/2509.16941v2); FeatureBench Lite drops from 10.0% to 3.3% for Gemini-3-Pro (https://arxiv.org/html/2602.10975v1).
6. Features are much harder than bug fixes when the feature is large: Claude Opus 4.5 scores 74.4% on SWE-bench Verified but 11.0% on FeatureBench Full (https://arxiv.org/html/2602.10975v1); gpt-5.2 scores 72.80% on Verified but 22.92% on SWE-EVO (https://arxiv.org/html/2512.18470v6).
7. The gap is closing fast on small and medium features: FeatureBench Lite best is now 46.7% resolved (Claude Opus 4.7 + OpenHands, May 2026, https://github.com/LiberCoders/FeatureBench); FeatureLoop's best model solves 59.0% single-shot and 72.1% with feedback (Oct 2026, https://arxiv.org/html/2610.35488).
8. The papers agree on why features fail: regressions in existing behaviour (73.6% of FeatBench failures), cross-file edits, guessed interfaces, and misread edge conditions/exceptions in the spec (33% + 20% of Doc2Feat-Bench failures).
9. Tests are almost always **mined** from the repo or PR. Agent-generated tests appear only in SWE-Future, FeatureLoop, Scale-SWE, SWE-Playground and PRDBench (LongCLI-Bench and CooperBench hand-write theirs), and only FeatureLoop probes them with both valid alternative implementations and deliberately faulty variants.
10. Nobody publishes a **fine-grained taxonomy of feature types** or a metric for behavioural variation between tasks; the closest reusable pieces are RACE-bench's five step types and FeatureLoop's ten evolution types. This is the clearest open space for the team.

---

## (b) Comparison table

Scores are "resolved" (all F2P and P2P tests pass) unless stated. Dates of scores are the date of the cited source.

### B1. Feature tasks inside an existing repository (the team's target)

| Benchmark | Date | Org | Task definition | Source of tasks | How the instruction is written | How tests are obtained | Size | Best reported score (model/agent, date) |
|---|---|---|---|---|---|---|---|---|
| **FEA-Bench** | Mar 2025 (v2 Jun 2025; ACL 2025 per MSR listing [unverified venue]) | Peking Univ. + Microsoft Research Asia | Implement a new feature by adding new functions/classes to an existing Python repo | Mined PRs; kept if PR adds ≥1 new component, new components >25% of edited lines, and GPT-4o classifies intent as "new feature" | PR description + linked issues, **plus signatures (and optionally docstrings) of the new components** | PR test files; run before/after gold patch | 1,401 tasks / 83 repos; Lite 200 | 9.92% DeepSeek-R1 (Oracle retrieval, no agent; paper). Lite: 14.5%. https://arxiv.org/html/2503.06680v2 |
| **NoCode-bench → renamed Doc2Feat-Bench** | Jul 2025 (v4 Aug 2026; ASE '26) | Zhejiang Univ., HKUST, CISPA | Given a **documentation change**, implement the documented feature | Release notes of 10 SWE-bench repos → feature-labelled entries → PRs with code + test + doc changes | The doc diff itself (PR numbers/URLs masked). Optional "identifier hints" | PR test patch; F2P/P2P from before/after logs | Full 634; Verified 114 (human-annotated) | Verified: 37.72% Qwen3-Coder-480B + OpenHands; Full: 14.83% DeepSeek-R1 + Agentless. https://arxiv.org/html/2507.18130 |
| **FeatBench** | Sep 2025 (v2 Feb 2026; TOSEM) | Tsinghua, UESTC, Nanjing Univ. | Implement a feature from a natural-language requirement with **no code hints** | Release notes → LLM picks feature entries → linked PRs; only PRs that modify existing functions | LLM reverse-engineers a first-person requirement ("I want to…") from PR title, description and diff | PR tests; F2P via AST-identified new/changed tests; P2P = whole test dir | 157 tasks / 27 repos; refreshed every six months | 29.94% Trae-agent + GPT-5. https://arxiv.org/html/2509.22237v2 |
| **SWE-Dev** | May 2025 (v3 Feb 2026; NeurIPS 2025 listing https://neurips.cc/virtual/2025/131677) | Shanghai Jiao Tong Univ. et al. | Implement a feature in an existing codebase from a PRD | **Removal-based**: trace existing tests → call tree → remove core function implementations | PRD = folder structure + GPT-4o module description from the test file + refined docstrings of masked functions | Existing developer tests that exercise the removed code | 14,000 train / 500 test (250 easy, 250 hard); 1,072 repos | Hard split: 56.44% OpenHands + Claude-4.1-Opus-thinking; Easy: 87.56% OpenHands + GPT-5 (Pass@1). https://arxiv.org/html/2505.16975v3 |
| **FeatureBench** | Feb 2026 (ICLR 2026) | CASIA + Huawei | Build a directly callable feature: L1 inside existing repo, L2 from scratch | **Removal-based**: trace F2P/P2P tests → dependency graph → remove code only reachable from F2P | Templated statement auto-filled from extracted code; **explicit Interface Description with path and signature**; LLM writes missing docstrings | Repo's existing test files (one file = F2P, five sampled files = P2P) | 200 tasks / 24 repos / 3,825 environments; Lite 30; Fast 100 | Full (paper, Feb 2026): 12.5% Codex + GPT-5.1-Codex; 11.0% Claude Code + Opus 4.5. Lite (README, May 2026): 46.7% OpenHands + Claude Opus 4.7. https://arxiv.org/html/2602.10975v1 , https://github.com/LiberCoders/FeatureBench |
| **RACE-bench** | Mar 2026 | Zhejiang Univ. | Feature addition with ground-truth intermediate reasoning (files, tasks, steps) | Mined issue-linked PRs from SWE-bench's 12 repos; LLM intent filter (14,333 → 2,931 → 580 → 528) | Original GitHub feature request (+ optional hints text) | PR tests; F2P ("FTP") / P2P ("PTP") | 528; Lite 100 | 70.08% mini-SWE-agent + DeepSeek V3.2 (full); Lite 79% mini-SWE-agent + GLM. https://arxiv.org/html/2603.26337v1 |
| **SWE-EVO** | Dec 2025 (v6 May 2026) | FPT Software AI Center, Univ. of Melbourne, VinUniversity | Evolve a codebase from one release to the next | Release-note delta between version tags of 7 Python projects | **Release note verbatim** + text of linked PRs/issues, no rewriting | SWE-bench-style F2P/P2P + human alignment review | 48 tasks; gold patch avg 610.5 lines / 20.9 files | 25.00% gpt-5.4 (both scaffolds); CONFLICT: the same table lists glm-4p7 at 39.58% with SWE-agent while the text names gpt-5.4 at 25% as best. https://arxiv.org/html/2512.18470v6 |
| **FeatureArc** | Oct 2026 | Tencent Hunyuan + CUHK | One user-visible feature evolved over 2–10 ordered stages, each built on the agent's own earlier code | Mined evolution chains from repo history (LLM-reviewed) | LLM-generated per-stage requirements doc + **interface contract** | Mined historical tests per stage, F2P/P2P validated | 73 tasks / 263 stages / 53 repos; Python, Go, TS, Rust | Whole-feature gate: 49.3% Claude Opus 5.5; first stage: 83.6%. https://arxiv.org/html/2610.37434 |
| **FeatureLoop** | Oct 2026 | Tencent Hunyuan (+ CUHK) | One development goal with evolving requirements and failure feedback in a persistent workspace | **Authored**: agents build a requirement DAG grounded in ≥2 public issues; targets already implemented in later history are removed | Agent-authored behavioural specification, staged user messages; human-reviewed | **Synthetic**: separate Test-author and Reference-author agents; fail-before/pass-after; alternative and faulty variants | 61 tasks / 34 repos / 5 languages / 7 software forms | 59.0% single-shot, 72.1% with both feedback types (GPT-6 Astra). https://arxiv.org/html/2610.35488 |
| **SWE-Future** | Jun 2026 | Baidu | Issue-style tasks for *likely future* repo changes | **Synthesised**: forecast task families from pre-snapshot issues/PRs, then agents write task, test patch and gold patch; "do not have target PRs" | LLM-written issue: title, requested change, acceptance criteria | **Synthetic** test patch written first, then gold patch; F2P gate + selected existing tests as P2P | 200 tasks / 61 repos (120 bugfix, 60 feature, 20 refactor) | No agent evaluation reported. https://arxiv.org/html/2606.18733 |

### B2. Mixed benchmarks with a labelled feature slice

| Benchmark | Date | Org | Feature share | Instruction | Tests | Size | Best reported score |
|---|---|---|---|---|---|---|---|
| **SWE-bench Pro** | Sep 2025 (v2 Nov 2025) | Scale AI | Paper gives no split. RealSWE classifies Pro as 56.5% bug fixes (https://arxiv.org/html/2608.27831) | Issue rewritten + human-written **Requirements** + **Interface** | Mined, human-reviewed, flaky-checked F2P/P2P | 1,865 (731 public) / 41 repos; Python, JS/TS, Go | Paper: 43.6% Claude Sonnet 4.5 (public). Scale leaderboard (undated, read 2026-11-19): 61.5% Muse Spark 1.1. CONFLICT: aggregator sites list 89.9% for Claude Opus 5.5 as a vendor-scaffold number [unverified]. https://arxiv.org/html/2509.16941v2 , https://labs.scale.com/leaderboard/swe_bench_pro_public |
| **SWE-Lancer** | Feb 2025 | OpenAI | IC SWE Diamond: 8.86% new features (21 of 237) | Upwork/Expensify issue verbatim | End-to-end Playwright tests written by engineers, "triple-verified" | 1,488 tasks (764 IC SWE); Diamond 502 | IC SWE Diamond overall 26.2% Claude 3.5 Sonnet [figure via search snippet]; features 14.3%. https://arxiv.org/html/2502.12115 |
| **SWE-PolyBench** | Apr 2025 | AWS AI Labs | 463 feature requests of 2,110 (21.94%) | GitHub issue | Mined PR tests | 2,110 / 21 repos / 4 languages | Feature requests: 15.1% Aider-PB + Sonnet 3.5. https://arxiv.org/html/2504.08703v1 |
| **SWE-Compass** | Nov 2025 (ICML 2026 listing https://icml.cc/virtual/2026/poster/64552) | Kuaishou + Nanjing Univ. | 8 task types incl. Feature Implementation and Feature Enhancement (counts not given) | Mined PRs, heuristic filters, expert verification | Mined | 2,000 / 10 languages | Claude Sonnet 4: FI 21.2% (Claude Code), FE 32.1% (SWE-agent). https://arxiv.org/html/2511.05459v3 |
| **SWE-Bench++** | Dec 2025 | Turing | Manual sample of 488: 30.7% new features (code level), 38.5% feature requests (issue level) | Issue text; LLM judge may append hints | Mined; "state-differential oracle" | 11,133 / 3,971 repos / 11 languages | 36.20% Claude Sonnet 4.5 (pass@10, 1,782 subset); no per-type split. https://arxiv.org/html/2512.17419 |
| **Multi-SWE-bench** | Apr 2025 | ByteDance Seed | Types: bug fix / new feature / feature optimisation (proportions not in text read) | GitHub issue | Mined | 7 languages | See section (e), with a denominator caveat. https://arxiv.org/html/2504.02605 |
| **LongCLI-Bench** | Feb 2026 | Shanghai AI Lab, SJTU et al. | 4 categories: from scratch, feature addition, bug fix, refactor (counts not given) | Hand-written requirement doc with entry-point specs | **Written from the requirement doc only**, F2P/P2P | 20 tasks | 16.7% Claude Code + Opus 4.5/4.6. https://arxiv.org/html/2602.14337v1 |
| **CooperBench** | Jan 2026 (ICLR 2026 listing https://iclr.cc/virtual/2026/10018462) | Stanford + SAP Labs | 100% features, used in pairs to test multi-agent cooperation | Stage I: slightly modified real PRs. Stage II: **new adjacent features written by co-authors** with LLM-assisted ideation | Hand-written unit tests "without the help of coding assistants" | 199 features / 652 pairs / 12 repos / 4 languages | ~25% with two agents cooperating (GPT-5, Sonnet 4.5), about 50% below solo [via search snippet]. https://arxiv.org/html/2601.13295v1 |

### B3. Greenfield / whole-project (context only: not feature-in-existing-repo)

| Benchmark | Date | Org | What it is | Best reported score |
|---|---|---|---|---|
| **Commit0** | Dec 2024 | Cornell + Cohere | Re-implement a whole library whose function bodies were stubbed; spec = docs as PDF; unit tests visible | 42.95% of unit tests on Lite (OpenHands). https://arxiv.org/html/2412.01769 |
| **DevBench (called DevEval in v3)** | Mar 2024 | not listed on abstract page | Full lifecycle from design to testing, 4 languages | Abstract: models incl. GPT-4 "fail to solve the challenges". Details [unverified]. https://arxiv.org/abs/2403.08604 |
| **PRDBench** | Oct 2025 (AAMAS 2026) | SJTU + Meituan | 50 Python projects built from scratch from an agent-drafted, human-inspected PRD; judged by a fine-tuned agent judge | 69.19% average pass rate (Claude-4.5, minimal scaffold, DEV). https://arxiv.org/html/2510.24358v3 |
| **ProjDevBench** | Feb 2026 | SJTU et al. | 20 course-style problems; easy = complete a partial codebase, hard = from scratch; online-judge tests + LLM code review | 77.85 final score (Codex + GPT-5); overall acceptance 27.38%. https://arxiv.org/html/2602.01655v2 |
| **NL2Repo-Bench** | Dec 2025 (ICML 2026) | — | 104 Python libraries regenerated from one requirements document, graded by the upstream pytest suite | "below 40%" average test pass rate [unverified, search snippet]. https://arxiv.org/abs/2512.12730 |
| **RExBench** | Jun 2025 (ACL 2026) | not listed on abstract page | 12 expert-written research-extension tasks on existing research codebases | ~33% best agent; <44% with human hints (abstract only). https://arxiv.org/abs/2506.22598 |

---

## (c) How instructions/specs are built, and the interface problem

**The problem.** Hidden tests must call the new code. If the tests import `get_annotation` and the instruction never names it, a correct solution fails. OpenAI's February 2026 audit of 138 hard SWE-bench Verified problems found 59.4% had material flaws: 35.5% "narrow" tests that "enforce specific implementation details" (example: `pylint-dev__pylint-4551`, whose tests import a function `get_annotation` the description never mentions) and 18.8% "wide" tests that "check for additional functionality that wasn't specified in the problem description" (https://openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/, 2026-02-23). In July 2026 OpenAI estimated about 30% of SWE-bench Pro tasks are broken for the same family of reasons and noted that PR tests are "written to validate a specific change, rather than to define an implementation-agnostic standard" (https://openai.com/blog/separating-signal-from-noise-coding-evaluations, 2026-07-08). For feature tasks this is worse than for bug fixes, because features introduce new names.

### C1. How each benchmark handles it

| Benchmark | Instruction source | Interface handling (quoted) | Leak control |
|---|---|---|---|
| FEA-Bench | PR description + linked issues | Signatures of new components are given because the component name "must be consistent with that in PR" since "unit tests are written based on the specified name". Two hint levels: Brief = signatures only; Detailed = signatures + docstrings + non-Python changes. https://arxiv.org/html/2503.06680v2 | None beyond hiding bodies. The signature list tells the agent *what* to add and *where*. |
| NoCode-bench / Doc2Feat-Bench | Documentation diff | Static analysis finds "identifier hints" (names used in both feature and test files but absent from docs). They are "stored as auxiliary metadata and can optionally be appended to the model input during evaluation". Two variants ship, so users choose by their "tolerance for potential data leakage". 276 of 634 instances have ImportError/AttributeError before the patch. https://arxiv.org/html/2507.18130 | PR numbers, URLs and issue references masked. |
| FeatBench | LLM-written first-person requirement | Requirements are "strictly devoid of code hints, such as function signatures or file paths". Made possible by a task filter: "we strictly restrict tasks to those modifying existing functions without adding or deleting functions" and "This constraint ensures that the developer-written test cases remain valid for evaluating generated code." https://arxiv.org/html/2509.22237v2 | LLM told to write descriptions "sufficiently detailed to allow another LLM to reproduce the target functionality fully"; 30-task human check, 28 scored perfect. |
| FeatureBench | Template filled from extracted code | "Each prompt explicitly specifies the clear interface definitions, import paths". Prompt text: "**YOU MUST** match the exact interface shown in the **Interface Description**" and "If your implementation has incorrect naming or improper input/output formats, it may directly result in a 0% pass rate". https://arxiv.org/html/2602.10975v1 | URL blacklist; for L2 "we've removed the code under `/testbed/`" and `pip install` of the original package is forbidden. |
| SWE-bench Pro | Issue rewritten by humans | "augment each issue with a list of human-written requirements"; "These requirements are grounded on the unit tests that are used for validation"; "the requirements specify the expected behavior but does not prescribe how the solution should be implemented"; "Here, we explicitly define the class and function names expected by the tests to avoid this failure mode when relevant." https://arxiv.org/html/2509.16941v2 | Human review. (OpenAI still found ~30% broken, see above.) |
| SWE-Dev | PRD | PRD contains "folder structure, module-level task description, and masked docstrings". The function shells stay in the repo; only "the corresponding implementation code is removed". Solver prompt asks to implement only the empty functions named in the PRD. https://arxiv.org/html/2505.16975v3 | Docstrings refined by GPT-4o "without fabricating content"; 100 docstrings rated by two experts. |
| SWE-Flow | LLM requirement from test code | Target functions: "The concrete implementations of functions in the original codebase are entirely removed" and an LLM writes a new docstring. Dependent functions: "Both the function definitions and their contents are completely removed". https://arxiv.org/html/2506.09003v2 | Requirement is generated from the tests themselves, which risks leaking grading criteria (compare the SWE-smith ablation in RELATED_WORK.md). |
| FeatureArc | LLM-generated stage requirements | Each stage ships an interface contract stating "the names, signatures, constants, and error messages needed to use that behavior". Even so, 18.1% of F2P failures are hidden-suite compile failures, mostly interface mismatches. https://arxiv.org/html/2610.37434 | Pipeline "restores documents identified as revealing later implementations to their pre-feature state". |
| FeatureLoop | Agent-authored behavioural spec | Each requirement group lists actions/inputs, expected outcomes, preserved behaviour and **public observation points**. "Acceptance evidence comes from executable observations such as unit or integration tests, CLI or PTY interaction." https://arxiv.org/html/2610.35488 | Dialogue review rejects any message that "contains … hidden-test wording, Reference information, or future requirement". Test author and Reference author cannot see each other's work. |
| SWE-Future | LLM-written issue with acceptance criteria | Example task names existing APIs and gives call-based acceptance checks; no rule on new signatures stated. https://arxiv.org/html/2606.18733 | Task-writing prompt: "Do not reveal test-patch logic, gold-patch logic, validation commands". |
| Scale-SWE | LLM-written from PR metadata **and the generated tests** | When F2P tests call code that does not exist yet, the statement must "explicitly articulate these requirements" and specify "any new interfaces required by the tests". https://arxiv.org/html/2602.09892v4 | Told to avoid implementation hints. |
| SWE-rebench V2 | Synthetic description from PR description + patch | Ships "auxiliary interfaces extracted from the patches that are explicitly exercised in the test suite". Diagnostic label "B2: IMPLICIT_NAMING": "Tests often expect specific implementation details not specified in the problem statement." https://arxiv.org/html/2602.23866 | Leak audit on 509 tasks: 77.0% clean, 2.4% explicit solution leakage. |
| SWE-Bench++ | Issue text | Does not specify. Uses the build failure as a signal instead: "We treat specific build failures in the Before state not as errors, but as semantic signals for Feature Requests." Injecting "function signatures and dependency graphs as hints" lifts pass rate on previously unsolved tasks from 0% to about 70%. https://arxiv.org/html/2512.17419 | Temporal filtering only. |
| LongCLI-Bench | Hand-written requirement doc | States functional goals **and entry-point specifications** so correct logic is not failed for an unlocatable entry point (paraphrase). https://arxiv.org/html/2602.14337v1 | Tests written from the requirement doc only, never from the solution. |
| SWE-EVO | Release note + linked PR/issue text | None. https://arxiv.org/html/2512.18470v6 | Internet blocked. |
| RACE-bench | Original issue | Not discussed. https://arxiv.org/html/2603.26337v1 | — |
| SWE-Lancer | Issue "posed exactly as written on Upwork" | Not needed: end-to-end browser tests exercise the UI. https://arxiv.org/html/2502.12115 | — |
| SWE-PolyBench | Issue | Admits the limitation: tests "may end up evaluating nonexistent functions due to a different code structure". https://arxiv.org/html/2504.08703v1 | — |

### C2. What "well-specified without leaking" means in practice

Derived from the sources above; each item names the work it comes from.

1. **Name what the tests touch, describe what it must do, say nothing about how.** SWE-bench Pro's split is the cleanest model: a Requirements list of behaviours "grounded on the unit tests", plus an Interface list of class and function names (https://arxiv.org/html/2509.16941v2). FeatureBench adds the import path and the exact signature (https://arxiv.org/html/2602.10975v1).
2. **The interface list can be derived mechanically.** NoCode-bench computes it by static analysis: names that appear in both the feature patch and the test patch but not in the docs (https://arxiv.org/html/2507.18130). SWE-rebench V2 extracts interfaces "explicitly exercised in the test suite" (https://arxiv.org/html/2602.23866).
3. **Evidence that the interface section is load-bearing.** SWE-bench Pro ablation: 25.9% vs 8.40% (GPT-5 high) and 22.7% vs 8.20% (Opus 4.1) with vs without requirements + interface (https://arxiv.org/html/2509.16941v2). FeatureBench Lite without interfaces: Gemini-3-Pro 10.0% → 3.3%, GPT-5.1-Codex 20.0% → 16.7% (https://arxiv.org/html/2602.10975v1).
4. **Every behaviour the tests assert must be in the text.** Doc2Feat-Bench's failure study shows where specs go wrong: exception raising/suppression (33.13%), edge conditions, thresholds or conditional clauses (20.00%), unspecified invalid-input handling (7.88%) (https://arxiv.org/html/2507.18130). Exact error messages belong in the interface contract (FeatureArc, https://arxiv.org/html/2610.37434).
5. **Do not show the tests, and do not derive the instruction from one test.** SWE-Future and FeatureLoop both lint the task text for test and gold-patch content (https://arxiv.org/html/2606.18733, https://arxiv.org/html/2610.35488). FeatureBench's ablation shows how much visible tests inflate scores: Lite resolved rises to 60.0% (Gemini-3-Pro) and 63.3% (GPT-5.1-Codex) (https://arxiv.org/html/2602.10975v1).
6. **Alternative that avoids names entirely:** test through existing public entry points (CLI, HTTP route, UI). FeatureLoop, SWE-Lancer and LongCLI-Bench do this. FeatBench gets the same effect by only accepting features that change existing functions.
7. **Realism caveat.** Real user requests are far terser than benchmark statements: 88% of real first prompts contain only the problem statement (plus optional extra info), versus 7% of benchmark problems; rewriting tasks in that style lowers resolution by 6.4 points on average (bug fixes −9.1, feature requests −3.7) (RealSWE, https://arxiv.org/html/2608.27831). A fully specified instruction is fairer but less realistic; shipping both a "full" and a "terse" variant of the same task is a cheap way to cover both.

---

## (d) How feature tests are obtained and validated

| Approach | Who | Validation actually run |
|---|---|---|
| **Mined from the feature PR** | FEA-Bench, NoCode/Doc2Feat-Bench, FeatBench, RACE-bench, SWE-EVO, FeatureArc, SWE-bench Pro, SWE-Bench++ | Apply test patch → run (expect fail) → apply gold patch → run (expect pass). FEA-Bench and NoCode-bench **allow ImportError/AttributeError before the patch**, unlike SWE-bench (https://arxiv.org/html/2503.06680v2, https://arxiv.org/html/2507.18130). SWE-Bench++ goes further and treats a *build failure* before the patch as proof the feature is absent (https://arxiv.org/html/2512.17419). SWE-bench Pro reruns gold tests for flakiness and has humans drop tests that are "too broad" (https://arxiv.org/html/2509.16941v2). |
| **Reused from the repo's existing suite (removal-based)** | FeatureBench, SWE-Dev, SWE-Flow, Commit0 | FeatureBench post-verification: the stripped codebase must pass all P2P tests and fail the F2P tests, and "reapplying the patch to the undeveloped codebase should allow all tests to pass". Filters: >100 lines of pending implementation and ≥10 F2P test points (https://arxiv.org/html/2602.10975v1). FeatureBench notes SWE-Flow uses F2P but neglects P2P [via search snippet of the FeatureBench paper]. |
| **Written by humans** | SWE-Lancer (Playwright, "triple-verified"), CooperBench (no coding assistants), LongCLI-Bench (from the requirement doc only) | https://arxiv.org/html/2502.12115 , https://arxiv.org/html/2601.13295v1 , https://arxiv.org/html/2602.14337v1 |
| **Generated by agents (synthetic)** | SWE-Future, FeatureLoop, Scale-SWE (bug-fix oriented), SWE-Playground, PRDBench (criteria), R2E-Gym (see RELATED_WORK.md) | See below. |

**Synthetic test generation in detail.**

- **SWE-Future:** a patch-construction role writes the task-specific test patch *first*, then a gold patch "scoped to the smallest implementation path". Gate: "the task must fail on the task-generation snapshot" with only the test patch, and pass with the gold patch. P2P = "selected preservation checks" from existing tests. No mutation testing. Authors concede generated tests "may be less precise than tests written by long-term maintainers". (https://arxiv.org/html/2606.18733)
- **FeatureLoop:** a Test author derives checks from the behavioural spec; a separate Reference author implements it; "Reference code and execution results remain outside both roles' access". Each new requirement group must fail on the prior checkpoint and pass on the current and later ones. Two extra probes on selected candidates: "contract-valid alternatives test acceptance across different implementations" and "targeted faulty variants test rejection of specific behavioral defects". Then human replay review with accept / revise / discard. 123 executable candidates → 61 tasks. (https://arxiv.org/html/2610.35488)
- **Scale-SWE:** a Unit-test Creator Agent writes F2P and P2P tests in "an interactive execute-analyze-refine loop". Kept only if "all P2P tests pass and F2P tests fail on the original buggy codebase" and everything passes with the gold patch. A 100-instance human audit found 94 valid. (https://arxiv.org/html/2602.09892v4)
- **SWE-Playground:** a test agent is "required to be maximally strict"; tests and implementation form a "mutual verification loop"; no separate audit of test quality. (https://arxiv.org/html/2512.12216v2)
- **PRDBench:** agents draft criteria in Arrange-Act-Assert form; annotators run them; only tasks with at least five refinement rounds are kept; three check types (unit test 408, shell interaction 732, file comparison 118). (https://arxiv.org/html/2510.24358v3)

**Known weak spots in mined feature tests** (Doc2Feat-Bench's human annotation of rejected candidates): limited tests 30.1%, adaptation-only tests 21.9%, missing integration tests 16.4%; and on the task side changelog-only documentation 42.9%, non-feature changes 19.5%, scope mismatch 15.6% (https://arxiv.org/html/2507.18130). Its Verified subset reports line coverage of the gold patch by F2P tests: median 94.60%, mean 84.90%. That coverage number is a cheap, reusable validity signal.

---

## (e) Solve rates: features vs bug fixes

### E1. Same model, bug-fix benchmark vs feature benchmark

| Model (agent) | Bug-fix reference | Feature benchmark | Source, date |
|---|---|---|---|
| Claude Opus 4.5 | 74.4% SWE-bench Verified | 11.0% FeatureBench Full (Claude Code); 5.2% on the subset of repos shared with SWE-bench | https://arxiv.org/html/2602.10975v1 , Feb 2026 |
| Gemini-3-Pro | 74.2% Verified | 0.0% resolved on the shared-repo subset (30.05% of tests passed) | same |
| gpt-5.2 | 72.80% Verified | 22.92% SWE-EVO (SWE-agent) | https://arxiv.org/html/2512.18470v6 , May 2026 |
| gpt-5 | 65.00% Verified | 20.83% SWE-EVO | same |
| Claude-4-Sonnet (OpenHands) | 70.4% Verified | 25.44% Doc2Feat-Bench Verified | https://arxiv.org/html/2507.18130 , Aug 2026 |
| Qwen3-Coder-480B (OpenHands) | 69.60% SWE-bench | 37.72% Doc2Feat-Bench Verified | same |
| Claude Code | 70.3% SWE-bench | 45.5% PRDBench (v1 table) | [via search snippet of https://arxiv.org/html/2510.24358v1] |

### E2. Bug fix vs feature inside one benchmark

| Benchmark | Bug fix | Feature | Notes |
|---|---|---|---|
| SWE-Lancer Diamond, IC SWE (pass@1) | Sonnet 3.5 28.4%, o1 19.2%, GPT-4o 9.6% (n=208) | 14.3%, 4.8%, 0.0% (n=21) | Small feature sample. https://arxiv.org/html/2502.12115 |
| SWE-Compass (Claude Sonnet 4, SWE-agent) | BF 24.5% | Feature Implementation 16.5%; Feature **Enhancement** 32.1% | New features are hardest; enhancing an existing feature is *easier* than fixing a bug. Under Claude Code: BF 24.0, FI 21.2, FE 31.7. https://arxiv.org/html/2511.05459v3 |
| SWE-PolyBench (Sonnet 3.5) | Agentless 8.8, SWE-agent 10.2, Aider 13.8 | 5.2, 9.5, 15.1 | Mixed: no consistent penalty. https://arxiv.org/html/2504.08703v1 |
| Multi-SWE-bench (Claude 3.7 Sonnet, Java, MSWE-agent) | 17.97 | new feature 3.91; feature optimisation 1.56 | Caveat: the Java values are multiples of 1/128, so they look like shares of the whole language set, not per-type rates. They mix prevalence with difficulty. https://arxiv.org/html/2504.02605 |
| BugPilot (Claude Sonnet 4 resolving generated bugs) | 65.9% on SWE-smith bugs | 41.4% on bugs that arose from agent-added features | Feature-induced changes average 4.2 files vs 1.2. https://arxiv.org/html/2510.19898v2 |
| RealSWE (terse, realistic prompts) | −9.1 points | −3.7 points | Features lose less from terse prompts than bug fixes do. https://arxiv.org/html/2608.27831 |

### E3. Trend over time on feature benchmarks

| When | Result |
|---|---|
| Mar 2025 | FEA-Bench: best ≈10% (DeepSeek-R1, retrieval, no agent). https://arxiv.org/html/2503.06680v2 |
| Feb 2026 | FeatureBench Full: 11.0–12.5%. FeatBench: 29.94%. https://arxiv.org/html/2602.10975v1 , https://arxiv.org/html/2509.22237v2 |
| Feb 2026 | SWE-Dev hard split with agents: 56.44% (vs 22.51% best single-turn model). https://arxiv.org/html/2505.16975v3 |
| Mar 2026 | RACE-bench: 70.08% with a mid-tier model. Issue-described features in well-known repos are no longer hard. https://arxiv.org/html/2603.26337v1 |
| May 2026 | FeatureBench Lite: 46.7% resolved, 78.2% of tests passed (Claude Opus 4.7 + OpenHands). https://github.com/LiberCoders/FeatureBench |
| Jul 2026 | CodeSpec (a method, not a benchmark) reports "70.7%, 55.0%, and 49.9% pass rates under DeepSeek-V4-Pro" on FeatureBench (abstract only; these are test pass rates, not resolved rates). https://arxiv.org/abs/2607.26777 |
| Oct 2026 | FeatureArc: 83.6% first stage, 49.3% whole feature (Claude Opus 5.5). FeatureLoop: 59.0% single-shot, 72.1% with feedback (GPT-6 Astra). https://arxiv.org/html/2610.37434 , https://arxiv.org/html/2610.35488 |

Not found: a full-split FeatureBench number newer than February 2026 (the live leaderboard loads dynamically and could not be read).

### E4. Why features are harder, per the papers

| Cause | Evidence |
|---|---|
| **Bigger, more scattered patches** | FEA-Bench: 128.5 edited lines vs 37.71 for SWE-bench; 4.49 functions added vs 0.73 (https://arxiv.org/html/2503.06680v2). Doc2Feat-Bench: 179.12 lines; 13.56% of tasks need new files vs 1.70% (https://arxiv.org/html/2507.18130). FeatureBench: 790.2 lines over 15.7 files (https://arxiv.org/html/2602.10975v1). SWE-EVO: 610.5 lines over 20.9 files (https://arxiv.org/html/2512.18470v6). |
| **Difficulty scales with new components** | FEA-Bench, DeepSeek-R1: 18.96% resolved with 1 added function, 8.24% with 2, 5.47% with 3+ (https://arxiv.org/html/2503.06680v2). SWE-Dev: accuracy falls with call-tree depth and node count (https://arxiv.org/html/2505.16975v3). SWE-PolyBench: "mixed" function+class changes score 2.6–9.3% vs 5.0–13.8% for function-only (https://arxiv.org/html/2504.08703v1). |
| **Cross-file editing** | Doc2Feat-Bench: best multi-file success is 20.75% (Verified) and 6.40% (Full) (https://arxiv.org/html/2507.18130). FeatureBench: NameError dominates; "current LLMs still struggle with cross-file dependency resolution" (https://arxiv.org/html/2602.10975v1). |
| **Breaking what already works** | FeatBench: of 122 analysed failures, 73.6% regressive implementation, 17.8% incomplete, 8.5% misunderstood requirements; agents go "beyond the explicit intent" (https://arxiv.org/html/2509.22237v2). Doc2Feat-Bench: 39.38% of examined failures modified existing feature code and broke regression tests (https://arxiv.org/html/2507.18130). |
| **Spec misreading on rules and edges** | Doc2Feat-Bench: exceptions 33.13%, edge conditions/thresholds 20.00% (https://arxiv.org/html/2507.18130). SWE-Compass: requirement misinterpretation 30–34% and incomplete solution & side effects 29–42% of failures; technical knowledge gap only 5–8% (https://arxiv.org/html/2511.05459v3). |
| **Guessing interfaces instead of reading code** | FeatureBench: TypeError/AttributeError from "idle habits" (https://arxiv.org/html/2602.10975v1). FeatureArc: 18.1% of F2P failures are compile failures from interface mismatch (https://arxiv.org/html/2610.37434). |
| **Design freedom** | SWE-bench Pro: without requirements and interface, agents "can submit more diverse solutions (particularly for feature additions)", which the tests then reject (https://arxiv.org/html/2509.16941v2). Multi-SWE-bench: features need "deeper intent understanding, multi-component reasoning, and cross-file context aggregation" (https://arxiv.org/html/2504.02605). |
| **Errors compound across stages** | FeatureArc: inherited defects explain 72.9% of failed later stages; after a failed stage agents never notice the earlier error in 94.9% of stages (https://arxiv.org/html/2610.37434). FeatureLoop: 75.3% of unsuccessful runs skip a relevant user-path check or validate a helper, stub or proxy instead (https://arxiv.org/html/2610.35488). |

**How rare are features in the standard benchmarks?** CONFLICT on SWE-bench Verified: 9% feature requests (Epoch AI citing Amazon's analysis, https://epoch.ai/blog/what-skills-does-swe-bench-verified-evaluate, 2025-06-13); 13.6% non-bug (RealSWE: Verified is 86.4% bug fixes, https://arxiv.org/html/2608.27831); "about 18–22%" attributed to the FeatureBench paper [unverified, search snippet]. SWE-Lancer is 88% bug fixes (https://arxiv.org/html/2502.12115). Doc2Feat-Bench cites feature addition as about 60% of real maintenance activity (https://arxiv.org/html/2507.18130).

---

## (f) Synthetic and removal-based feature generation: who does it

### F1. Removing an existing feature and asking to re-add it — yes, four groups do exactly this

| Who | Exactly how |
|---|---|
| **FeatureBench** (CASIA + Huawei, Feb 2026) | Run test files under Python tracing → call graph. An LLM separates imported objects that are test targets from general utilities. BFS from the targets marks each node "remained" (also reached by P2P tests) or "extracted" (reached only by F2P). Extracted code is deleted; the deleted code is the gold patch. Traversal stops at a random cap of 3,000–5,000 extracted lines. Post-check: stripped repo passes P2P, fails F2P; patch reapplied passes all. Only manual step: install commands, about three minutes per repo. https://arxiv.org/html/2602.10975v1 . On 2026-10-30 the team released this as a CLI "Universal Coding Data Factory" (`fb discover` → `fb build` → `fb generate --adapter featurebench`); only the `featurebench` adapter is named. https://github.com/LiberCoders/FeatureBench |
| **SWE-Dev** (SJTU, May 2025) | Run pytest with Python's `trace` module → call tree "rooted from test functions". Depth and node count pick "key function nodes that represent the core logic for the feature". "The corresponding implementation code is removed from the repository." Difficulty = call-tree depth (easy 1–2, hard ≥3). https://arxiv.org/html/2505.16975v3 |
| **SWE-Flow** (Alibaba Qwen et al., Jun 2025; ICML 2025 per https://icml.cc/virtual/2025/poster/45400) | Runtime Dependency Graph from traced unit tests → a development *schedule* ordered by dependencies → at each step, target function bodies removed (LLM-written docstring left) and dependent functions removed entirely. 16,061 train / 2,020 test instances from 74 projects. https://arxiv.org/html/2506.09003v2 |
| **Commit0** (Cornell + Cohere, Dec 2024) | Whole-library version: "we replace the function body of all public functions to be empty (pass) and remove all private functions entirely." https://arxiv.org/html/2412.01769 |

Related but not feature-targeted: SWE-smith "PR mirror" has an LLM revert a real PR because plain `git apply --reverse` fails on most patches; the result is framed as a bug (https://arxiv.org/abs/2504.21798, see RELATED_WORK.md; not re-read for this survey). SWE-Playground's "library generation" replaces function bodies with stubs but does not verify those tasks with the test suite (https://arxiv.org/html/2512.12216v2). SWE-Compass uses "reverse masking" only for its configuration and test-generation tasks (https://arxiv.org/html/2511.05459v3).

**Limits of removal-based tasks the team should know.** (1) The "feature" is whatever a test file happens to cover, not a product-level capability; FeatureBench statements average 4,818 words because they must describe every removed interface (https://arxiv.org/html/2602.10975v1). (2) The code is public, so contamination is high; FeatureBench warns "the risk of data leakage may become more pronounced". (3) Tracing misses async and cross-process calls (SWE-Flow limitation, https://arxiv.org/html/2506.09003v2). (4) It cannot produce a feature the repo never had.

### F2. Synthesising a new feature that never existed in the repo

| Who | Exactly how | Automated? | Agent solve rates? |
|---|---|---|---|
| **SWE-Future** (Baidu, Jun 2026) | Forecast "task families" (feature / bugfix / refactor) from pre-snapshot issues, PRs and labels; check them retrospectively against later PR metadata; then a multi-agent workflow writes an issue-style task, a test patch, and a gold patch. Tasks "do not have target PRs" and "both patches are constructed during data generation rather than extracted from a historical PR". 60 of 200 tasks are feature implementation/enhancement. https://arxiv.org/html/2606.18733 | Yes. Failing rows are "revised or replaced"; no per-stage yield reported. | **None reported.** |
| **FeatureLoop** (Tencent, Oct 2026) | A Source Author "selects at least two complete public issues" to anchor a direction; agents build a requirement DAG, staged spec, tests and reference separately. "Candidates whose later public history passed the complete recorded behavior set were removed", so remaining targets are not already implemented upstream. https://arxiv.org/html/2610.35488 | Agent-assisted; humans own "feature direction, scope, interaction naturalness, and test fairness". 123 → 61. | Yes, 12 models. |
| **CooperBench** (Stanford + SAP, Jan 2026) | Stage I: anchor features that are "a slight modification of a real pull request". Stage II: co-authors "created new features, unit tests, and ground-truth code" adjacent to the anchors, with LLM-assisted ideation, chosen to be jointly implementable yet overlapping. https://arxiv.org/html/2601.13295v1 | No, hand-written. | Yes, but as cooperation pairs. |
| **BugPilot "FeatAdd"** (Microsoft Research et al., Oct 2025; ICLR 2026 listing https://iclr.cc/virtual/2026/10013461) | An agent is told to "come up with and implement a new feature for the given repository while preserving existing functionality". "Whenever the feature breaks an existing test, a bug is created." If nothing breaks, "we ask the model to continue changing the code until the tests fail". The invented feature is a means to harvest realistic bugs; it is **not** kept as a feature task and no feature tests are described. 785 bug tasks from 86 repos. https://arxiv.org/html/2510.19898v2 | Yes. | Only on the derived bugs. |
| **SWE-Playground** (CMU + Tsinghua, Dec 2025) | Invents whole projects: LLM proposes a project → phases → modules → PR-sized tasks → an agent writes strict unit tests → another agent implements. 28 projects, 704 trajectories; training data, not a benchmark. https://arxiv.org/html/2512.12216v2 | Yes. | Training gains only. |
| **LongCLI-Bench** (Feb 2026) | Requirements hand-written; course assignments partly rewritten (names, background stories) to cut contamination; tests written from the requirement doc. 20 tasks. https://arxiv.org/html/2602.14337v1 | No. | Yes. |
| **PRDBench** (Oct 2025) | Agents draft the PRD, scaffold and criteria; humans inspect; scaffold removed. Greenfield, not in an existing repo. https://arxiv.org/html/2510.24358v3 | Semi. | Yes. |

**Not found:** a published, fully automated pipeline that (a) invents a new feature for an arbitrary existing repository, (b) generates reference solution and tests, (c) validates them with a 3-state matrix *plus* discriminative checks, and (d) reports agent solve rates on the result. SWE-Future covers (a)–(c) partially with no (d) and no mutation checks. FeatureLoop covers all four but depends on human review.

---

## (g) Taxonomies of feature variation

No benchmark publishes a fine-grained taxonomy of *feature types* (for example business rule vs new entity vs integration). A targeted search returned none (searched 2026-11-19). What exists:

| Axis | Categories | Source |
|---|---|---|
| **Step type** (closed set, per implementation step) | introduce new capability · reuse existing semantics · change existing semantics · deprecate or replace behaviour · enforce constraints or edge cases | RACE-bench, https://arxiv.org/html/2603.26337v1 |
| **Change type** per sub-task | new · modified · deleted, each with purpose and an `is_necessary` flag | RACE-bench, same |
| **Requirement evolution type** (ten labels: CC, IE, WE, CO, CP, RO, SL, EO, PP, OC) | "completion, extension, composition, compatibility, robustness, lifecycle", then observability, policy, independent capability (names partially verified; full definitions not extracted) | FeatureLoop, https://arxiv.org/html/2610.35488 |
| **Foreseeability of a later requirement** | 42 of 147 follow a direction supported by earlier requests; 85 depend on new user information | FeatureLoop, same |
| **Follow-up turn type** (from a Tencent IDE corpus, not the benchmark) | constraint additions 30.1% · requirement clarifications 19.7% · functionality extensions 17.9% | FeatureArc, https://arxiv.org/html/2610.37434 |
| **Task type** | Feature Implementation ("Developing features or modules from scratch") vs Feature Enhancement (improving existing features) vs Bug Fixing, Refactoring, Performance Optimization, Code Understanding, Test Generation, Configuration & Deployment | SWE-Compass, https://arxiv.org/html/2511.05459v3 |
| **PR category** | up to 12, "including bug fixes, regressions, documentation, dev-ops, performance, integration, UI/UX, and security" | SWE-rebench V2, https://arxiv.org/html/2602.23866 |
| **Structural complexity** | none / single function / function-only / single class / class-only / mixed (by syntax-tree nodes changed) | SWE-PolyBench, https://arxiv.org/html/2504.08703v1 |
| **Structural difficulty** | number of added functions (FEA-Bench); call-tree depth 1–2 vs ≥3 (SWE-Dev); L1 in-repo vs L2 from scratch (FeatureBench) | https://arxiv.org/html/2503.06680v2 , https://arxiv.org/html/2505.16975v3 , https://arxiv.org/html/2602.10975v1 |
| **Spec-misread hot spots** (usable as variation dimensions) | exception raising/suppression · edge conditions, thresholds, conditional clauses · invalid-input handling | Doc2Feat-Bench, https://arxiv.org/html/2507.18130 |
| **Software form** | CLI 21 · service 13 · TUI 10 · browser 7 · library 7 · framework 2 · embedded 1 | FeatureLoop, https://arxiv.org/html/2610.35488 |
| **Programming scenario** | application development, database systems, data science, ML/AI, infrastructure, specialised domains, security, UI/UX | SWE-Compass, https://arxiv.org/html/2511.05459v3 |
| **Information fields in a feature request** | [P] requested feature · [M] motivation · [A] additional info (bug fixes add desired behaviour, repro steps, environment) | RealSWE, https://arxiv.org/html/2608.27831 |
| **Pre-run difficulty prediction** | static features of patch, repo and prompt predict agent success (AUC 0.863); patch fragmentation and repo scale dominate | https://arxiv.org/abs/2608.18280 (abstract only) |

**How benchmarks report diversity today:** by repository domain (FEA-Bench, FeatBench, SWE-Dev), language (FeatureArc, FeatureLoop), and patch-size statistics. None measures whether two tasks in the same repo exercise different behaviour.

**A steering grid the team could assemble from the above** (a proposal, not something a paper does): pick one value per axis for each generated task and reject a new task whose tuple duplicates an existing one.

1. Step type (RACE-bench's five) — covers "feature addition" vs "feature modification" directly.
2. Rule shape, from Doc2Feat-Bench's hot spots: threshold/boundary, eligibility condition, exception path, invalid input, default value.
3. Interaction: standalone / composes with one existing feature / must stay compatible with an existing feature (FeatureLoop's composition and compatibility).
4. Structural size: single function / multi-function one file / cross-file / new module (SWE-PolyBench + FEA-Bench).
5. Entry point tested: internal API / public API / CLI or HTTP (FeatureLoop's software form).

The organisers' own example (discount codes with eligibility rules and spending thresholds) is a rule-shape task on axes 2 and 3.

---

## (h) Gaps and opportunities for the team

| # | Gap in the literature | Evidence it is open | What the team could do |
|---|---|---|---|
| 1 | **Automated invention of new features with agent-level evidence.** | SWE-Future has no agent results and no mutation checks; FeatureLoop needs humans and loses 50% (section F2). | Report, per task, the 3-state matrix *and* a solver result. Even a small number is new. |
| 2 | **Discriminative-test evidence at scale.** | Only FeatureLoop runs both "contract-valid alternatives" and "targeted faulty variants", and only on selected candidates. OpenAI found ~59% (Verified hard subset) and ~30% (Pro) of human-reviewed tasks flawed (section c). | Add two automatic probes to the matrix: (i) mutants or partial versions of the reference must fail F2P; (ii) an independent re-implementation from the instruction alone must pass. (ii) is a machine proof that the spec is sufficient and the tests are not over-narrow. |
| 3 | **Automatic interface section.** | Benchmarks that add one do it by hand (SWE-bench Pro) or from removed code (FeatureBench). NoCode-bench and SWE-rebench V2 show static extraction works. | Generate `Interface` from symbols the F2P tests import or call that do not exist at base; lint the instruction so every such symbol appears and no reference-body code does. |
| 4 | **Fine-grained feature taxonomy and a variation metric.** | Section (g): none exists. Judging gives 20% to variation in "behaviour, rules or interactions". | Ship the steering grid plus measured diversity: taxonomy-cell coverage, overlap of files touched, overlap of F2P assertions. |
| 5 | **Feature-modification tasks where some existing tests must legitimately change.** | FeatBench restricts to modifying existing functions; RACE-bench names "change existing semantics" and "deprecate or replace behavior" but nobody defines validation for tests that should flip pass→fail. | Extend the matrix with an explicit "expected-to-change" test set, separate from P2P. |
| 6 | **Feature-interaction tasks.** | CooperBench hand-builds overlapping feature pairs (77.3% conflict); FeatureArc mines chains. No automatic generator. | Generate feature B conditioned on already-generated feature A; require tests that exercise both. |
| 7 | **Small application repos with business logic.** | Nearly all feature benchmarks use large Python libraries; app-level work appears only in SWE-Lancer (Expensify) and SWE-bench Pro's commercial set. | The shopping-cart style target is under-served; say so. |
| 8 | **Language coverage.** | FEA-Bench, NoCode-bench, FeatBench, FeatureBench, SWE-Dev, RACE-bench, SWE-EVO are Python-only. | A second language is a real differentiator. |
| 9 | **Regression pressure as a first-class output.** | 73.6% of FeatBench failures are regressions. | Report P2P count and coverage per task; a feature task with a thin P2P set is easier than it looks. |
| 10 | **Spec realism.** | RealSWE: terse real-style prompts lower scores; feature requests need motivation. | Emit a full and a terse instruction variant per task from the same tests. |
| 11 | **Pre-run difficulty labels.** | 2608.18280 (abstract): static features predict success with AUC 0.863; FEA-Bench and SWE-Dev give simple structural proxies. | Label each task with added-function count, files touched and call depth. |
| 12 | **Removal-based generation as a second strategy.** | Section F1: proven, cheap, exactly matches "feature removed → tests fail". Now productised by the FeatureBench team (Oct 2026). | Use it as a high-yield fallback strategy, and position invented features as the original contribution, since removal cannot create a feature the repo never had. |

---

## (i) Sources

Primary sources read (date = version read).

| Source | Date | URL |
|---|---|---|
| FEA-Bench | v2, 19 Jun 2025 | https://arxiv.org/html/2503.06680v2 |
| NoCode-bench / Doc2Feat-Bench | v4, 3 Aug 2026 | https://arxiv.org/html/2507.18130 |
| FeatBench | v2, 18 Feb 2026 | https://arxiv.org/html/2509.22237v2 |
| SWE-Dev | v3, 6 Feb 2026 | https://arxiv.org/html/2505.16975v3 |
| FeatureBench paper | v1, 11 Feb 2026 | https://arxiv.org/html/2602.10975v1 |
| FeatureBench repo README (news, Lite leaderboard, data factory) | read 2026-11-19; news to 2026-10-30 | https://github.com/LiberCoders/FeatureBench |
| RACE-bench | v1, 27 Mar 2026 | https://arxiv.org/html/2603.26337v1 |
| SWE-EVO | v6, 22 May 2026 | https://arxiv.org/html/2512.18470v6 |
| FeatureArc | v1, 27 Oct 2026 | https://arxiv.org/html/2610.37434 |
| FeatureLoop | v2, 29 Oct 2026 | https://arxiv.org/html/2610.35488 |
| SWE-Future | v1, 17 Jun 2026 | https://arxiv.org/html/2606.18733 |
| SWE-Flow | v2, 11 Jun 2025 | https://arxiv.org/html/2506.09003v2 |
| SWE-Playground | v2, 11 Jan 2026 | https://arxiv.org/html/2512.12216v2 |
| BugPilot | v2, 28 Oct 2025 | https://arxiv.org/html/2510.19898v2 |
| CooperBench | v1, 19 Jan 2026 | https://arxiv.org/html/2601.13295v1 |
| SWE-bench Pro paper | v2, 14 Nov 2025 | https://arxiv.org/html/2509.16941v2 |
| SWE-bench Pro public leaderboard | undated, read 2026-11-19 | https://labs.scale.com/leaderboard/swe_bench_pro_public |
| SWE-Lancer | v4, 29 May 2025 | https://arxiv.org/html/2502.12115 |
| SWE-PolyBench | v1, 11 Apr 2025 | https://arxiv.org/html/2504.08703v1 |
| SWE-Compass | v3, Nov 2025 | https://arxiv.org/html/2511.05459v3 |
| SWE-Bench++ | v1, 19 Dec 2025 | https://arxiv.org/html/2512.17419 |
| SWE-rebench V2 | v2, 1 Jun 2026 | https://arxiv.org/html/2602.23866 |
| Scale-SWE | v4, 24 Mar 2026 | https://arxiv.org/html/2602.09892v4 |
| Multi-SWE-bench | v1, 3 Apr 2025 | https://arxiv.org/html/2504.02605 |
| LongCLI-Bench | v1, 15 Feb 2026 | https://arxiv.org/html/2602.14337v1 |
| RealSWE | v3, 5 Oct 2026 | https://arxiv.org/html/2608.27831 |
| Commit0 | v1, 2 Dec 2024 | https://arxiv.org/html/2412.01769 |
| PRDBench | v3, 23 Mar 2026 | https://arxiv.org/html/2510.24358v3 |
| ProjDevBench | v2, 9 Feb 2026 | https://arxiv.org/html/2602.01655v2 |
| OpenAI: why we no longer evaluate SWE-bench Verified | 23 Feb 2026 | https://openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/ |
| OpenAI: separating signal from noise in coding evaluations | 8 Jul 2026 | https://openai.com/blog/separating-signal-from-noise-coding-evaluations |
| Epoch AI: what skills does SWE-bench Verified evaluate | 13 Jun 2025 | https://epoch.ai/blog/what-skills-does-swe-bench-verified-evaluate |

Abstract page only (details beyond the abstract are unverified).

| Source | Date | URL |
|---|---|---|
| CodeSpec | 29 Jul 2026 | https://arxiv.org/abs/2607.26777 |
| RExBench | v3, 21 Apr 2026 | https://arxiv.org/abs/2506.22598 |
| DevBench / DevEval | v3, 14 Dec 2024 | https://arxiv.org/abs/2403.08604 |
| What Makes Software Issue Resolution Tasks Difficult for Agents? | 18 Aug 2026 | https://arxiv.org/abs/2608.18280 |

Seen only in search results or other papers' tables [unverified].

| Item | Where seen |
|---|---|
| NL2Repo-Bench numbers (https://arxiv.org/abs/2512.12730) | search snippet |
| SWE-smith PR-mirror details (https://arxiv.org/abs/2504.21798) | local RELATED_WORK.md + search snippet |
| SWE-Next (https://arxiv.org/abs/2603.20691), SWE-at-Scale (https://arxiv.org/abs/2610.21359), SWE-NFI (https://arxiv.org/abs/2607.27409), SWE-Cycle (https://arxiv.org/abs/2605.13139) | search result titles |
| CCBench, SWE-STEPS, SlopCodeBench, EvoCode-Bench, EvoWeb | named in FeatureArc's comparison table |
| SWE-Together, Asuka-Bench, LoopsBench | named in FeatureLoop's comparison table |
| SWE-bench Pro 89.9% (Claude Opus 5.5) vendor-scaffold figure | third-party aggregator pages via search |
| "18–22% of SWE-bench instances are feature requests" | search snippet attributed to the FeatureBench paper |

### Known inconsistencies inside the sources

- FeatBench: per-repository counts sum to 159, the paper states 157 (https://arxiv.org/html/2509.22237v2).
- SWE-Dev: abstract v1 reports 22.45% Pass@3 on hard for Claude-3.7-Sonnet; v3 reports 22.51% Pass@1 and 56.44% with OpenHands. Tests per task: Table 5 says 4.29 on the hard split, the appendix says "at least 5" (https://arxiv.org/html/2505.16975v3).
- SWE-bench Pro: the paper's conclusion cites "a 23% success rate" while its tables show 25.9% (capped run) and 43.6% (uncapped) (https://arxiv.org/html/2509.16941v2).
- SWE-PolyBench: category counts sum to 2,097 of 2,110; PB500 is described as 40/40/20 but tabulated as 51.0/36.8/12.2 (https://arxiv.org/html/2504.08703v1).
- SWE-EVO: v2 reported GPT-5 at 21% vs 65% on Verified; v6 reports gpt-5.4 at 25% as best while its table shows glm-4p7 at 39.58% under SWE-agent (https://arxiv.org/html/2512.18470v6).
- CooperBench: 652 tasks in the arXiv paper vs 600 on the ICLR listing; "34 feature pools" vs "52 task sets" inside the paper (https://arxiv.org/html/2601.13295v1).
- FEA-Bench venue: the arXiv page states none; a Microsoft Research listing says ACL 2025 (search snippet).
