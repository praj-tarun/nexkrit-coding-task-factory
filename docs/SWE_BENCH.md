# SWE-bench: what it is, how it works, and how we reference it

> Researched 2026-11-19 from the official sources listed at the bottom.
> ⚠️ marks places where the sources disagree. Check those against the live source before quoting them in the deck.
> Companion doc: [RELATED_WORK.md](RELATED_WORK.md) covers the Harbor task format, SWE-smith, SWE-rebench,
> LiveCodeBench and R2E-Gym.

---

## 0. How the hackathon wants us to reference SWE-bench

From the explainer session notes ([raw/hackathon-info.txt](raw/hackathon-info.txt)). These are notes on the
session, not a transcript.

| What the session said | What it means for us |
|---|---|
| Task packages are **"modelled after the SWE-bench folder structure using .toml, Markdown, JSON and .diff files"** | Our package = `task.toml` + `instruction.md` + `solution/*.diff` + tests + JSON evidence. That layout is really the **Harbor** format, which ships a SWE-bench adapter (see [RELATED_WORK.md §1](RELATED_WORK.md#1-harbor-task-format-likely-basis-of-the-task-interface)). The official "task interface" will probably look like it. |
| **3-state validation matrix**: baseline PASS, with reference PASS, feature removed FAIL | This is SWE-bench's **FAIL_TO_PASS / PASS_TO_PASS** validation (§3), restated for generated tasks |
| Reference code **may be AI-generated**, as long as validation proves it | Like SWE-smith / SWE-rebench: generate, then keep only what execution validates |
| Study **SWE-bench**, **SWE-bench Verified**, **LiveCodeBench** | Borrow: SWE-bench's instance schema + grading, Verified's quality rubric, LiveCodeBench's contamination-free dating |
| Why Track 1 matters: contamination-free benchmarks, model selection, verified synthetic training data, tracking quality over time | The pitch: we produce **fresh, never-published, execution-verified** tasks on any repo, so they can't be memorised |
| Weak variation = changing banner text | SWE-bench tasks are real behavioural changes. Ours must be too. |

**One-line positioning for the deck:**
*SWE-bench mines tasks from past GitHub PRs, which models may have seen in training. Our factory synthesises new
tasks from any repo and verifies them with the same FAIL_TO_PASS / PASS_TO_PASS logic SWE-bench uses.*

---

## 1. What SWE-bench is

- **Paper:** *SWE-bench: Can Language Models Resolve Real-World GitHub Issues?* by Jimenez, Yang, Wettig, Yao,
  Pei, Press and Narasimhan (Princeton). arXiv [2310.06770](https://arxiv.org/abs/2310.06770), Oct 2023.
  **ICLR 2024 Oral.**
- **Size:** **2,294** task instances (issue + PR pairs) from **12 popular Python repos**: astropy, django,
  flask, matplotlib, pylint, pytest, requests, scikit-learn, seaborn, sphinx, sympy, xarray.
- **The task given to a model:** an issue description plus the full codebase at the PR's base commit. The model
  must produce a **patch** that resolves the issue.
- **Success:** the patch applies **and** all the relevant tests pass. The metric is **% resolved**.
- **Historical baseline:** in the paper, the best model (Claude 2) resolved **1.96%** with BM25 retrieval.

### How instances were collected (3-stage pipeline)

```
~90K PRs from 12 repos
   │  Stage I    repo selection + scraping (popular PyPI packages, license check, GitHub API)
   ▼
   │  Stage II   attribute filter: merged PR · resolves a GitHub issue · modifies test files
   ▼
   │  Stage III  execution filter: apply test_patch → run tests (pre-log) → apply gold patch →
   │             run tests (post-log). Keep if ≥1 FAIL_TO_PASS test and no install/runtime errors.
   ▼
2,294 instances
```

- The issue text includes only comments made **before the PR's first commit**, so it doesn't leak the solution.
- Collection code lives in `swebench/collect/`, but the README says support for creating new instances is
  currently paused.

---

## 2. Task-instance schema (HF dataset fields)

| Field | Meaning |
|---|---|
| `instance_id` | `owner__repo-PRnumber`, e.g. `sympy__sympy-20590` |
| `repo` | GitHub `owner/name` |
| `base_commit` | Commit before the PR. **This is the task's starting version.** |
| `patch` | **Gold patch**: the PR diff **minus test files**. Never shown to the solver. |
| `test_patch` | The test-file part of the PR diff |
| `problem_statement` | Issue title + body |
| `hints_text` | Issue comments made before the PR's first commit |
| `created_at` | PR creation timestamp (useful for contamination dating) |
| `version` | Package version. Selects the environment spec (install/test commands). |
| `environment_setup_commit` | Commit used to build the environment |
| `FAIL_TO_PASS` | JSON list of test IDs that **fail before** the gold patch and **pass after** it |
| `PASS_TO_PASS` | JSON list of test IDs that **pass both before and after** (regression guard) |

- SWE-bench Verified adds `difficulty` (`<15 min fix`, `15 min - 1 hour`, `1-4 hours`, `>4 hours`).
- Multimodal adds `image_assets`.
- `FAIL_TO_PASS` / `PASS_TO_PASS` are stored as **JSON-encoded strings** inside the row.

```json
{
  "instance_id": "owner__repo-1234",
  "repo": "owner/repo",
  "base_commit": "<40-hex sha>",
  "patch": "diff --git a/pkg/mod.py b/pkg/mod.py\n...",
  "test_patch": "diff --git a/tests/test_mod.py b/tests/test_mod.py\n...",
  "problem_statement": "<issue title>\n<issue body>",
  "hints_text": "",
  "created_at": "2023-05-01T12:00:00Z",
  "version": "1.4",
  "environment_setup_commit": "<40-hex sha>",
  "FAIL_TO_PASS": "[\"tests/test_mod.py::test_new_behavior\"]",
  "PASS_TO_PASS": "[\"tests/test_mod.py::test_existing\"]"
}
```
*(The example is schematic, not a real row.)*

---

## 3. How evaluation works

```
fresh container @ base_commit
   → apply model_patch            (if it fails to apply: unresolved)
   → apply test_patch             (hidden tests are added only now)
   → run the repo's test command
   → parse the log into per-test status
   → grade FAIL_TO_PASS and PASS_TO_PASS
```

**Grading rules** (`swebench/harness/grading.py`):
- A test **passes** if its status is `PASSED` or `XFAIL`. It **fails** if it is `FAILED`, `ERROR` or `SKIPPED`,
  or missing from the log. For PASS_TO_PASS only, `SKIPPED` counts as maintained.
- F2P score = passed F2P / total F2P. P2P score = passed P2P / total P2P (1.0 if the list is empty).
- Resolution status:
  - **`RESOLVED_FULL`**: F2P = 1.0 **and** P2P = 1.0. Only this counts as `resolved: true`.
  - `RESOLVED_PARTIAL`: 0 < F2P < 1 and P2P = 1.0.
  - `RESOLVED_NO`: anything else.
- Guards against invalid runs: a suite that never ran, or a non-zero exit with nothing parsed, is treated as an
  infrastructure failure, not as a model failure.

**Mapping to our 3-state matrix:**

| SWE-bench concept | Our matrix state |
|---|---|
| PASS_TO_PASS on the base commit | **State 1, baseline**: existing tests PASS |
| Gold patch + test_patch → F2P pass and P2P pass | **State 2, reference applied**: PASS |
| test_patch without the gold patch → F2P tests fail | **State 3, feature removed**: FAIL |

> 💡 **Gap in our skeleton:** we grade by the **exit code of the whole command**. SWE-bench grades **per test
> ID**. Upgrading to per-test F2P/P2P lists gives stronger evidence: we can show *exactly which* tests flip and
> prove that no existing test broke. It's on the roadmap.

---

## 4. Packages & tooling

### The `swebench` Python package (the harness)

```bash
pip install swebench          # or: git clone https://github.com/SWE-bench/SWE-bench && pip install -e .
```

Main module layout:

| Path | Purpose |
|---|---|
| `swebench/harness/` | Evaluation: Docker image building, running, grading (`grading.py`, `constants/`, log parsers, per-repo specs) |
| `swebench/collect/` | Scripts that mine instances from GitHub (support paused) |
| `swebench/inference/` | Generating predictions (retrieval + models) |

**Docker architecture: 3 image layers**

```
Instance image    (one per task: repo checked out at base_commit, ready to test)
   ▲
Environment image (one per repo+version: dependencies, ~60 images)
   ▲
Base image        (language runtime + tooling)
```

- `--cache_level`: `none` / `base` / `env` (default, ~100 GB) / `instance` (~2 TB, fastest).
- Recommended: x86_64, 120 GB free disk, 16 GB RAM, 8 CPUs. **arm64 (Apple Silicon) is "experimental"**. The
  README suggests building images locally with `--task-repo` + Docker Buildx on M-series Macs.

### CLI

```bash
# Current CLI (v5)
swebench eval verified --gold -i sympy__sympy-20590 --run-id validate-gold   # sanity-check one gold patch
swebench eval verified -p preds.jsonl --run-id my-run -j 8                   # evaluate predictions
swebench report my-run -d verified                                           # re-grade saved logs
swebench infer verified -m <model> -o preds -w 8                             # generate predictions (mini-SWE-agent)
swebench images build verified -j 8

# Legacy form (still supported)
python -m swebench.harness.run_evaluation \
  --dataset_name princeton-nlp/SWE-bench_Lite \
  --predictions_path preds.jsonl --max_workers 8 --run_id my-run
```

Key arguments: `--dataset_name`, `--split`, `--predictions_path` (or `gold`), `--instance_ids`,
`--max_workers`, `--run_id`, `--cache_level`, `--timeout`, `--modal` (cloud runs).

**Prediction format (JSONL):**
```json
{"instance_id": "sympy__sympy-20590", "model_name_or_path": "my-model", "model_patch": "diff --git a/..."}
```

**Outputs:** `logs/evaluation/<run_id>/<model>/<instance_id>/` with `report.json`, `test_output.txt`,
`run_instance.log`, `eval.sh` and `patch.diff`, plus a run-level `results.json`.
⚠️ Results are cached by `(run_id, instance_id)`. Use a new `run_id` after changing a patch.

### Related tools from the same ecosystem
- **sb-cli**: submit to the cloud evaluation (`sb submit --predictions …`).
- **SWE-agent / mini-SWE-agent**: reference agents.
- **SWE-smith**: synthetic task generation (see [RELATED_WORK.md](RELATED_WORK.md)).
- **SWE-ReX**: sandboxed execution.

---

## 5. Variants

| Variant | Size | Notes |
|---|---|---|
| SWE-bench (full) | 2,294 test (+19k train, 225 dev on HF) | Original |
| SWE-bench Lite | ⚠️ 300 (paper) vs 534 (docs) | Self-contained functional bug fixes |
| **SWE-bench Verified** | **500** | With OpenAI Preparedness (Aug 2024). Human-validated as solvable. 93 developers annotated 1,699 samples, and 68% were filtered out. |
| SWE-bench Multimodal | 100 dev / 500 test | JS/visual issues with images (ICLR 2025) |
| SWE-bench Multilingual | 300, 9 languages, 42 repos | Introduced with SWE-smith |

### Why Verified exists (the OpenAI annotation rubric)
Each sample was rated 0–3 by 3 annotators (max severity kept). It was dropped if it scored ≥2 on either axis:
1. **Problem statement underspecified?** (0 well-specified … 3 almost impossible to solve)
2. **FAIL_TO_PASS tests unfair?** (too narrow or broad, or testing something the issue never asked for)
3. Any other major issue, e.g. environment problems or easily gamed tests.

Findings: 38.3% of samples were underspecified and 61.1% had tests that might reject valid solutions. The
canonical example is scikit-learn-14520, whose test demanded an exact deprecation message the issue never
mentioned.
**→ This is exactly the quality bar our generated tasks should be checked against.** See guardrails below.

---

## 6. Known limitations of SWE-bench (useful for our pitch)

- **Contamination:** tasks come from public GitHub history, so models may have trained on the fixes. SWE-rebench
  reports inflated Verified scores for some models.
- **Python only** (original). Repo diversity is limited to 12 projects.
- **Test quality:** tests may be over-specific or too weak (the reason Verified exists). 676 test IDs in Verified
  are truncated (issue #290).
- **Git-history shortcut:** agents could read the fix from future commits (SWE-bench #465). SWE-Gym ships a
  git-cleanup script for this.
- **Static:** a fixed set that doesn't refresh. LiveCodeBench and SWE-rebench address this with dated, rolling
  windows.

**Our factory's answer to each:** fresh synthetic tasks (no contamination), any repo or language via the
analyzer, an automated validity matrix plus an LLM-judge rubric for test fairness, git-history scrubbing, and
on-demand regeneration.

---

## 7. Takeaways for our design

1. Adopt **SWE-bench field names** in `task.toml` / `evidence.json` (`base_commit`, `FAIL_TO_PASS`,
   `PASS_TO_PASS`, `created_at`) so judges recognise them immediately.
2. Keep **solution and tests as separate diffs** (`patch` vs `test_patch`), as we already do.
3. Grade **per test ID**, not per exit code (roadmap).
4. Mark **infrastructure errors** separately from real failures (we already do this for patch failures,
   timeouts and command-not-found).
5. Add a **`created_at`** timestamp for contamination-free dating (LiveCodeBench idea).
6. Run a **Verified-style rubric** (spec clarity + test fairness) as an automated LLM-judge checkpoint.

---

## Sources

- https://github.com/SWE-bench/SWE-bench
- https://www.swebench.com/SWE-bench/ (guides: evaluation, datasets, docker_setup; reference: harness)
- https://huggingface.co/datasets/princeton-nlp/SWE-bench and https://huggingface.co/datasets/princeton-nlp/SWE-bench_Verified
- https://arxiv.org/abs/2310.06770
- https://raw.githubusercontent.com/SWE-bench/SWE-bench/main/swebench/harness/constants/__init__.py and `grading.py`
- https://openai.com/index/introducing-swe-bench-verified/
