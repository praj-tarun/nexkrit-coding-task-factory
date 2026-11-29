# Related work: task formats & synthetic task generation

> Researched 2026-11-19. Companion to [SWE_BENCH.md](SWE_BENCH.md).
> ⚠️ marks places where the sources disagree.

---

## 1. Harbor task format (likely basis of the "task interface")

The hackathon's description (`task.toml` + `instruction.md` + `solution/` + tests) matches the **Harbor**
framework, the official harness for Terminal-Bench 2.0. Harbor has an adapter that converts SWE-bench Verified
into this format.
Repo: https://github.com/harbor-framework/harbor · Docs: https://docs.harborframework.com/

### Layout
```
<task>/
├── task.toml              # config + metadata (timeouts, resources, authors)
├── instruction.md         # the prompt the agent receives
├── environment/
│   └── Dockerfile         # container (may be omitted if task.toml sets environment.docker_image)
├── solution/
│   └── solve.sh           # reference solution, executed by the "oracle" agent
└── tests/
    └── test.sh            # verifier: must write a reward (1/0) to /logs/verifier/reward.txt
```

### `task.toml` (main keys)
```toml
schema_version = "1.4"          # ⚠️ docs default is 1.4; tutorial uses version="1.0"; SWE-bench adapter uses "1.0"
source = "..."                  # free-form provenance

[task]
name = "org/task-name"
description = "..."
keywords = ["..."]

[metadata]                      # free-form: difficulty, category, tags, author ...
difficulty = "medium"
category = "debugging"

[verifier]
timeout_sec = 600.0

[agent]
timeout_sec = 600.0

[environment]
build_timeout_sec = 600.0
docker_image = "..."            # optional prebuilt image
cpus = 1
memory_mb = 4096
storage_mb = 10240
```
There is **no dedicated "source repo / version" key**. Repo and commit info goes in `[metadata]` or `source`.

### How the SWE-bench adapter maps fields
| SWE-bench field | Harbor location |
|---|---|
| `problem_statement` | `instruction.md` (the whole file) |
| `instance_id` | `[task].name` + directory name |
| `patch` (gold) | inlined as a heredoc in `solution/solve.sh`, then applied with `patch -p1` |
| `test_patch` | inlined in `tests/test.sh`, then `git apply` |
| `base_commit` | `tests/test.sh` (`git checkout {base_commit} {test files}` resets the tests) |
| `FAIL_TO_PASS` / `PASS_TO_PASS` | `tests/config.json` (raw record), read by the grader inside `test.sh` |
| docker image | `environment/Dockerfile` → `FROM <swebench instance image>` |

⚠️ The Harbor adapter emits **no standalone `.diff` files**. The hackathon notes mention `.diff`, so the
organisers' interface is probably a **variant** of this format. We'll know once it's published.

### Validating a task with the oracle
```bash
harbor task init my-task                  # scaffold
harbor run -p my-task -a oracle           # runs solution/solve.sh, then tests/test.sh → reward should be 1
harbor run -p my-task -a claude-code -m anthropic/<model>   # evaluate a real agent
```

**Implication for us:** our packager should be able to **export to Harbor format** (`solve.sh` that applies our
`solution.diff`, `test.sh` that applies `tests.diff`, runs tests and writes the reward). Then judges can run our
tasks with an off-the-shelf harness. That's cheap to add and a strong "practical impact" point.

---

