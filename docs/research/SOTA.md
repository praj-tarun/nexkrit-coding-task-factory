# State of the art: automated coding-task generation (Nov 2026)

> **Version 2, 2026-11-19.** Rewritten after the Principal Investigator review ([REVIEW.md](REVIEW.md)) and
> the fact check against original sources ([VERIFIED.md](VERIFIED.md)). Version 1 overstated several
> novelty claims and misattributed some numbers; §11 lists what changed.
>
> Underlying reports, with every source URL, are in [sota/](sota/):
> [1 pipelines](sota/1-task-generation-pipelines.md) ·
> [2 feature benchmarks](sota/2-feature-task-benchmarks.md) ·
> [3 agents and harnesses](sota/3-agents-harnesses-sandboxes.md) ·
> [4 test quality](sota/4-test-generation-and-quality.md) ·
> [5 benchmark quality and self-improvement](sota/5-benchmark-quality-and-self-improvement.md) ·
> [6 Repo2RLEnv deep-dive](sota/6-repo2rlenv.md)
>
> **How far to trust this file.** Facts marked ✅ were re-read in the original source by the fact check.
> Everything else came through an automated page reader, often from partial reads. "Not found" means a
> search found nothing, not that nothing exists. This file supports choosing a direction. It does not
> support any sentence containing "first", "only", "nobody" or "proof".

---

## 1. What the research shows

1. **The field's flagship benchmarks failed audits this year.** ✅
   - Feb 2026: OpenAI stopped reporting SWE-bench Verified. In an audit of 138 problems that its o3 model
     did not consistently solve (not a random sample), 59.4% had material flaws in the tests or description.
   - Jul 2026: OpenAI retracted its recommendation of SWE-bench Pro, estimating about 30% of the public
     split broken. It named four defect classes: overly strict tests, underspecified prompts, low-coverage
     tests, misleading prompts.
