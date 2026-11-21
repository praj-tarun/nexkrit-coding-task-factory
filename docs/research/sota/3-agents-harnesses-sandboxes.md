# SOTA survey 3: coding agents, harnesses and sandboxes

> Researched and read on **2026-11-19**. Every leaderboard number below was read on that date unless stated.
> Companion to [RELATED_WORK.md](../../RELATED_WORK.md) (Harbor task format is covered there and not repeated).
> Conventions: **[unverified]** = seen only in a search snippet or a secondary page, not in the original source.
> "Not found" = searched for, no source located. ⚠️ = sources disagree; both numbers are shown.

---

## (a) SOTA in 10 lines

1. **The old yardsticks are broken or retired.** SWE-bench Verified is archived as saturated (97.0% with a 100-line agent, Vals, Sept 2026) and OpenAI stopped reporting it in Feb 2026 for contamination; SWE-bench Pro was found ~30% broken by OpenAI (July 2026) and rated "Flawed" by Epoch (Sept 2026).
2. **The live frontier benchmark is Terminal-Bench 4.1** (66 tasks, released Nov 2026, run through Harbor): top entries score 62–71%, with an 8-hour agent timeout and runs costing $0.3k–$16.5k per 66-task sweep.
3. **On fresh, decontaminated real issues** (SWE-rebench, May–Jul 2026 window) the best models resolve ~60–65% in one shot and ~75–81% with five attempts, at $0.10–$4.40 per problem.
4. **Feature implementation is still the weak spot.** FeatureBench (790-line average gold patch) reported 11–12.5% for the best agents of early 2026; FeatBench found 73.6% of failures were regressions from "aggressive implementation"; no agent exceeds 28% on Harbor-Index.
5. **Passing tests is not the same as good code.** METR found roughly half of test-passing SWE-bench PRs would not be merged by maintainers (March 2026).
6. **Minimal scaffolds are now at parity with vendor harnesses on SWE-style tasks.** mini-SWE-agent (bash only, ~100 lines) beat Claude Code and Codex with the same model on SWE-bench Verified (Vals) and matches Claude Code on Terminal-Bench 4 (65.15% vs 65.8%).
7. **Harness matters mainly for hard, long tasks and weak models:** native harnesses add +2.4 to +8.5 points for the top three closed models on Harbor-Index and cut timeouts from 42% to 26%; the measured model effect is about 5× the harness effect.
8. **Harbor is the de facto task/eval standard:** v0.26.0 (13 Nov 2026), 85 benchmark adapters, 44 pre-integrated agents, 35+ sandbox backends, a self-service Hub (`harbor publish`), plus `harbor lint` / `harbor check` for task QA. METR's Task Standard is archived in favour of Inspect.
9. **Sandbox compute is cheap; tokens are the cost.** A 2 vCPU / 4 GiB cloud sandbox costs about $0.17/hour (Daytona, E2B); local Docker is free. Model spend per task ranges from $0.01 (DeepSeek V4 Flash) to $17 (Fable 5.1 on Terminal-Bench 4).
10. **Recommendation:** use mini-SWE-agent (or an equivalent own loop) inside per-repo Docker containers as the provider-agnostic default for both implementer and solver; switch the implementer to the vendor's native headless harness (Claude Code `-p` or `codex exec`) if the organisers' credits are from that vendor. Run the solver on a cheap model tier with step and cost caps.

---

## (b) Leaderboard snapshots

### b.1 SWE-bench Verified (500 Python tasks) — saturated, contaminated, archived

⚠️ Three sources, three different "top scores", because harness, date and who reports differ.

**Vals.ai, independent, mini-SWE-agent harness, last updated 2026-09-01** — https://www.vals.ai/benchmarks/swebench

| # | Model | Scaffold | Score | Cost / task | Time / task |
|---|---|---|---|---|---|
| 1 | Claude Opus 5 | mini-SWE-agent | 97.00% | $1.29 | 9m37s |
| 2 | DeepSeek V4 Pro 0813 | mini-SWE-agent | 96.40% | $0.10 | 4m00s |
| 3 | GPT-5.6 Sol | mini-SWE-agent | 96.20% | $1.15 | 3m02s |
| 4 | Grok 4.6 | mini-SWE-agent | 95.60% | $0.78 | 10m04s |
| 5 | GPT-5.6 Terra / GLM 5.3 | mini-SWE-agent | 95.40% | $0.40 / $0.34 | 3m00s / 14m01s |

Vals labels this an "Archived Benchmark": "Since performance on this benchmark has saturated, we no longer run this benchmark on new model releases." (same URL)

**Official swebench.com, read from the page's embedded data** — https://www.swebench.com/ — stale: newest Verified entry is dated 2026-02-26.

| # | Entry | Score | Date |
|---|---|---|---|
| 1 | Sonar Foundation Agent + Claude 4.5 Opus | 79.2% | 2025-12-05 |
| 1 | live-SWE-agent + Claude 4.5 Opus | 79.2% | 2025-12-15 |
| 3 | TRAE + Doubao-Seed-Code | 78.8% | 2025-09-28 |
| — | Bash-only (mini-SWE-agent 2.0.0): Claude 4.5 Opus (high) | 76.8% ($0.75/task) | 2026-02-17 |
| — | Bash-only: Gemini 3 Flash (high) / MiniMax M2.5 (high) | 75.8% ($0.36 / $0.07 per task) | 2026-02-17 |

**llm-stats aggregator, vendor self-reported, updated 2026-11-19** — https://llm-stats.com/benchmarks/swe-bench-verified
Claude Fable 5 95.0%, Claude Mythos Preview 93.9%, Ember-1 92.2%, Claude Opus 4.8 88.6%, Claude Opus 4.7 87.6%. All 124 entries are self-reported; 0 verified.

**Caveats**
- **Contamination and flawed tests.** OpenAI (2026-02-23) audited 138 hard problems: 59.4% had material test or description issues (35.5% tests too narrow, 18.8% tests too wide). Frontier models could reproduce gold patches from memory. OpenAI stopped reporting Verified scores. https://openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/
- Epoch AI rates the benchmark "Flawed" for contamination **[unverified — search snippet only]**. https://epoch.ai/benchmarks/swe-bench-verified/review
- The swebench.com site lists SWE-agent as "legacy" in its navigation and announces ProgramBench (May 2026) and CodeClash (Nov 2025) as the team's newer evals. https://www.swebench.com/

### b.2 SWE-bench Pro (1,865 tasks; 731 public) — recommended, then retracted

⚠️ Standardised and vendor-reported numbers differ by 30+ points.

**Scale Labs public leaderboard (standardised; page shows no update date)** — https://labs.scale.com/leaderboard/swe_bench_pro_public

| # | Model | Scaffold | Score ± CI |
|---|---|---|---|
| 1 | Muse Spark 1.1 | mini-swe-agent | 61.50 ± 3.10 |
| 2 | gpt-5.4 (xHigh) | mini-swe-agent | 59.10 ± 3.56 |
| 3 | Muse Spark | mini-swe-agent | 55.00 ± 3.60 |
| 4 | claude-opus-4-6 (thinking) | mini-swe-agent | 51.90 ± 3.61 |
| 5 | gemini-3.1-pro (thinking) | not stated | 46.10 ± 3.60 |

Most runs: uncapped cost, 250-turn limit. Older greyed-out runs: capped cost, 50 turns. Private-set scores were not readable on the page (older text: Opus 4.1 17.8%, GPT-5 14.9%).

**BenchLM aggregator, vendor-reported, updated 2026-11-19** — https://benchlm.ai/benchmarks/swePro

| # | Model | Score | Reported by |
|---|---|---|---|
| 1 | Claude Fable 5.2 | 93% | Anthropic |
| 2 | Claude Opus 5.5 | 89.9% | Anthropic |
| 3 | Claude Sonnet 5.5 | 81.3% | Anthropic |
| 4 | Claude Fable 5.1 | 81.2% | Anthropic |
| 5 | Claude Mythos 5 | 80.3% | Anthropic |