## 2. SWE-smith: synthetic tasks via bug injection
arXiv [2504.21798](https://arxiv.org/abs/2504.21798) · https://github.com/SWE-bench/SWE-smith · NeurIPS 2025 D&B Spotlight

- About **50k** validated instances from 128 Python repos (of ~100k candidates, ~50% yield). About $1,360 total cost.
- **Environment:** an agent installs the repo. ≥80% of existing tests must pass. **One Docker image per repo**,
  shared by all its tasks.
- **Four generation strategies, with yields:**
  1. **LM Modify / Rewrite:** an LLM injects a bug into a function, or rewrites it from its signature and
     docstring (56% / 35%).
  2. **Procedural AST mutations:** 13 transforms, e.g. remove an `if` block or invert an operator (40%). Cheap,
     no LLM.
  3. **Combine bugs:** merge validated patches in the same file or module (~97%), giving multi-hunk tasks.
  4. **PR mirror:** an LLM reverts a real PR (⚠️ 33.8% vs 13.2% reported).
- **Validation:** run tests at baseline, then after the bug. Keep the task if ≥1 test breaks (F2P ≥1, P2P ≥1).
  The test cap is 2 minutes.
- **Issue text generation:** the LLM sees the bug diff, one failing test and the test output. Rules: **don't
  reveal the fix, don't mention the failing test**, include a reproduction snippet. Ablation: showing the F2P
  test as the issue leaked the grading criteria and agents stopped reproducing bugs themselves.
- ⚠️ Different semantics: in SWE-smith, F2P = *existing* tests broken by the injected bug. For us, F2P =
  *new* tests that fail without the feature.

## 3. SWE-rebench: automated mining + decontaminated leaderboard
arXiv [2505.20411](https://arxiv.org/abs/2505.20411) · https://swe-rebench.com

- 21,336 tasks from 3,468 repos. A rolling benchmark window (e.g. 111 problems, May–Jul 2026).
- An **LLM-generated install recipe** with a refine-from-error-log loop (up to 3 tries). Versions are pinned
  after success. About 31% of repos succeed.
- **Three-part validity rule (closest to our matrix):**
  1. ≥1 test from the test patch **fails** before the solution.
  2. **All** of those tests **pass** after the solution.
  3. **All** tests that passed before **still pass** after.
- **Flakiness:** reruns tests multiple times and drops the task if any run differs.
- **LLM quality labels** (issue clarity 79%, complexity 81%, test correctness 67% accuracy) are used as soft
  filters, not hard gates.
- **Decontamination:** every task is dated. Results are flagged when a task predates the model's release.

## 4. SWE-Gym
https://github.com/SWE-Gym/SWE-Gym. 2.4k real tasks from 11 repos (ICML 2025).
**Key warning:** environments contain a **git-history shortcut** (same as SWE-bench #465), so agents can read the
fix from git. Apply a git-cleanup script before handing the repo to an agent.

## 5. R2E-Gym / SWE-Gen
https://r2e-gym.github.io/. About 8.1k executable environments from 13 repos (⚠️ other sources say 4.6k / 10).
- **Back-translation:** turns commits into issues using *execution-assisted* back-translation (run the code,
  then describe the behaviour).
- **Generates reproduction tests** when a commit has none.
- Finding: only ~20% of generated tests **discriminate** correct from incorrect patches, and some are "toxic"
  (they pass wrong patches and fail right ones). Test quality must be checked, not assumed.

## 6. LiveCodeBench
https://livecodebench.github.io/ · arXiv [2403.07974](https://arxiv.org/abs/2403.07974) (UC Berkeley)

- Continuously collects new contest problems (LeetCode, AtCoder, Codeforces). ⚠️ The count varies by version
  (300+ / 400 / 600+ quoted).
- **Contamination control by time window:** every problem has a release date, and each model is evaluated only
  on problems released after its training cutoff.
- Scenarios beyond code generation: self-repair, test-output prediction, code execution.

---

## 7. Techniques we should adopt (ranked)

| # | Technique | From | Where in our code | Score impact |
|---|---|---|---|---|
| 1 | Three-part validity rule at **test-ID level** (F2P ≥1 fail→pass, all P2P maintained) | SWE-rebench, SWE-bench | `validation/pertest.py` | Validity 25% |
| 2 | **Flakiness reruns** (N=3) + per-test timeout | SWE-rebench, SWE-smith | `validation/pertest.py` | Validity |
| 3 | **Instruction leakage guardrails** (no fix in text, no hidden test names, include repro) | SWE-smith | generation + new checker | Validity / Originality |
| 4 | **Strip git history** from the repo handed to the solver | SWE-Gym, SWE-bench #465 | `repo/loader.py` / export | Originality (guardrail) |
| 5 | **Verified-style LLM-judge rubric** (spec clarity 0–3, test fairness 0–3, reject ≥2) | OpenAI Verified | new `validation/judge.py` | Validity / Originality |
| 6 | **Discriminative tests:** mutated or partial solutions must FAIL the feature tests | R2E-Gym | `validation/` (mutation check) | Validity |
| 7 | **Multiple generation strategies** + per-strategy yield telemetry | SWE-smith | `generation/pipeline.py` (proposer prompt; no separate strategies) | Variation 20% |
| 8 | Bug-fix tasks via **AST mutation** (cheap) and **LM modify** (varied) | SWE-smith | `generation/` | Variation |
| 9 | **`created_at` date** on every task for contamination-window evaluation | LiveCodeBench, SWE-rebench | `task.toml` ✅ (already written) | Impact |
| 10 | **Harbor export** so tasks run on an off-the-shelf harness | Harbor | `packaging/` | Impact / Implementation |
| 11 | LLM install-recipe with refine-from-error loop | SWE-rebench | `repo/analyzer.py` | Implementation (generalisation) |
| 12 | Combine validated patches into multi-hunk tasks | SWE-smith | `generation/` | Variation |