2. **A fail-before / pass-after check is not enough.** ✅ In TestPrism, the same agent on the same 300 tasks
   scores 59.67% when tests only have to accept the reference, and 28.00% when they must also accept other
   valid implementations and reject invalid ones. Our 3-state matrix is the first kind of check. Other
   tools already run it (Change2Task, Harbor's `oracle` and `nop` agents).
3. **Removing a tested feature and asking for it back is standard practice.** Six groups do it across the
   reports (SWE-Flow, FeatureBench, SWE-Dev, Commit0, SWE-Nexus, SWE-Hub). FeatureBench shipped a
   "Universal Coding Data Factory" on 2026-10-30. ✅ Its one shipped adapter only masks existing Python
   code, but the factory accepts other adapters.
4. **Inventing features that never existed is being done, in several partial forms.** ✅
   - Repo2RLEnv `code_instruct` (Hugging Face, open source): automatic, publishes yield and cost, but writes
     a new stand-alone file and does not modify existing code.
   - Repo2RLEnv `extend` (added 2026-11-11): feature tasks that change an existing project and keep a
     regression set, but the feature comes from a recorded coding-agent session, not invention, and the test
     writer sees the reference. No published dataset or yield.
   - SWE-Future (Baidu): automatic, 60 feature tasks, no task-level yield, no solver results, no code found.
   - FeatureLoop (Tencent): agents write, humans decide; 123 candidates → 61 accepted.
   - TaskPilot (Microsoft): automatic, for training; generator code not released.
5. **Per-task evidence about test quality exists too.** ✅ Repo2RLEnv's quality loop gives each task one
   wrong-solution probe, one valid-alternative probe and a reviewed blind solver run. FeatureLoop runs both
   kinds of probe on selected tasks, with human review.
6. **A simple agent loop matches vendor tools on accuracy for bug-fix tasks, at a higher token cost.** ✅ On
   SWE-bench Verified (Vals), mini-SWE-agent matched or beat Claude Code and Codex with the same models,
   while costing 2–3x more per task and running about 4x longer. This says nothing direct about writing a
   feature plus tests in an unfamiliar repo.
7. **The closest open competitor is Repo2RLEnv, not FeatureBench.** It is Apache-2.0, emits Harbor tasks,
   has 24 generators and publishes cost ledgers. None of the five reports found it; the fact check did.

---

## 2. State of the art, stage by stage

| Pipeline stage | Current practice | Who | What remains weak | Report |
|---|---|---|---|---|
| **Environment** | Agent writes an install recipe and repairs it from error logs; one image per repo | SWE-rebench V2, RepoLaunch, SWE-Factory | Success figures are not comparable across papers; a strict independent benchmark reports about 40% on its fail-to-pass metric. Less of an issue for us: the organisers supply a working repo. | 1 |
| **Propose a task** | Mine PRs, inject bugs, mask tested code, or invent (see §1 item 4) | SWE-rebench V2, SWE-smith, FeatureBench, Repo2RLEnv | Invented features that change existing code: no open, automatic example found | 1, 2, V |
| **Write the instruction** | State the interface the tests depend on. Automatic extraction exists: symbols defined in the solution and used in the tests. | IBM `swe-hints`, SWE-rebench V2, NoCode-bench | ✅ Removing requirements *and* interface together drops SWE-bench Pro from 25.9% to 8.4%. Interface-only evidence is thinner: +12 to +19 points on 68 tasks, one run each. | 2, 4, V |
| **Write the reference** | Agent implements in the repo container | TaskPilot, Repo2RLEnv | Agents over-build and cause regressions (73.6% of FeatBench failures) | 2, 3 |
| **Write the tests** | Fail-before/pass-after test writing scores 91.5% on a public Python benchmark | SWT-bench leaders | Roughly halves under the stricter joint criterion (§1 item 2). Tests written with the reference visible copy its incidental behaviour. | 4 |
| **Validate** | Gold-patch state check, reruns, LLM judge | Nearly everyone | LLM judges vary widely at spotting inadequate tests: F1 from 10–13% (plain judge) to 73–79% (a judge with a bank of past cases) on Python; under 40% on other languages | 4 |
| **Test strength** | Pool of plausible-but-wrong solutions; add tests to catch survivors | SWE-ABS, PROBE (formerly STING) | ✅ LLM-written variants exposed weak tests in 380 of 500 tasks, operator mutants in 50. Some survivors may be equivalent programs. Mostly applied after release. | 4, V |
| **Test fairness** | Pool of valid alternatives: independent solutions and rewrites | TestPrism, FeatureLoop, Repo2RLEnv | No ground truth: whether a failing alternative is wrong or the test is unfair is a judgement call | 4 |
| **Shortcut resistance** | Hidden tests, single-commit repo, no network, an exploit agent per task | ImpossibleBench, BenchJack, Terminal-Bench | Fixes can over-restrict and reject legitimate solutions | 4, 5 |
| **Difficulty** | Run solvers of different strength; keep mixed outcomes | CalibForge, BenchEvolver, TaskPilot | Selecting for "hard" also selects for "broken". A handful of solvers can't support firm claims. | 5 |
| **Variation** | Tables of repos, languages, categories, patch size. Some taxonomies exist (RACE-bench step types, FeatureLoop evolution types). | Everyone | No measure of execution-level overlap between generated tasks in one repo was found. BenchScope measures redundancy after the fact and needs many models. | 2, 5 |
| **Package and run** | Harbor task format | Harbor, Repo2RLEnv, SWE-gen | The official hackathon interface is unpublished | 3 |

V = [VERIFIED.md](VERIFIED.md).

---

## 3. What is taken and what gap remains

### Taken: adopt and cite, don't pitch as new

| Idea | Done by |
|---|---|
| "Task factory" as a name and pitch | FeatureBench, SWE-Factory, SWE-Hub |
| Remove a tested feature and ask for it back | Six groups (§1 item 3), plus Repo2RLEnv's CodeMidas recipe |
| 3-state validation | Change2Task, Harbor |
| Automatically inventing tasks anchored in a real repo, with published yield and cost | Repo2RLEnv `code_instruct` |
| Per-task wrong-solution and valid-alternative probes | Repo2RLEnv `quality run`, FeatureLoop |
| Automatic interface section | IBM `swe-hints` (arXiv 2610.22760), SWE-rebench V2 |
| Difficulty calibration with a solver | CalibForge, BenchEvolver, TaskPilot |
| Shortcut auditing with an adversarial agent | BenchJack, Terminal-Bench 2.0, CodeMidas |
| Per-stage cost ledgers | Repo2RLEnv, SWE-smith, OpenSWE |
| Repair loop on validation failure | SWE-rebench, BenchEvolver |
| Harbor export | SWE-gen, SWE-rebench V2, Repo2RLEnv |

### The remaining gap is a combination

The fact check found no open pipeline that does all four of these together:

1. Invents a feature that **changes existing code** in an application repo and keeps a regression set.
2. Needs no human review to produce the reference and the hidden tests.
3. Attaches a per-task evidence bundle with **several** wrong solutions and **several** valid alternatives.
4. Publishes a funnel with cost per accepted task.

The organisers' own example (discount codes on a shopping cart) is a task of kind 1, which the stand-alone
and removal-based tools don't produce. This is a search result as of 2026-11-19, not proof of absence.

### Two smaller openings, less well checked

| Opening | Status | Reviewer's view |
|---|---|---|
| **Execution-level overlap between tasks** (files and functions changed, existing code the feature tests execute), with a rename-only duplicate shown being rejected | Nothing found that reports it. Not yet checked against Repo2RLEnv. | The best of the candidates, if presented as observable overlap with a negative control, not as a "metric". |
| **Feature-modification tasks** where some existing tests should change | SWE-bench's own semantics already cover updated tests through the test patch. | Weak. A label and a display, not a method. |

---

## 4. Verdict on our five hypotheses

From [PLAN.md §7](PLAN.md#7-hypotheses-to-test-early-out-of-the-box-candidates).

| # | Hypothesis | Verdict | What to do |
|---|---|---|---|
| 1 | Feature removal | Standard practice, and an open tool exists. It also needs runtime tracing, which is fragile. The memorisation risk is the research agent's inference, not a measured result. | Don't build it. Cite it. |
| 2 | Difficulty calibration with a solver | Published in 2026. Unreliable at our scale. | No calibration loop. At most a small two-model table, labelled as a small sample. |
| 3 | Test strength as a number | The method is proven. One-probe versions exist at generation time. | Build the pool-based version; report counts and ship the implementations. |
| 4 | Variation as a number | Nothing found that measures execution-level overlap. | Build a small version: a pairwise table plus a negative control. |
| 5 | Shortcut audit | Published, including per-task use. | Fold a hard-coded cheat into the wrong-solution pool; skip a separate exploit agent unless time allows. |

---

## 5. Recommended validity evidence

For each task, keep a pool of implementations with known labels and report how the tests classify them.
Ship the implementations in the package so anyone can re-run them.

| Implementation | Expected | What it shows |
|---|---|---|
| Reference solution | PASS | Solvable |
| Base repo, no change | FAIL | Tests detect the missing feature |
| Stub (signatures only) | FAIL | Tests check behaviour, not imports |
| Operator mutants of the changed lines | FAIL | Assertions cover the change |
| About five LLM-written wrong or partial solutions, including a hard-coded cheat | FAIL | Tests reject realistic mistakes |
| One or more solutions written from the instruction alone, by a different model where possible | PASS | Tests accept another correct implementation |

Rules that keep this evidence honest (from [REVIEW.md §8](REVIEW.md)):
- **Write tests from the instruction and interface, with the reference hidden from the test writer.**
- **Any test added to catch a wrong solution must still pass the reference and the alternatives.**
- **Count only wrong variants that compile and run.** Variants that fail to import inflate the rejection rate.
- **Use a different model family for the independent solution** if credits allow. One model writing the
  reference, tests, wrong answers and judgement is circular evidence.
- **A person blind-reviews every shipped task** against the four defect classes, and every manual edit is logged.
- **Report counts, not percentages**, and call it a test card or evidence record, not a "certificate" or "proof".

---

## 6. Agent setup

- **Decision blocked on credits.** The provider is unknown, and the event page can be read as offering model
  access to finalists only, who are named after the 6 Dec deadline.
- **Reviewer's recommendation:** use whichever headless agent CLI the available key supports, inside a
  container, for both implementer and solver. It is the least code. Fall back to a mini-SWE-agent-style loop
  only if the provider forces it.
- **Solver hygiene:** git history stripped, tests and reference kept out of its container, network restricted,
  step and cost caps set.
- **Prerequisite:** no container runtime is installed on the development Mac yet.
- **Machine limits found by the fact check:** this machine's proxy blocks huggingface.co, tbench.ai and raw
  `.py` downloads from GitHub. `git clone`, arXiv and PyPI work.

---

## 7. Code worth reading or borrowing

| Repo | Licence | Use |
|---|---|---|
| [huggingface/repo2rlenv](https://github.com/huggingface/repo2rlenv) | Apache-2.0 ✅ | **Closest competitor.** Borrow small pieces with credit (mutants, outcome table, prompts, static gates); don't fork. Pre-alpha, 57,000 lines. See [the deep-dive](sota/6-repo2rlenv.md). |
| [abundant-ai/SWE-gen](https://github.com/abundant-ai/SWE-gen) | Apache-2.0 ✅ | Harbor packaging, oracle/nop check |
| [microsoft/RepoLaunch `change2task`](https://github.com/microsoft/RepoLaunch/tree/change2task) | MIT ✅ | Evidence layout. Its "feature addition" rebuilds a merged PR; it is not invention. |
| IBM `swe-hints` (code for arXiv 2610.22760) | not checked | Automatic interface hints |
| [SWE-rebench/SWE-rebench-V2](https://github.com/SWE-rebench/SWE-rebench-V2) | MIT | Prompts, base Dockerfiles, Harbor converter |
| [LiberCoders/FeatureBench](https://github.com/LiberCoders/FeatureBench) | MIT ✅ | Read before the pitch |

None of these has been run by us. Avoid vendoring swe-factory and OpenSWE (AGPL-3.0).

---

## 8. Minimum distinctive version (the reviewer's recommendation)

1. Forward feature generation on the supplied repo, in a container, with a two-round repair loop.
2. An automatically extracted interface section, adopted and cited. Tests written with the reference hidden.
3. Per-test-ID 3-state matrix, a stub control, three to five reruns.
4. A per-task test card (§5), with the implementations shipped in the package.
5. A pairwise variation table, with a deliberate rename-only duplicate shown being rejected.
6. Funnel and cost per accepted task, taken from logs.
7. Eight to twelve tasks on the chosen repo, plus two or three on a second repo with prompts frozen.
8. A blind human review of every shipped task, with manual edits logged.

Cut first, in this order: modification tasks, removal-based generation, difficulty calibration, the exploit
agent, Harbor export (unless the official interface is Harbor), any steering archive, a second language.

Checkpoint: if no forward-generated task passes the matrix without a manual edit by 24 Nov, drop the
independent solution and the coverage-overlap column.

Build it on our own skeleton and borrow named pieces from Repo2RLEnv with credit. The deep-dive advises against forking it ([sota/6-repo2rlenv.md](sota/6-repo2rlenv.md) §8).

**Pitch.** An earlier draft of this section contrasted us with Repo2RLEnv's "stand-alone exercises". The
Judge review ([JUDGE.md §5](JUDGE.md)) pointed out that this misdescribes Repo2RLEnv, whose `extend`
generator does change existing code, and that arguing with related work doesn't help. Its suggested pitch
describes what a judge can see and re-run:

> "Give it a working repository and it writes feature tasks like your discount-code example. Each one comes
> with a one-page record you can re-run yourself: the reference passes, the untouched repository fails,
> five deliberately wrong implementations fail, including one that tries to cheat, and every test that
> passed before still passes. Here are eight from the repository you supplied and three from one it had
> never seen, what each cost, and the candidates it threw away."

Related work gets one line: "The checks are adapted from published practice (PROBE, SWE-ABS, Repo2RLEnv,
IBM `swe-hints`); the full list of reused parts is in the README."

The numbers in that sentence are placeholders until we have real results.

---

## 9. What blocks decisions today

| Question | Who answers it | Decides |
|---|---|---|
| When do the interface spec and the three repos arrive? Is the interface Harbor-based? Are modification and bug-fix tasks scored? | Organisers | Package format and tooling |
| Do non-finalists get model API access before 6 Dec? Which provider, what limits? | Organisers | Agent setup, budget, task count |
| What is the real yield of forward feature generation? | A 1–1.5 day hands-on spike: five forward features on a stand-in app repo, counted with no manual edits | Scope |
| How many people are on the team? | Us | Scope |

---

## 10. Research status

The reviewer recommends stopping the remaining research phases in [PLAN.md](PLAN.md) and moving to the spike.
The Hackathon Judge has scored the build options: see [JUDGE.md](JUDGE.md) and [IDEAS.md §4](IDEAS.md). Research is finished; the next step is building.

Not done, and noted as gaps: a scan of other hackathon entries; a full read of FeatureLoop, SWE-Future and
ExpertCrowd-SWE; any hands-on run of the tools in §7.

---

## 11. What changed from version 1

| Version 1 said | Corrected to |
|---|---|
| "Only TaskPilot invents features automatically" | At least four systems do, in partial forms (§1 item 4) |
| "Nobody ships per-task proof of test quality" | Repo2RLEnv and FeatureLoop do one-probe or reviewed versions (§1 item 5) |
| "Automatic interface sections are open" | Already published, with open code (§3) |
| "Per-stage cost ledgers are open" | Repo2RLEnv publishes them (§3) |
| "FeatureBench cannot invent features" | Its shipped adapter does not; its factory accepts other adapters |
| "Without an interface section, 25.9% → 8.4%" | That ablation removes requirements and interface together |
| "LLM judges score F1 10–13% (ExLabel)" | That is the plain-judge baseline; ExLabel's own method scores 73–79% |
| "Buyers want a measured defect rate" | Removed: no source. Vendor statements in report 5 lead with human authorship. |
| "A 100-line loop ties vendor harnesses on repo tasks" | On bug-fix accuracy only, at 2–3x the cost |
| "Four groups do feature removal" | Six, across the reports |
| Openings O3, O6, O7 | Dropped as openings |