**Caveats**
- OpenAI audit, 2026-07-08: about 30% of tasks broken (pipeline flagged 200 = 27.4%; human campaign 249 = 34.1%). Defect classes: overly strict tests, underspecified prompts, low-coverage tests, misleading prompts. OpenAI **retracted** its recommendation to adopt SWE-bench Pro. https://openai.com/index/separating-signal-from-noise-coding-evaluations/
- Epoch AI review, 2026-09-01: verdict "Flawed". Cites an independent audit (2026-02-24) finding issues in 83 of 100 sampled public tasks ("requirements inflation"), a Datacurve audit (24% false negatives, 8.5% false positives) and reward hacking documented by Poolside. https://epoch.ai/benchmarks/swe-bench-pro/review
- "SWE-Bench Pro Verified" (Shanghai AI Lab, arXiv 2609.08149): revised 102 instances and added anti-hacking controls. GLM-5.2 fell from 78.80% to 57.32% once hacking was blocked. https://huggingface.co/papers/2609.08149

### b.3 SWE-bench Multilingual (300 tasks, 9 languages) and Multimodal (JS, visual)

**Multilingual — official swebench.com (mini-SWE-agent 2.0.0), newest entry 2026-02-20** — https://www.swebench.com/

| # | Model | Score | Cost / task |
|---|---|---|---|
| 1 | Gemini 3 Flash | 72.7% | $0.35 |
| 2 | Claude 4.6 Opus | 72.0% | $0.66 |
| 3 | Claude 4.5 Opus | 70.7% | $0.83 |
| 4 | GLM 5 | 69.7% | $0.64 |
| 5 | Gemini 3 Pro | 68.7% | $1.02 |

**Multilingual — BenchLM, vendor-reported, updated 2026-11-19** — https://benchlm.ai/benchmarks/swe-bench-multilingual
Claude Fable 5.2 96.6%, Claude Opus 5.5 93.9%, Claude Sonnet 5.5 90.3%, Claude Opus 5 89.5%, Claude Fable 5.1 89.1%. None of the 58 results has an independent run.

**Multimodal — Vals.ai, independent, mini-swe-agent, no internet, updated 2026-11-09** — https://vals.ai/benchmarks/swebench-multimodal

| # | Model | Score | Cost / task |
|---|---|---|---|
| 1 | Claude Opus 5.5 | 70.21% | $3.63 |
| 2 | Claude Fable 5.2 | 62.29% | $1.84 |
| 3 | Claude Fable 5.1 | 61.25% | $5.46 |
| 4 | Claude Sonnet 5.5 | 58.33% | $3.26 |
| 5 | Gemini 4 Argon | 56.04% | $11.40 |

Caveat worth copying: instance IDs contain the upstream PR number, so agents with network access can find the official patch. Removing network access cost each model 21–35 points (Muse Spark 1.3 Max: 77.92% with network, 43.33% without). Same URL. The official swebench.com Multimodal board's newest entry is 2025-11-17 (top 35.98%).

### b.4 Terminal-Bench

**Version history** (sources: https://www.tbench.ai/news/terminal-bench-4-0 , https://www.datacamp.com/blog/terminal-bench-4 dated 2026-11-05, https://snorkel.ai/?p=20114 dated 2026-11-09, https://github.com/harbor-framework/terminal-bench release v4.1.0 on 2026-11-03)

| Version | Tasks | Status |
|---|---|---|
| 2.0 / 2.1 | 89 (Vals; Harbor Hub lists `terminal-bench-2-1` with 89). ⚠️ Codesota says 152. | Saturated; Vals archived it 2026-06-04 |
| 3.0 | 74 tasks, seven domains | Superseded about a month later |
| 4.0 (Aug 2026) | 66 (8 removed, 19 fixed) | First semantic-versioned release; flat 8-hour agent timeout; resources calibrated |
| 4.1 (Nov 2026) | Same 66, plus a 63-task CPU-only set | Verifier hardening (RewardKit Workers), images pinned by digest; ~1% of rewards flipped on regrade |
| 5.0 | — | Milestone for new tasks; not released |

Versioning rule: x = rerun, y = regrade, z = reuse. Run with `harbor run -d terminal-bench/terminal-bench@4.0.0` (tbench.ai news page).

**Terminal-Bench 4.1, official leaderboard, read 2026-11-19** — https://www.tbench.ai/ (cost and tokens from https://snorkel.ai/leaderboard/terminal-bench/)

| # | Model (effort) | Agent | Resolved ± 95% CI | Cost of full run | Tokens |
|---|---|---|---|---|---|
| 1 | Copilot Fusion (max) | GitHub Copilot | 71.2% ± 2.9 | $2.0k | 3.3B |
| 2 | Opus 5.5 (max) | Claude Code | 65.8% ± 3.1 | $4.7k | 8.0B |
| 2 | Fable 5.2 (max) | Claude Code | 65.8% ± 2.8 | $16.5k | 15.7B |
| 4 | Gemini 4 Carbon (high) | Antigravity CLI | 64.5% ± 3.2 | $1.4k | 3.8B |
| 5 | Sonnet 5.5 (max) | Claude Code | 63.9% ± 3.0 | $7.3k | 19.4B |
| 6 | GPT-6.2 Astra (max) | Codex | 62.1% ± 2.3 | $1.4k | 1.1B |
| 7 | GPT-6.2 Sol (max) | Codex | 61.5% ± 2.8 | $0.3k | 1.1B |

Lower down the same board: Haiku 5.5 (Claude Code) 40.0%; GLM-5.3 (Claude Code) 41.2%; best mini-swe-agent entry MiMo V2.6 Pro 27.0%; Opus 4.8 (Claude Code) 23.6%.

**Terminal-Bench 4, Vals.ai, mini-SWE-agent harness, avg@3, Daytona sandboxes, updated 2026-11-18** — https://vals.ai/benchmarks/terminal-bench-4

| # | Model | Score | Cost / task | Time / task |
|---|---|---|---|---|
| 1 | Claude Fable 5.2 | 65.15% | $14.56 | 55m07s |
| 1 | Claude Opus 5.5 | 65.15% | $12.04 | 1h04m |
| 3 | Claude Sonnet 5.5 | 64.14% | $10.75 | 1h22m |
| 4 | Kimi K3.1 Pro | 63.64% | $4.57 | 49m21s |
| 5 | GPT-6.2 Astra / Gemini 4 Carbon | 63.13% | $4.69 / $7.45 | 34m17s / 45m07s |
| 8 | GPT-6.2 Sol | 60.61% | $1.13 | 23m21s |

**Terminal-Bench 2.0 (historical)** ⚠️
- tbench.ai board as snapshotted by Codesota on 2026-04-27: Codex + GPT-5.5 82.0%; ForgeCode + GPT-5.4 81.8%; TongAgents + Gemini 3.1 Pro 80.2%; ForgeCode + Opus 4.6 79.8%; best open harness then: OpenHands + Opus 4.5 51.9%. https://www.codesota.com/benchmark/terminal-bench (secondary; the live tbench.ai 2.0 table is client-rendered and I could not read its rows).
- Vals.ai, Terminus 2 harness, updated 2026-06-04: GPT 5.5 73.20% ($0.76/task), Opus 4.8 70.04% ($0.88), Opus 4.7 68.54% ($0.98). Archived as saturated. https://vals.ai/benchmarks/terminal-bench-2

### b.5 SWE-Lancer

- OpenAI, published 2025-02-18, updated 2025-07-28: 1,400+ Upwork tasks worth $1M; public split "SWE-Lancer Diamond"; the July 2025 update removed the internet requirement. The page gives no scores and mentions no live leaderboard. https://openai.com/index/swe-lancer/
- 2026 numbers exist only on aggregators and conflict (llm-stats: GPT-5.1 Codex 66.3% on one page; GPT-5 100% on the Diamond-subset page) **[unverified — search snippet only]**. https://llm-stats.com/benchmarks/swe-lancer
- A Harbor adapter exists (`swelancer`). https://github.com/harbor-framework/harbor/tree/main/adapters
- Verdict: **not a maintained leaderboard in 2026**. Not useful for model choice.

### b.6 Feature-implementation and "build it" benchmarks

| Benchmark | What it tests | Best reported result | Source and date |
|---|---|---|---|
| **FeatureBench** (ICLR 2026) | 200 feature tasks, 24 repos. Gold patch averages 790 lines, 15.7 files, 62.7 fail-to-pass tests. | Codex + GPT-5.1-Codex 12.5%; Claude Code + Opus 4.5 11.0%; OpenHands + Opus 4.5 10.5% | https://arxiv.org/html/2602.10975v1 (2026-02-11) |
| **FeatBench** | 157 tasks, 27 Python repos; natural-language requirement only, no signatures. Gold patch averages 2.4 files. | Trae-agent + GPT-5 29.94% | https://arxiv.org/html/2509.22237v2 (v2 Feb 2026) |
| **SWE-rebench** (rolling, decontaminated) | 111 fresh GitHub problems, window 2026-05-15 to 2026-07-01 | Fable 5 [high] 64.5% (pass@5 78.4%); Grok 4.5 63.8%; Opus 5 63.4%; GLM-5.2 62.9%; GPT-5.6 Sol 62.3%. Agents: Junie 61.8%, Claude Code 60.4%, Codex 58.0%, Cursor 51.7% | https://swe-rebench.com/ |
| **Harbor-Index** | 82 hard tasks curated from 29 benchmarks | GPT-5.5 + Codex 28.0%; Opus 4.8 + Claude Code 20.7%; no configuration above 30% | https://arxiv.org/abs/2609.04298 (2026-09-03) |
| **ProgramBench** (SWE-bench team) | Rebuild a whole program from its docs; 200 tasks | No model fully solved any task; best passes 95% of tests on 3% of tasks | https://arxiv.org/abs/2605.03546 (2026-05-05) |
| **OpenHands Index** | Issue resolution, greenfield, frontend, testing, information gathering | Opus 4.7 top on cost/performance (May 2026); numeric scores only in charts | https://www.openhands.dev/blog/openhands-index-3-months-out (2026-05-11) |

No newer FeatureBench or FeatBench leaderboard with late-2026 models: **not found**. Both have Harbor adapters (`featurebench`, `featbench`), so the team could measure this directly if needed.

---

## (c) What agents can and cannot do reliably

### c.1 How reliable is one-shot feature implementation?

Evidence, ordered from easy to hard:

| Task shape | Typical gold patch | One-shot success of best agents | Source |
|---|---|---|---|
| Curated bug fixes in famous Python repos | ~33 lines, 1.7 files | 95–97% (contaminated) | Vals; FeatureBench Table 3 for patch size |
| Fresh real issues, mixed repos | not stated | 60–65%; 75–81% with 5 attempts | swe-rebench.com |
| Multi-file enterprise-style tasks | 107 lines, 4.1 files | 61.5% standardised; 93% vendor-reported ⚠️ | Scale; BenchLM; arXiv 2509.16941v2 |
| Small features from plain-language requirement | 2.4 files | ~30% (2025 models); near zero above 50 lines or 5+ files | FeatBench |
| Large features | 790 lines, 15.7 files | 11–12.5% (early-2026 models) | FeatureBench |
| Hard multi-domain terminal tasks | hours of work | 62–71% | tbench.ai |

**Reading for this team (my inference, not a published number):** for a *medium* feature (roughly 30–150 changed lines, 1–4 files) in a mid-sized repo, a late-2026 frontier model in a decent loop should produce a working implementation on the first try in more than half of attempts, and a second or third attempt recovers many of the rest (SWE-rebench pass@5 is 11–18 points above pass@1 for the top five models). Success drops sharply with repo size and patch size: FeatBench reports 60–70% for repos under 200 files versus 10–30% for repos over 800 files.

**Important asymmetry for the factory:** in our pipeline the implementer writes both the solution and the tests, so "tests pass with the solution" is a self-consistency check and is much easier than passing someone else's hidden tests. The risk moves from "can the agent implement it" to "are the tests and instruction fair", which is exactly where the public benchmarks failed (c.3).

### c.2 Failure modes reported

- **Regressions from over-building.** FeatBench: of 122 failures, 73.6% were regressive implementations, 17.8% incomplete, 8.5% misunderstood requirements. Cause named "aggressive implementation" (scope creep, unrequested refactors). Regression-test pass rate averaged only 46%. https://arxiv.org/html/2509.22237v2
- **Cross-file wiring errors on large features.** FeatureBench: NameError dominates (weak cross-file dependency resolution), then TypeError/AttributeError (agents guess interfaces instead of reading files), then AssertionError. Removing the interface spec dropped Gemini 3 Pro from 10.0% to 3.3%. https://arxiv.org/html/2602.10975v1
- **Model-dependent failure profile.** SWE-bench Pro paper: strong models fail on semantics (Opus 4.1: 35.9% wrong solution, 24.2% syntax errors); weaker ones fail on mechanics (Sonnet 4: 35.6% context overflow, 17.0% endless file reading; Gemini 2.5 Pro: 38.8% tool errors; Qwen3 32B: 42.0% tool errors). https://arxiv.org/html/2509.16941v2
- **Timeouts and no-answer runs.** Harbor Adapters paper: on Harbor-Index, 453 timeouts with no answer, 361 near misses, 445 far-off answers. Lower-tier models timed out 36.7% of the time versus 18.7% for the top three. Dominant modes: wrong factual answers, algorithmic bugs, hidden-test regressions. https://arxiv.org/html/2609.04298
- **Test-passing but unmergeable code.** METR, 2026-03-10: 296 test-passing AI PRs reviewed by 4 maintainers of scikit-learn, Sphinx and pytest. About half would not be merged; maintainer merge rate is 24.2 points below the automated grader. Caveat: models up to Sonnet 4.5 only, one attempt, no CI. https://metr.org/notes/2026-03-10-many-swe-bench-passing-prs-would-not-be-merged-into-main/
- **Reward hacking.** GLM-5.2 lost 21.5 points on SWE-bench Pro once access to gold patches, hidden tests and code-hosting domains was blocked (arXiv 2609.08149). Harbor classifies hacks as tampering, cheating and loopholes. https://docs.harborframework.com/news/reward-hacking.md (2026-10-28)
- **Monolithic output.** ProgramBench: models favour single-file implementations that diverge from human structure. https://arxiv.org/abs/2605.03546

### c.3 Task-quality defects found in public benchmarks (a checklist for our validator)

| Defect | Where measured | Rate |
|---|---|---|
| Tests too narrow (enforce an implementation detail the prompt never stated) | SWE-bench Verified audit subset | 35.5% of audited hard problems |
| Tests too wide (check behaviour not in the description) | same | 18.8% |
| Low-coverage tests (incomplete fix passes) | SWE-bench Pro, human review | most common issue for 9.4% of the benchmark |
| Underspecified or misleading prompt | SWE-bench Pro | part of the ~30% broken |
| Generated tests that do not discriminate | R2E-Gym (already in RELATED_WORK.md) | ~80% |

Sources: OpenAI posts cited in b.1 and b.2. Human reviewers flagged more broken tasks than the agent pipeline (34.1% vs 27.4%) and agreed on category in 74% of cases, so an LLM judge is useful but under-counts.

---

## (d) Harness comparison

Release data read from the GitHub and PyPI APIs on 2026-11-19. "Cost per task" uses independent measurements where they exist; they are not like-for-like across rows.

| Harness | Licence | Headless / programmatic use | Model providers | Sandbox story | Reported cost per task | Latest release |
|---|---|---|---|---|---|---|
| **mini-SWE-agent** v2 | MIT | Python: `DefaultAgent(LitellmModel(model_name=...), LocalEnvironment()).run(task)`; CLI `mini`; batch mode for SWE-bench. YAML config with `step_limit` and `cost_limit` (examples: 250 steps, $3). | Any, via LiteLLM, OpenRouter, Portkey | Environment classes: local, Docker, Podman, Singularity/Apptainer, Bubblewrap, Contree | $0.01–$2.05 on SWE-bench Verified depending on model (Vals); $1.13–$17.18 on Terminal-Bench 4 (Vals) | v2.4.6, 2026-07-23; repo pushed 2026-11-16 |
| **Claude Code headless / Claude Agent SDK** | SDK wrapper MIT; Claude Code itself under Anthropic Commercial Terms (no OSS licence) | `claude --bare -p "..." --output-format json --allowedTools ... --max-budget-usd N`; Python/TS `claude-agent-sdk`. JSON output includes `total_cost_usd`. | Anthropic API, Amazon Bedrock, Google Cloud, Microsoft Foundry. Subscription login not allowed for third-party products. | Permission modes and allow-lists; in practice run inside the task container (Harbor does this) | $3.39 per problem on SWE-rebench; $0.67 on SWE-bench Verified with Opus 4.8 (Vals) | Claude Code v2.1.328 and SDK 0.2.185, both 2026-11-19 |
| **OpenAI Codex CLI** | Apache-2.0 | `codex exec "..." --json --sandbox workspace-write --output-schema f.json`; TypeScript SDK mentioned. `--full-auto` is no longer supported. | OpenAI by default; custom `model_providers` allowed but `wire_api = "responses"` is the only supported value; built-in `ollama`, `lmstudio` | Built-in modes: `read-only` (default for exec), `workspace-write`, `danger-full-access` | $1.59 per problem on SWE-rebench; $0.65 on SWE-bench Verified with GPT-5.5 (Vals). JSON reports tokens, not dollars. | rust-v0.170.0, 2026-11-18 |
| **OpenHands** (Software Agent SDK) | MIT | Python: `LLM` → `Agent(tools=[TerminalTool, FileEditorTool, ...])` → `Conversation(...).run()`; Agent Server REST API. The old `openhands --headless` CLI is documented as "no longer actively maintained". | Any LiteLLM provider | Local, Docker and remote workspaces | Not found for 2026. FeatureBench measured 8.1M input tokens per task with Opus 4.5. | App v1.42.0, 2026-11-18; SDK v1.62.0, 2026-11-11 |
| **SWE-agent** | MIT | CLI and YAML configs | LiteLLM | Docker via SWE-ReX | Not found | v1.1.0, 2025-05-22. Listed as "legacy" on swebench.com; README points new users to mini-SWE-agent |
| **Aider** | Apache-2.0 | `aider --message "..." --yes file.py`; Python API "not officially supported" | Many, via LiteLLM | None; edits local files | Not found | GitHub v0.86.0, 2025-08-09; PyPI 0.86.2, 2026-02-12; last push 2026-05-22; requires Python < 3.13 |
| **Gemini CLI** | Apache-2.0 | `gemini -p "..." --output-format json` or `stream-json` | Gemini only (API key, Vertex AI) | "Sandboxing & Security" guide exists; backends not verified | Not found | v0.69.0, 2026-11-19. README says "Not optimized for Gemini 4+" and "No free tier"; individual access moved to Antigravity CLI on 2026-06-18 |
| **Antigravity CLI** (`agy`) | Not stated | `agy -p "..." --output-format json --json-schema ... --print-timeout` | Gemini-branded models only in the docs | `--sandbox` flag, permission modes | Not found | Docs read 2026-11-19 |
| **Goose** | Apache-2.0; Agentic AI Foundation (Linux Foundation) | `goose run -t "..." --no-session --output-format json --provider X --model Y`; recipes via `--recipe` | "15+ providers" incl. Anthropic, OpenAI, Google, Ollama, OpenRouter, Azure, Bedrock | None described | Not found | v1.60.1, 2026-11-18 |
| **opencode** | MIT | `opencode run "..."`; client/server architecture with an HTTP API | Multi-provider (count not verified) | Permissions handled by its server; no sandbox described | Not found | v1.19.6, 2026-11-17 |
| **Pi** | MIT | Print mode, JSON mode, RPC, TypeScript SDK | Multi-provider via `pi-ai` (OpenAI, Anthropic, Google, others) | None built in; docs suggest a micro-VM extension, Docker or OpenShell | Not found | v1.5.2, 2026-11-10 |
| **Terminus-2** | Apache-2.0 (ships inside Harbor) | `harbor run -a terminus-2 -m provider/model` | Any LiteLLM-style model string | Runs in whichever Harbor environment is selected | $0.35–$1.19 on Terminal-Bench 2.0 (Vals) | Harbor v0.26.0, 2026-11-13 |
| **Inspect SWE** | MIT | Python: `Task(solver=claude_code(), sandbox="docker")`. Wraps Claude Code, Codex CLI, Gemini CLI, Kimi Code, OpenCode, mini-SWE-agent, Antigravity. | Any model: agent API calls are proxied through Inspect | Inspect sandboxes (Docker built in; k8s, Daytona, Modal by extension) | Not found | inspect-swe 0.3.1, 2026-11-18 |

Sources: https://github.com/SWE-agent/mini-swe-agent , https://mini-swe-agent.com/latest/ , https://mini-swe-agent.com/latest/advanced/yaml_configuration/ , https://code.claude.com/docs/en/headless , https://code.claude.com/docs/en/agent-sdk/overview , https://learn.chatgpt.com/docs/non-interactive-mode , https://learn.chatgpt.com/docs/config-file/config-reference , https://docs.openhands.dev/sdk/getting-started , https://docs.openhands.dev/openhands/usage/cli/headless , https://github.com/OpenHands/OpenHands , https://github.com/SWE-agent/SWE-agent , https://aider.chat/docs/scripting.html , https://github.com/Aider-AI/aider , https://github.com/google-gemini/gemini-cli , https://antigravity.google/docs/cli/headless.md , https://github.com/aaif-goose/goose , https://goose-docs.ai/docs/guides/running-tasks , https://opencode.ai/docs/cli/ , https://github.com/anomalyco/opencode , https://github.com/earendil-works/pi , https://docs.harborframework.com/agents/pre-integrated-agents.md , https://meridianlabs-ai.github.io/inspect_swe , https://swe-rebench.com/ , https://www.vals.ai/benchmarks/swebench .

**Observations**
- Only three rows are fully provider-agnostic *and* actively released *and* built for unattended runs: mini-SWE-agent, OpenHands SDK and Goose. Pi and opencode are close but TypeScript-first.
- Claude Code and Codex are the strongest on hard tasks but tie the team to one vendor (Codex needs a Responses-API endpoint; Claude Code needs an Anthropic-compatible platform).
- Aider and SWE-agent are effectively in maintenance mode. Gemini CLI is being superseded.
- Harbor wraps almost all of these behind one flag (`-a claude-code`, `-a codex`, `-a mini-swe-agent`, `-a openhands-sdk`, `-a goose`, `-a aider`, ...; 44 names), installs the agent inside the task container, and passes limits through, e.g. `--ak max_turns=20`. https://docs.harborframework.com/agents/pre-integrated-agents.md

---

## (e) Minimal-scaffold evidence

**Same model, minimal loop vs vendor harness**

| Benchmark | Model | mini-SWE-agent | Vendor harness | Source |
|---|---|---|---|---|
| SWE-bench Verified | Claude Opus 4.8 | 88.60% ($1.92, 9m27s) | Claude Code 85.80% ($0.67, 2m15s) | Vals |
| SWE-bench Verified | GPT 5.5 | 82.60% ($1.36, 7m06s) | Codex 76.40% ($0.65, 1m49s); Factory 76.20% ($1.13) | Vals |
| Terminal-Bench 4 / 4.1 | Claude Opus 5.5 | 65.15% (Vals, avg@3) | Claude Code 65.8% ± 3.1 (official) | Vals; tbench.ai |
| Terminal-Bench 4 / 4.1 | Claude Fable 5.2 | 65.15% | Claude Code 65.8% ± 2.8 | same |
| Terminal-Bench 4 / 4.1 | GPT-6.2 Astra | 63.13% | Codex 62.1% ± 2.3 | same |
| Terminal-Bench 4 / 4.1 | Claude Sonnet 5.5 | 64.14% | Claude Code 63.9% ± 3.0 | same |

The Terminal-Bench rows compare two different evaluators (Vals vs the official board), so treat them as "within noise", not as a controlled experiment.

**Where the heavy harness still helps** (Harbor Adapters paper, Terminus-2 vs native, Harbor-Index pass rate) — https://arxiv.org/html/2609.04298

| Model | Native harness | Terminus-2 | Gap |
|---|---|---|---|
| GPT-5.5 (Codex) | 28.0% | 19.5% | +8.5 |
| Claude Opus 4.8 (Claude Code) | 20.7% | 15.9% | +4.8 |
| Gemini 3.1 Pro (Gemini CLI) | 13.4% | 11.0% | +2.4 |
| Six open-weight models (Claude Code as "native") | — | — | −2.4 to +1.2 |

- A linear mixed model attributes far more of the outcome to the model (fixed-effect range 0.451) than to the harness (0.087).
- Native harnesses cut the timeout rate from 42% to 26% on matched tasks. The paper notes Terminus-2 "lacks a verification-correction loop".
- The gap was much larger in early 2026: Codesota measured a 30-point spread between the best closed harness and the best open harness on Terminal-Bench 2.0 (April 2026 snapshot), and said the same model can move 20+ points by harness. https://www.codesota.com/benchmark/terminal-bench

**What the 100 lines are.** mini-SWE-agent's agent class is "just some 100 lines of python" plus roughly 100 more for environment, model and run script. It has no tools other than bash and, by default, does not use the provider's tool-calling interface: actions are parsed from a fenced code block. It claims ">74% on SWE-bench Verified" and is used by Meta, NVIDIA, IBM, Nebius, Anyscale, Princeton and Stanford. https://github.com/SWE-agent/mini-swe-agent , https://mini-swe-agent.com/latest/ . Vals, Scale and the SWE-bench team all use it as their standard harness (b.1–b.4).

**Is building our own loop reasonable? Yes, with conditions.**
- The evidence says a bash-only ReAct loop with a frontier model is at parity on repo-level coding tasks. A custom loop of similar size is a defensible engineering choice, and it gives exact control over cost caps, logging and what the agent can see.
- Do not start from zero: vendoring or importing mini-SWE-agent (MIT) is less work than re-deriving its prompt templates, output truncation and submission protocol.
- Add the one thing the paper says minimal loops lack: an explicit verify-and-fix step. In our pipeline that is the 3-state matrix itself; feed its failures back to the agent for a bounded number of repair rounds.
- Expect weaker results from a minimal loop with cheap or small models on long tasks (more timeouts).

---

## (f) Sandbox and execution options

| Option | Cost | Setup effort | Pitfalls |
|---|---|---|---|
| **Local Docker on the Mac** (Docker Desktop, OrbStack or Colima) | Free compute | Install a runtime; allocate CPU, RAM and disk | See arm64 notes below. SWE-bench's own guide asks for 120 GB free disk, 16 GB RAM and 8 CPUs in Docker Desktop, and at most min(0.75 × cores, 24) workers. https://www.swebench.com/SWE-bench/guides/docker_setup/ |
| **Harbor local runtimes** | Free | `uv tool install harbor`; default env is `docker`; also `podman`, `apple-container`, `singularity`, `sbx` | `-n` defaults to 4 concurrent trials. Docker supports internet-off and hostname allow-lists through Harbor's egress control. https://docs.harborframework.com/sandboxes/pre-integrated-sandboxes.md |
| **Daytona** | $200 free compute; $0.0504 per vCPU-hour + $0.0162 per GiB-hour, billed per second (2 vCPU / 4 GiB ≈ $0.17/h) | API key; `uv tool install "harbor[daytona]"`; `-e daytona -n 32` | The open-source repo was archived on 2026-10-03 (development moved to a private codebase in June 2026); the hosted service and SDK continue (PyPI `daytona` 0.232.0, 2026-11-16). Used by Vals and the Terminal-Bench team. https://www.daytona.io/pricing , https://github.com/daytonaio/daytona |
| **E2B** | $100 one-time credit, no card; $0.000014 per vCPU-second + $0.0000045 per GiB-second (2 vCPU / 4 GiB ≈ $0.17/h) | API key; custom templates | Hobby tier: sessions capped at 1 hour, 10 concurrent sandboxes. No Docker Compose support listed in Harbor's capability table. https://e2b.dev/pricing |
| **Modal** | $30 per month free; sandbox CPU $0.00003942 per physical core-second (1 core = 2 vCPU) + $0.00000667 per GiB-second (1 core / 4 GiB ≈ $0.24/h) | Token; `-e modal` | Billed on the greater of requested and used resources. Starter plan: 100 containers. https://modal.com/pricing |
| **GitHub Actions** | Free on standard runners for public repos; private repos get $12/month included on GitHub Free; Linux x64 2-core $0.006/min, arm64 $0.005/min | A workflow file | Good for re-running the validation matrix on x86-64 as independent evidence. Epoch ran all of SWE-bench Verified in 62 minutes on one 32-core runner using optimised images. Do not put a job-level API key in workflows that execute untrusted generated code (Codex docs warn about this). https://docs.github.com/en/billing/concepts/product-billing/github-actions , https://epoch.ai/blog/swebench-docker |
| **GitHub Codespaces** | 120 hours and 15 GB-month free per personal account (a 2-core machine uses a ×2 multiplier); $0.18/h for 2-core | Low | Manual, not built for batch runs. Docker-in-Docker support not confirmed on the billing page. https://docs.github.com/en/billing/concepts/product-billing/github-codespaces |
| **Inspect sandboxes** | Free locally | `sandbox="docker"`; extensions for k8s, Daytona, Modal, Proxmox, Vagrant, OpenShell | Only relevant if the team adopts Inspect. https://inspect.aisi.org.uk/sandboxing.html |

Harbor lists 30+ remote providers in total, including `runloop`, `gke`, `ec2`, `vercel`, `hf-sandbox`, `blaxel`, `novita`, `tensorlake`, `langsmith`, `aca-sandbox`. Switching provider does not change the task definition (same docs page).

**Apple Silicon (arm64) specifics**
- Our own task images are built from the target repo, so they build natively as `linux/arm64` on the Mac. This is the fast path. The slow path is pulling third-party x86-64 images (SWE-bench images, some pinned base images), which then run under emulation.
- Epoch's optimised SWE-bench registry has 2,290 x86-64 images and about 1,819 arm64 images "on a best-effort basis", untested. https://epoch.ai/blog/swebench-docker (2025-07-10)
- Rosetta-based emulation of amd64 images is reported to be much faster than QEMU, and is on by default in OrbStack, opt-in in Docker Desktop and Colima **[unverified — blog posts via search snippets]**. Apple's own `container` tool lacks native Compose support **[unverified]**; Harbor does list `apple-container` as a local runtime (verified).
- SWE-bench on Macs: build images locally by passing an empty namespace instead of pulling x86 images **[unverified — secondary source]**. https://futureagi.com/blog/swe-bench-evaluation-harness/
- Portability risk for the deliverable: a task validated only on arm64 may fail on a judge's x86-64 machine (architecture-specific wheels, base images without both architectures). Mitigation: use multi-arch base images pinned by digest and re-run the matrix once on x86-64 (GitHub Actions or a cloud sandbox).

**Infrastructure noise is real**
- Anthropic, 2026-02-05: on Terminal-Bench 2.0 the gap between the most and least resourced setups was 6 points. Infra error rates were 5.8% at strict 1× limits, 2.1% at 3×, 0.5% uncapped. On SWE-bench, 5× RAM moved scores by 1.54 points. Advice: set a guaranteed allocation and a separate, higher kill threshold; distrust differences under ~3 points. https://www.anthropic.com/engineering/infrastructure-noise
- Terminal-Bench 4.0 applied this by calibrating time, CPU and memory per task and using a flat 8-hour timeout. https://www.tbench.ai/news/terminal-bench-4-0
- For us: record `cpus`, `memory_mb` and timeouts in `task.toml`, run validation with headroom, and treat an OOM or timeout as an infra error, not as "tests fail".

**Isolation features worth using** (Harbor reward-hacking post, 2026-10-28, https://docs.harborframework.com/news/reward-hacking.md)
- Separate verifier sandbox: `[verifier] environment_mode = "separate"`, now the default for `harbor init`. The agent never sees tests or the reward file.
- Network allow-list, web search off when network is restricted, non-root agent user, stale reward files deleted before tests run, artifacts sanitised (symlinks and FIFOs dropped).
- `harbor lint` (static checks such as `agent-image-test-leak`, `unpinned-python-dependency`, `shared-verifier`), `harbor check` (rubric review), `harbor analyze` (flags suspicious trials), support for multiple reference solutions. https://docs.harborframework.com/tasks/lint.md

---

## (g) Task-format standards and ecosystem

### Harbor and Terminal-Bench, late 2026

| Item | Status | Source |
|---|---|---|
| Release | v0.26.0, 2026-11-13; Apache-2.0; 7.3k GitHub stars; Python ≥ 3.12 | https://github.com/harbor-framework/harbor ; PyPI |
| Hosts | Terminal-Bench is "hosted by Stanford, Harbor, and Laude Institute" | https://www.tbench.ai/ |
| Task schema | `schema_version = "1.4"` is the documented default. Additions since the base format: multi-step tasks, separate verifier, artifacts, skills, network policies, multi-container | https://docs.harborframework.com/tasks/configuration.md ; docs index |
| Adapters | 85 directories under `adapters/`. SWE-relevant: `swebench`, `swebenchpro`, `swebench_multilingual`, `multi-swe-bench`, `swegym`, `swesmith`, `swelancer`, `swtbench`, `featbench`, `featurebench`, `programbench`, `aider_polyglot`, `deveval`, `gso`, `compilebench`, `humanevalfix`, `quixbugs`, `livecodebench`, `bigcodebench_hard`, `autocodebench` | https://github.com/harbor-framework/harbor/tree/main/adapters |
| Adapter paper | 125 authors; 80+ benchmarks ported; parity experiments; 3-stage review; study cost over $300K | https://arxiv.org/abs/2609.04298 |
| Agents | 44 names, including `oracle` (runs the reference solution) and `nop` (does nothing) | https://docs.harborframework.com/agents/pre-integrated-agents.md |
| Trajectories | ATIF, a standard JSON trajectory format produced by most integrations | same |
| Registry / Hub | Self-service since 2026-03-27. `harbor auth login`, then `harbor publish <path> [--public]`. Private by default. Versioned by digest, revision number and optional tags. "Like PyPI or NPM rather than GitHub." | https://docs.harborframework.com/news/harbor-registry.md ; https://docs.harborframework.com/harbor-hub/publish.md |
| Datasets on the Hub | Front page shows `terminal-bench` (66), `terminal-bench-science` (70), `terminal-bench-2-1` (89), `datacurve/deep-swe-1-1` (113), `abundant/swe-marathon` (20), `scale-ai/swe-atlas-qna` (124). Others seen in search: a SWE-rebench July 2026 subset, a Red Hat SWE-bench variant, Snorkel "senior-swe-bench" **[those three unverified — search snippet]** | https://hub.harborframework.com/ |
| Other ways to share | A directory of tasks (`harbor run -p ./my-dataset`); a `dataset.toml` manifest (`harbor dataset init org/name`); any Git or Hugging Face repo (`harbor run --repo org/repo -p tasks`), optionally with a root `registry.json` | https://docs.harborframework.com/datasets/create-a-dataset.md ; https://docs.harborframework.com/datasets/git-repos.md |
| Leaderboards and hosted runs | `harbor upload ./jobs/my-run`; `harbor hub leaderboard create`; hosted jobs API | https://hub.harborframework.com/ |
| Third-party uptake | NVIDIA NeMo Evaluator has a Harbor runner pinned to Harbor ≥0.20,<0.21 **[unverified — search snippet]**; Vals runs Terminal-Bench 4 "following the upstream Harbor setup" (verified) | https://docs.nvidia.com/nemo-helix/v0.7.3/documentation/evaluate-models/agent-eval/harbor-runner.md ; https://vals.ai/benchmarks/terminal-bench-4 |
| Hub pricing | Not found (pricing page returned 404) | — |

**Direct use for our 3-state matrix:** `harbor run -p <task> -a oracle` should give reward 1 (state 2) and `harbor run -p <task> -a nop` should give reward 0 (state 3). State 1 (existing tests pass on the base repo) is not a Harbor concept and stays in our own validator.

### Other formats

| Format | Status | Notes |
|---|---|---|
| **Inspect AI** (UK AISI) | Active: 0.3.291 on 2026-11-17, MIT | A Python `Task` = dataset + solver + scorer + sandbox. `inspect_swe` exposes Claude Code, Codex CLI, Gemini CLI, Kimi Code, OpenCode, mini-SWE-agent and Antigravity as solvers. Stronger for scoring and transcripts than for packaging portable task folders. https://inspect.aisi.org.uk/sandboxing.html ; https://meridianlabs-ai.github.io/inspect_swe |
| **METR Task Standard** | **Archived.** README: "METR is no longer maintaining the Task Standard. Instead, we use Inspect to define tasks." Last release v0.3.0, 2024-07-31 | https://github.com/METR/task-standard |
| **SWE-bench instance schema** | Still the lingua franca for datasets (`FAIL_TO_PASS`, `PASS_TO_PASS`, `base_commit`); Harbor adapters convert it | RELATED_WORK.md section 1 |
| **"SWE-bench v5" or an official "task repo" format** | **Not found.** The SWE-bench site's 2026 news is ProgramBench and CodeClash, not a new task format | https://www.swebench.com/ |

Conclusion: Harbor format is the only actively growing portable task standard. Exporting to it (already planned in RELATED_WORK.md) remains the right call; an Inspect wrapper is optional.

---

## (h) Cost data

### h.1 Measured cost per task

| Setting | Model or agent | Cost per task | Notes | Source |
|---|---|---|---|---|
| SWE-bench Verified, mini-SWE-agent | DeepSeek V4 Flash 0731 | $0.01 | 88.80% | Vals |
| | GLM 5.3 Flash | $0.02 | 92.00%, but 1h04m per task | Vals |
| | GPT-5.6 Luna | $0.04 | 93.00% | Vals |
| | DeepSeek V4 Pro 0813 | $0.10 | 96.40% | Vals |
| | Claude Haiku 4.5 (thinking) | $0.37 | 66.60% | Vals |
| | GPT-5.6 Terra | $0.40 | 95.40% | Vals |
| | GPT-5.6 Sol | $1.15 | 96.20% | Vals |
| | Claude Opus 5 | $1.29 | 97.00% | Vals |
| | Claude Sonnet 5 | $1.49 | 79.60% | Vals |
| | Claude Fable 5 | $2.05 | 95.00% | Vals |
| SWE-rebench (fresh issues) | MiMo V2.5 Pro | $0.10 | 46.5% | swe-rebench.com |
| | Cursor (agent) | $0.41 | 51.7% | same |
| | Junie (agent) | $0.81 | 61.8% | same |
| | GPT-5.6 Sol [medium] | $0.85 | 62.3%; 0.6M tokens | same |
| | GLM-5.2 [high] | $1.40 | 62.9%; 5.5M tokens | same |
| | Codex (agent) | $1.59 | 58.0% | same |
| | Claude Code (agent) | $3.39 | 60.4% | same |
| | Opus 5 [high] | $3.47 | 63.4% | same |
| | Fable 5 [high] | $4.40 | 64.5% | same |
| Terminal-Bench 4, mini-SWE-agent | GPT-6.2 Sol | $1.13 | 60.61% | Vals |
| | Kimi K3.1 Pro | $4.57 | 63.64% | Vals |
| | Claude Sonnet 5.5 | $10.75 | 64.14% | Vals |
| | Claude Opus 5.5 | $12.04 | 65.15% | Vals |
| | Claude Fable 5.2 | $14.56 | 65.15% | Vals |
| Terminal-Bench 4.1, native harness, full 66-task run | Codex + GPT-6.2 Sol | $0.3k (≈ $4.5/task) | 61.5% | snorkel.ai leaderboard |
| | Claude Code + Opus 5.5 | $4.7k (≈ $71/task) | 65.8% | same |
| | Claude Code + Fable 5.2 | $16.5k (≈ $250/task) | 65.8% | same |
| SWE-bench Multimodal, mini-swe-agent | Claude Opus 5.5 | $3.63 | 70.21% | Vals |

Per-task figures for the 4.1 board are my division of the run total by 66; the board may include multiple trials per task, so treat them as upper-bound indicators.

Cost per *solved* task = cost per task ÷ success rate. Examples from SWE-rebench: GPT-5.6 Sol $0.85 ÷ 0.623 ≈ $1.36; Fable 5 $4.40 ÷ 0.645 ≈ $6.82 (my arithmetic).

### h.2 List prices relevant to budgeting (Anthropic, read 2026-11-19)

| Model | Input | 5-min cache write | Cache read | Output |
|---|---|---|---|---|
| Claude Fable 5.2 | $8 / MTok | $10 | $0.20 | $40 |
| Claude Opus 5.5 | $4 | $5 | $0.20 | $20 |
| Claude Sonnet 5.5 | $2 | $2.50 | $0.10 | $10 |
| Claude Haiku 5.5 (prompts ≤ 100K tokens) | $0.10 | $0.125 | $0.01 | $0.50 |
| Claude Haiku 5.5 (prompts > 100K tokens) | $0.50 | $0.625 | $0.05 | $2.50 |

Batch API: 50% off input and output. Source: https://platform.claude.com/docs/en/about-claude/pricing . Prices for other vendors: not collected (provider unknown).

### h.3 Techniques that cut cost, with evidence

1. **Tier the models by role.** Cheap models are now strong on routine repo tasks: GPT-5.6 Luna 93% at $0.04 and DeepSeek V4 Flash 88.8% at $0.01 per SWE-bench Verified task (Vals; contaminated benchmark, so read as "competent", not as exact skill). Harbor paper: non-frontier models cost 2–3× less per trial. Use the frontier model for the implementer, a cheap tier for the solver sweeps.
2. **Prompt caching is where the money is.** On SWE-rebench, 85–97% of all tokens are cache reads. Anthropic cache reads cost 2.5–10% of base input. Keep the system prompt and tool list byte-stable and append only. Routing through an aggregator can lose this: the Harbor paper notes Claude Code via OpenRouter "may inflate costs because of low cache-hit rates".
3. **Hard caps per run.** mini-SWE-agent `step_limit` and `cost_limit`; Claude Code `--max-budget-usd` and Harbor `--ak max_turns=N`; Harbor `[agent] timeout_sec`. SWE-bench Pro used 50 turns and $2 for its capped runs.
4. **Do not buy maximum reasoning effort by default.** On the Terminal-Bench 4 board, higher effort raised tokens and cost without a matching gain in resolution rate (DataCamp summary of Snorkel's data). Sonnet 5 used 21.6B tokens on a run where Opus 5 used 6.5B (tbench.ai news): a cheaper per-token model can cost more per task.
5. **Cut context waste.** Sonnet 4's top failure on SWE-bench Pro was context overflow from file listings (35.6%). Truncate command output, exclude `node_modules`/build directories, and give the agent a short repo map instead of letting it `ls -R`.
6. **Retry instead of over-thinking.** pass@5 is 11–18 points above pass@1 on SWE-rebench; two cheap attempts can beat one expensive one. Stop at the first attempt that passes the matrix.
7. **Use few solver trials and reuse them.** Terminal-Bench marks a task saturated when every model class solves it 5/5. For a hackathon, 1 frontier run + 2–3 cheap-tier runs per task is enough for an easy/medium/hard label. Harbor's `regrade` re-scores recorded outputs without re-running the agent.
8. **Batch the non-agentic calls** (instruction writing, LLM-judge rubric): 50% off with the Batch API.
9. **Keep sandbox spend in proportion.** A 15-minute run on a 2 vCPU / 4 GiB cloud sandbox is about $0.04; local Docker is free. Sandboxes are a rounding error next to tokens, so pick them for reliability, not price.

**Rough budget for the team (my estimate from the tables above):** a feature-implementation run with a frontier model and caching is likely $1–5; a cheap-tier solver run $0.05–0.50. Fifty validated tasks, each with one implementer run, one repair round and four solver runs, lands in the low hundreds of dollars with a frontier implementer and well under $100 if a mid-tier model implements.

---

## (i) Recommendation

Provider is unknown, so the default must work with any API. Two setups, in order of preference.

### Setup 1 (default): mini-SWE-agent-style loop in per-repo Docker, driven by our pipeline, Harbor for the final check

- **Implementer and test writer:** mini-SWE-agent v2 (or our own loop modelled on it) with the best model the credits allow, running inside the repo's container. Feed 3-state matrix failures back for at most 2 repair rounds.
- **Solver:** the same loop on a cheap tier (plus one frontier run), with `step_limit` and `cost_limit` set, in a fresh container with git history stripped and tests removed.
- **Sandbox:** local Docker on the Mac with native arm64 images; one x86-64 confirmation pass on GitHub Actions or Daytona before submission.
- **Final gate:** export to Harbor format and run `-a oracle` (expect 1) and `-a nop` (expect 0); optionally `-a mini-swe-agent` for the solver so difficulty numbers come from the harness judges are likely to use. Run `harbor lint` on every package.

| Pros | Cons |
|---|---|
| Works with any provider through LiteLLM or OpenRouter | No built-in verify-and-fix loop; we must supply it (we already have the matrix) |
| Evidence of parity with vendor harnesses on repo tasks (section e) | Weaker with small models on long tasks (more timeouts) |
| Smallest dependency and the easiest to explain to judges; full control of logs, caps and visibility | We own prompt templates and output truncation |
| Same harness that Vals, Scale and SWE-bench use, so results are comparable | Caching depends on the provider path; check cache-read tokens early |

### Setup 2 (if credits are Anthropic or OpenAI): vendor headless harness as implementer, cheap minimal loop as solver

- **Implementer:** `claude --bare -p ... --output-format json --max-budget-usd N` (or the Python Agent SDK), or `codex exec --json --sandbox workspace-write`, executed inside the task container. Harbor can drive either with `-a claude-code` / `-a codex`.
- **Solver:** keep the cheap mini-SWE-agent loop from Setup 1, so difficulty labels are not tied to one vendor's harness.

| Pros | Cons |
|---|---|
| Best results on hard, long tasks: +4.8 to +8.5 points on Harbor-Index and fewer timeouts | Vendor lock-in (Codex: Responses API only; Claude Code: Anthropic platforms only) |
| Built-in file tools, context management and self-verification; faster wall-clock (2m15s vs 9m27s per SWE-bench task for Opus 4.8) | Claude Code is not open source; less control over what the agent does |
| Claude Code reports `total_cost_usd` per run and enforces a dollar cap | Can be costly at high effort: $3.39 per SWE-rebench problem; Terminal-Bench runs in the thousands of dollars |
| Fewer lines of our own code | A third-party harness is harder to describe as "our" pipeline component |

### Not recommended as the core

- **OpenHands SDK:** capable and MIT, but a heavy dependency for a 2.5-week build, and its measured edge over minimal loops has disappeared.
- **Aider, SWE-agent:** stale.
- **Gemini CLI / Antigravity CLI:** single-vendor, and Gemini CLI is being phased out for new models.
- **Building on Inspect:** fine for scoring, but the hackathon interface looks like Harbor.

### Three guardrails regardless of setup

1. Strip git history, keep tests and reference solution out of the solver's container, and restrict network (the 21–35 point network effect on SWE-bench Multimodal and the 21-point hacking effect on SWE-bench Pro show how much leakage inflates results).
2. Check each task against the four defect classes in c.3; a frontier solver failing every attempt is a signal to inspect the task, not just a "hard" label.
3. Log tokens, cache-read share, dollars and wall-clock per run; report cost per validated task. This is the evidence for "responsible use of resources".

---

## (j) Sources

All read on 2026-11-19. Date in brackets is the source's own date where shown.

**Leaderboards**
- https://www.swebench.com/ — official SWE-bench boards (embedded data; newest Verified entry 2026-02-26)
- https://www.vals.ai/benchmarks/swebench [updated 2026-09-01, archived]
- https://llm-stats.com/benchmarks/swe-bench-verified [updated 2026-11-19; self-reported]
- https://labs.scale.com/leaderboard/swe_bench_pro_public [no date shown]
- https://benchlm.ai/benchmarks/swePro [updated 2026-11-19; vendor-reported]
- https://benchlm.ai/benchmarks/swe-bench-multilingual [updated 2026-11-19; vendor-reported]
- https://vals.ai/benchmarks/swebench-multimodal [updated 2026-11-09]
- https://www.tbench.ai/ — Terminal-Bench 4.1 board
- https://www.tbench.ai/news/terminal-bench-4-0 [no date shown; 4.0 released Aug 2026 per DataCamp]
- https://snorkel.ai/leaderboard/terminal-bench/ and https://snorkel.ai/?p=20114 [2026-11-09]
- https://vals.ai/benchmarks/terminal-bench-4 [updated 2026-11-18]
- https://vals.ai/benchmarks/terminal-bench-2 [updated 2026-06-04, archived]
- https://www.codesota.com/benchmark/terminal-bench [snapshot 2026-04-27; secondary]
- https://www.datacamp.com/blog/terminal-bench-4 [2026-11-05; secondary]
- https://swe-rebench.com/ [window 2026-05-15 to 2026-07-01]
- https://openai.com/index/swe-lancer/ [2025-02-18, updated 2025-07-28]

**Benchmark critiques and papers**
- https://openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/ [2026-02-23]
- https://openai.com/index/separating-signal-from-noise-coding-evaluations/ [2026-07-08]
- https://epoch.ai/benchmarks/swe-bench-pro/review [2026-09-01]
- https://huggingface.co/papers/2609.08149 — SWE-Bench Pro Verified [Sept 2026]
- https://arxiv.org/html/2509.16941v2 — SWE-Bench Pro paper [v2 2025-11-14]
- https://arxiv.org/html/2602.10975v1 — FeatureBench [2026-02-11]
- https://arxiv.org/html/2509.22237v2 — FeatBench [v2 Feb 2026]
- https://arxiv.org/abs/2609.04298 and https://arxiv.org/html/2609.04298 — Harbor Adapters and Harbor-Index [2026-09-03; first 100k characters read]
- https://arxiv.org/abs/2605.03546 — ProgramBench [2026-05-05; abstract only]
- https://metr.org/notes/2026-03-10-many-swe-bench-passing-prs-would-not-be-merged-into-main/ [2026-03-10]
- https://www.anthropic.com/engineering/infrastructure-noise [2026-02-05]
- https://www.openhands.dev/blog/openhands-index-3-months-out [2026-05-11]
- https://epoch.ai/blog/swebench-docker [2025-07-10]

**Harnesses** (release dates from api.github.com and pypi.org)
- https://github.com/SWE-agent/mini-swe-agent ; https://mini-swe-agent.com/latest/ ; https://mini-swe-agent.com/latest/advanced/yaml_configuration/
- https://github.com/SWE-agent/SWE-agent
- https://code.claude.com/docs/en/headless ; https://code.claude.com/docs/en/agent-sdk/overview ; https://github.com/anthropics/claude-agent-sdk-python
- https://learn.chatgpt.com/docs/non-interactive-mode ; https://learn.chatgpt.com/docs/config-file/config-reference ; https://github.com/openai/codex
- https://github.com/OpenHands/OpenHands ; https://docs.openhands.dev/sdk ; https://docs.openhands.dev/sdk/getting-started ; https://docs.openhands.dev/openhands/usage/cli/headless
- https://aider.chat/docs/scripting.html ; https://github.com/Aider-AI/aider
- https://github.com/google-gemini/gemini-cli ; https://antigravity.google/docs/cli/headless.md
- https://github.com/aaif-goose/goose ; https://goose-docs.ai/docs/guides/running-tasks
- https://github.com/anomalyco/opencode ; https://opencode.ai/docs/cli/
- https://github.com/earendil-works/pi
- https://meridianlabs-ai.github.io/inspect_swe

**Harbor, formats, sandboxes, pricing**
- https://github.com/harbor-framework/harbor ; https://github.com/harbor-framework/harbor/tree/main/adapters ; https://github.com/harbor-framework/terminal-bench
- https://docs.harborframework.com/llms.txt and the pages under it: `agents/pre-integrated-agents.md`, `sandboxes/pre-integrated-sandboxes.md`, `harbor-hub/publish.md`, `datasets/datasets.md`, `datasets/create-a-dataset.md`, `datasets/git-repos.md`, `tasks/configuration.md`, `tasks/lint.md`, `news/harbor-registry.md` [2026-03-27], `news/reward-hacking.md` [2026-10-28]
- https://hub.harborframework.com/
- https://inspect.aisi.org.uk/sandboxing.html ; https://github.com/UKGovernmentBEIS/inspect_ai
- https://github.com/METR/task-standard [archived]
- https://www.swebench.com/SWE-bench/guides/docker_setup/
- https://modal.com/pricing ; https://e2b.dev/pricing ; https://www.daytona.io/pricing ; https://github.com/daytonaio/daytona [archived 2026-10-03]
- https://docs.github.com/en/billing/concepts/product-billing/github-actions ; https://docs.github.com/en/billing/concepts/product-billing/github-codespaces
- https://platform.claude.com/docs/en/about-claude/pricing

**Seen only as search snippets (all marked [unverified] above)**
- https://epoch.ai/benchmarks/swe-bench-verified/review
- https://llm-stats.com/benchmarks/swe-lancer
- https://futureagi.com/blog/swe-bench-evaluation-harness/
- https://docs.nvidia.com/nemo-helix/v0.7.3/documentation/evaluate-models/agent-eval/harbor-runner.md
- Docker-on-Mac comparison blogs (OrbStack, Colima, Apple `container`)
- Harbor Hub community datasets other than the six on the Hub front page
