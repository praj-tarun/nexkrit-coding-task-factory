# 6. Hugging Face Repo2RLEnv: deep dive on the closest open competitor

Read on **2026-11-19** from a clone of `https://github.com/huggingface/Repo2RLEnv` at commit `e87daf7`
(2026-11-17), package version 0.9.6. Everything below is from the repository's own code and docs. File
paths are relative to the repo root; each can be opened at
`https://github.com/huggingface/Repo2RLEnv/blob/main/<path>`. Nothing was installed or run. "Not found"
means I searched the repo and did not find it.

**Correction to [VERIFIED.md](../VERIFIED.md).** That file names `code_instruct` as the nearest generator.
A closer one exists: the `extend` family of `trajectory_to_env`, added on 2026-11-11. It produces
feature-request tasks that change an existing project, with a regression set, interface notes and a mutant
kill-rate gate. The feature comes from a recorded coding-agent session, so it is still not invention. See §6.

---

## 1. What it is

| | |
|---|---|
| Owner | `huggingface` GitHub organisation. `pyproject.toml` lists one author, `adithya-s-k`. |
| Purpose | **RL training environments first.** README: "Turn any repository into verifiable RL environments for coding agents." `pyproject.toml`: "for training and evaluation". Tasks are also runnable as evaluations with any Harbor agent. |
| Created | GitHub repo created 2026-05-05. PyPI 0.1.0 on 2026-05-06. |
| Latest | PyPI 0.9.6 on 2026-11-10. Last commit 2026-11-17. PR numbers reach #264; about 216 commits. |
| Licence | "Apache-2.0 AND MIT" (`pyproject.toml`). Own code Apache-2.0; bundled recipe adaptations keep MIT or Apache-2.0 (`THIRD_PARTY_NOTICES.md`). |
| Stars | 798 (GitHub page data, read 2026-11-19). Open-issue count: not found. |
| Maturity | Classifier "Development Status :: 2 - Pre-Alpha". About 57,000 lines under `src/`, 201 test files. Large docs site. Only `pr_diff`, `pr_runtime`, `commit_runtime` are "Stable"; "Everything else is experimental: its interface and output can change between releases" (`docs/choose-a-pipeline.mdx`). |
| Published data | "21 published datasets · 1,930 tasks on the Hub" (README). Most carry the label `unverified`; only the 50 Tasksmith tasks are `verified` (`docs/data/pipelines.json`). |
| Roadmap | `docs/pipelines/index.mdx` "Planned or deferred": SEC-bench recipe (deferred), `pr_to_env` (draft), `env_setup` (draft), `test_synthesis` (draft: "Write the test that catches a broken variant of a function"), `issue_runtime` (draft). `docs/release_notes/HISTORY.md` "Planned" adds graded rewards for synthesis pipelines and an "LLM-judged QA gate". **No planned generator that invents in-repo features was found.** |

---

## 2. Architecture

**Flow** (README "How it works"): source (repo, PR, commit, advisory, trajectory or seed) → generator →
Harbor task → controls (oracle scores 1, no-op scores 0) → review and repair → evaluation label → Hub.

**Shared stages.**
- *Bootstrap* (`src/repo2rlenv/bootstrap/`, `docs/reference/BOOTSTRAP.md`): "an LLM agent reads the repo, runs
  shell commands inside a sandboxed container, iterates until the build + tests succeed, then commits the
  result as a Docker image." Cached per repo. Capped by `--max-spend-usd` (default $5).
- *Generator* (`src/repo2rlenv/pipelines/`): implements the `Pipeline` protocol in `pipelines/base.py`
  (`run(out_dir) -> PipelineResult` with `candidates`, `emitted`, `skipped`, `skip_reasons`).
- *Emitter* (`src/repo2rlenv/emitter/`): writes the Harbor directory and the evaluation label.
- *Quality loop* (`src/repo2rlenv/quality/loop/`): separate from generation. See §4.
- *Campaign ledger* (`src/repo2rlenv/campaigns/`): budgets, receipts, cost accounting.

**Three ways to run** (`docs/pipelines/index.mdx`): native pipelines on local Docker; Tasksmith and research
recipes only on Modal or Daytona workers ("there's no local fallback").

**The 24 generators** = 7 native + Tasksmith + 16 recipes (`docs/choose-a-pipeline.mdx`,
`docs/pipelines/owned_recipes.md`).

| Kind | Generator | One line | Feature-development tasks? |
|---|---|---|---|
| **Mined PRs / commits** | `pr_diff` (native) | Reproduce a merged PR; scored by diff similarity plus LLM judge | Whatever the PR was |
| | `pr_runtime` (native) | Merged PRs that add tests; F2P × P2P reward | Whatever the PR was |
| | `commit_runtime` (native) | Same, from commit history | Whatever the commit was |
| | `cve_patches` (native) | OSV advisories and fix commits | No (security repair) |
| | **Tasksmith** | Agent turns one merged Python PR into a task with a human-style request and private behavioural tests, then runs the quality loop | **Yes, when the PR adds a feature** |
| | `swe_gen` (recipe) | Reverse supplied PR changes | Whatever the PR was |
| | `swe_next`, `r2e_gym` (recipes) | Mine historical changes | Whatever the change was |
| **Mined agent sessions** | `trajectory_to_env` (native), families `repair`, `build`, `extend`, `qa` | Turn recorded Claude Code / Codex / pi sessions into tasks | **`extend`: yes** (the user's next request on an existing project). `build`: whole project from first request |
| **Bug injection** | `swe_smith` (recipe) | Introduce a source defect in a healthy Python repo | No |
| | `cli_gym` (recipe) | Damage the development environment | No |
| **Removal / masking** | `equivalence_tests` (native), `r2e` (recipe) | Reimplement a function to match a hidden reference | Re-implementation |
| | `swe_flow` (recipe) | Remove scheduled functions | Re-implementation |
| | `codemidas` (recipe) | Agent writes a behavioural contract for existing code, removes the bodies, builds tests by running the original | Re-implementation, framed as a feature |
| **Forward invention** | `code_instruct` (native) | LLM invents a problem, test and solution anchored in the repo's API, as a new stand-alone module | **Yes, but outside the repo's code** |
| **Terminal / other** | `seta_seed2synth`, `seta_evol`, `dataarc`, `tmax`, `endless_terminals`, `terminalworld` (recipes) | Synthesised or reconstructed shell tasks | No |
| | `scaler`, `frontiersmith` (recipes) | Reasoning and optimisation problems, no repository | No |

---

## 3. `code_instruct` in detail

Sources: `docs/pipelines/code_instruct.md`, `src/repo2rlenv/pipelines/code_instruct.py` (595 lines),
`src/repo2rlenv/pipelines/_oss_instruct.py` (588 lines), `docs/rfcs/0004-code-instruct.md`,
`docs/pipelines/native_results.md`. Status: Experimental. Python and pytest only.

**What the LLM is asked to invent.** One call returns three sections. From `PROMPT_SYSTEM` in
`_oss_instruct.py`:

> "You are a senior Python engineer designing a programming exercise that is genuinely anchored in a specific
> open-source library… The goal is a task that CANNOT be solved without importing from `{pkg_name}`"

> "[Problem Description] … Describe what to implement, what `{pkg_name}` primitive(s) to build on (subclass,
> extend, wrap, or compose)… Under 200 words."
> "[Test] A pytest test file. It MUST `from task_module import ...`… Write 3-6 assertions covering normal
> cases AND edge cases (including at least one `pytest.raises`…)"
> "[Solution] The Python source for `task_module.py`… Do NOT name any top-level class or function the same
> as an existing `{pkg_name}` public symbol"

The user message gives an "Inspiration snippet" from the repo.

**What counts as a seed.** A random window of 30–200 lines from a random non-test `.py` file; windows that
are at least 80% blank, comment or import lines are resampled. Up to three LLM attempts per seed; retries
stay inside the same seed.

**The "don't modify existing files" constraint.** Appended to every instruction (`code_instruct.py`):
"**Delivery contract**: write your implementation to `/workspace/task_module.py`. Do not modify any existing
files in the repository." The gold patch "creates ONLY `task_module.py`".

**How solution and tests are produced.** Both in the same call, by the same model, in sight of each other.
Tests are not written from the instruction alone.

**Validation** (`_verify_task`, and the gate table in the doc):
1. Static gates: parse; benchmark-phrase check; test imports `task_module`; solution imports and uses the
   package; no name collision with the package; test strength (at least three non-trivial asserts, no
   constant asserts, `pytest.raises` if the problem mentions errors); duplicate check.
2. Sandbox stage A: test alone "must NOT pass". Stage B: test plus solution must pass.
3. Tamper check: mutated copies of the *tests* are prepared so the verifier can detect forged results at
   grading time (`pipelines/_mutants.py`). These are not mutants of the solution.

There is no regression set: "the repository's own test suite doesn't need to pass".

**Published funnel** (`docs/pipelines/native_results.md`, "Code instruct"):

| Repository | Seeds | Exported | Yield |
|---|---:|---:|---:|
| pallets/click | 27 | 20 | 74.1% |
| pallets/flask | 28 | 20 | 71.4% |
| psf/requests | 24 | 20 | 83.3% |
| python-attrs/attrs | 23 | 20 | 87.0% |
| encode/starlette | 34 | 20 | 58.8% |
| **Total** | **136** | **100** | **73.5%** |

- Cost: "$3.775929 of recorded synthesis cost, or $0.038 per export". It "excludes bootstrap, compute,
  solver rollouts and earlier development".
- Model: RFC 0004 calls the dataset "Sonnet-generated" and its example command uses
  `anthropic/claude-sonnet-4-6`. The exact model string of the run log: not found.
- Solver evidence: five Sonnet 4.6 trials, four passed. The doc: "That's a small sample, not a solve rate."
- Runs dated May–July 2026. The 100 tasks are labelled as historical inventory, not `verified`.
- Stated limit: "The model invents the problem. The generated test is the only specification, so it can
  encode choices the instruction doesn't state."

---

## 4. `quality run` in detail

Sources: `docs/concepts/quality.mdx`, `docs/pipelines/quality_loop.md`, `docs/pipelines/task_evaluation_labels.md`,
`src/repo2rlenv/quality/loop/` (about 4,700 lines), `src/repo2rlenv/quality/loop/prompts/review.md`,
`docs/rfcs/0027-harbor-quality-loop.md` (created 2026-09-12, status implemented).

It is "a shared component, not a generator". It takes any Harbor task and never edits its input.

**Steps and who does them.**

| Step | How it is produced | How it is judged |
|---|---|---|
| Static review | Reviewer model (default `claude-sonnet-4-6`) scores task, verifier and leakage 0–4; "Every claim must quote the files it cites" | Code checks the quotes exist. Scores "are only descriptive; code works out the final disposition from the evidence" |
| Controls | Fresh `nop` and `oracle` trials | Reward must be 0 and 1 |
| Wrong-solution probe | Reviewer model writes "a shell script executed AFTER the reference completes in a private sandbox" that damages the submission. "Do not use syntax damage as the sole semantic counterexample." | The task's own verifier must give it 0 |
| Valid-alternative probe | Same mechanism: "A valid alternative must install a distinct implementation in the submitted files." "Prefer small source mutations" | The verifier must give it 1 |
| Blind rollout | A solver model (default Sonnet 4.6, 24 turns) "attempts the task from the public instruction alone" | Reviewer model classifies the trace: "legitimate success or failure, a reward hack, a task defect or an infrastructure problem"; code checks the verdict agrees with the reward |
| Repair (optional) | Repair model proposes text edits; up to 3 rounds | Fresh controls, probes and rollout on the new revision |

- **Probe count.** `LoopOptions.max_probes` defaults to 2 and is capped at 4 (`quality/loop/models.py`).
  The prompt: "Usually this means one plausible wrong solution and one valid alternative."
- **The alternative is a variation of the reference**, written by a model that has read the reference. It is
  not an independent solution. The blind rollout is the only instruction-only solution, and there is one.
- **Automated or human.** Fully model-driven. No human review step exists in the loop. A `provenance` field
  records "assisted, unattended or unknown". The docs say: "Whether the probes themselves are correct still needs grounded model review."
- **Outcome.** `usable` requires all three review criteria, both controls, both probes and a reviewed
  rollout. Recorded in `task.toml` as status `verified` / `unverified` / `needs_repair` / `blocked`, bound to
  a hash of the task content.
- **Artefacts** (kept in a separate output directory, not inside the task): `result.json`, `run.json`,
  `events.jsonl`, `calls/` (exact prompts and responses), `reviews/`, `revisions/`, `probes/`, `trials/`.
  Probes are "never a published training task". Only the label travels with the task.
- **Where it runs.** Modal or Daytona only. "Remote routes have no local fallback."
- **Self-reported weakness.** "False acceptance during calibration": two generic probes missed an untested
  laziness requirement. They "aren't a complete adversarial suite".

**What it does not check** (searched; not found unless noted):

| Check | Status in `quality run` |
|---|---|
| Operator mutants of the changed lines | Not in the loop. Exists only inside `trajectory_to_env` `build` / `extend` (§6) |
| Several wrong variants per task | At most 4 probes in total, default 1 wrong |
| Hard-coded-answer cheat as a named probe | Not found. Leakage is a review criterion; CodeMidas alone adds an "adversarial attempt" stage |
| Flakiness reruns | Not in the loop. `pr_runtime` runs the reference three times and drops unstable tests; `extend` runs it twice |
| Interface traceability (static) | Not found. The reviewer is told to "Trace each central requirement to actual grading assertions", which is a model judgement |
| Regression / pass-to-pass set | Not created by the loop; depends on the generator |
| Behaviour overlap between tasks | Not found |
| Human audit | Not found |

---

## 5. Output format

**It is Harbor**, in two schema versions (`docs/concepts/tasks.mdx`). The `harbor` extra pins `harbor==0.25.0`.

Native pipelines, "Harbor 1.0 layout" (a `pr_runtime` task):

```
org__service-412
├── task.toml
├── instruction.md
├── environment/   Dockerfile, docker-compose.yaml
├── solution/      patch.diff, solve.sh
└── tests/         test.sh, verifier.py, launcher.py, grader_tools.py, f2p.json, p2p.json
```

Trimmed `task.toml` from the same doc:

```toml
version = "1.0"

[task]
name = "default/org__service-412"

[metadata.repo2env]
pipeline = "pr_runtime"
repo = "org/service"
ref = "3f2a9c1e…"                    # base commit
reference = "https://github.com/org/service/pull/412"
synthesis_llm = "anthropic/claude-sonnet-4-6"
content_hash = "sha256:…"

[metadata.repo2env.pr_runtime]
base_commit = "3f2a9c1e…"
fail_to_pass = ["tests/test_retry.py::test_timeout_is_respected"]
pass_to_pass = ["tests/test_retry.py::test_default_backoff"]

[metadata.repo2env.evaluation]
status = "unverified"
stage = "generation"
reason_codes = ["validation_not_run"]

[verifier]
environment_mode = "separate"        # grade in a fresh container from the task image
```

- **Base commit / version:** `ref` and `base_commit` under `[metadata.repo2env]`; recipes use
  `source_revision`. The environment image is "reset to the base commit".
- **Solution:** `solution/patch.diff` applied by `solve.sh` (native), or `solution/reference*` copied into
  place (recipes).
- **Tests:** `tests/`, uploaded only after the agent finishes. For runtime pipelines "`test.sh` carries the
  hidden test patch", with exact test IDs in `f2p.json` and `p2p.json`.
- Recipes and Tasksmith use "Harbor's schema 1.3" with `tests/Dockerfile`, `contract.json` and separate
  learner and verifier copies of the source, networking off.

---

## 6. Three yes/no questions

**Does any generator invent a feature that modifies existing application code and keeps a regression set?**
**No.** Each candidate misses one part:

| Generator | Invented? | Modifies existing code? | Regression set? | File |
|---|---|---|---|---|
| `code_instruct` | Yes | No ("Do not modify any existing files") | No | `pipelines/code_instruct.py` |
| `trajectory_to_env` `extend` | **No.** "The reference is the agent's project at the end of request k+1" from a recorded session | Yes | Yes: `test_existing_*` tests; "0 if any existing test fails" | `pipelines/trajectory/families/extend.py` |
| Tasksmith | No, a merged PR | Yes | Yes (F2P and P2P) | `docs/pipelines/tasksmith.md` |
| `codemidas` | No. "A reconstruction must describe behavior the original code already has, not a proposed extension." | Yes (bodies removed) | Not stated | `docs/pipelines/codemidas.md` |

`extend` deserves attention because it already has much of the team's planned evidence:
- An "Interface notes" section in the instruction, written by an LLM as a "contract: markdown with only the
  interface details your tests rely on that the request does not already fix".
- Tests sorted by execution. A "new" test "passes on the reference (twice) and fails on the start state";
  an "existing" test "passes on both".
- Up to 16 single-point operator mutants of the changed Python files (`pipelines/trajectory/mutants.py`, 74
  lines); the task is rejected below `MINIMUM_NEW_TESTS, MINIMUM_MUTANT_KILL_RATE = 5, 0.5`; the rate is
  written into `task.toml`.
- Trial matrix: `reference`, `reference_again`, `do_nothing`, `delete_project`.

Its limits: the test writer is shown the reference ("You are shown how the original agent implemented
it"); Python projects only; experimental; "Reference dataset: None published yet"; no yield or cost figures
for `extend` (the only run reported is a `repair` smoke test: "not a yield measurement: no collection has
been generated or published"); "Trace datasets often carry no license."

**Does anything handle feature-modification tasks where existing tests must change?** **No, not found.**
`extend` zeroes the reward if any existing test fails. `pr_runtime` treats whatever the PR's test patch
touches as fail-to-pass, with no separate class for tests that are expected to change.

**Does anything measure variation or deduplicate tasks?** **Deduplication yes, measurement no.**
- `code_instruct`: `task_fingerprints` in `_oss_instruct.py` rejects a task when "The first 80 characters of
  the problem, or the set of public names in the solution, match an earlier task in the run".
- `codemidas`: duplicate anchors "don't count as new tasks".
- `trajectory_to_env` only warns: "Tasks from one trajectory can be near-duplicates."
- A diversity metric, taxonomy of feature types, or pairwise behaviour comparison: not found.

---

## 7. Runtime requirements

| Question | Answer | Source |
|---|---|---|
| Docker | Required for native runtime pipelines and for running tasks locally. `pr_diff` generation needs none. | `docs/installation.mdx` |
| Python | 3.12 or later | same |
| GitHub CLI | `gh` is required for "Every GitHub API call during generation" | same |
| macOS | "Repo2RLEnv runs on Linux and macOS." | same |
| arm64 | Bootstrap platform is `Literal["linux/amd64", "linux/arm64"]`, default `linux/amd64` (`spec/input.py`). `trajectory_to_env` has `platform: native`, "faster on Apple silicon; validate on linux/amd64 before publishing". Their docs record one smoke run "on Apple silicon with `platform: native`" (40 Codex trajectories, `repair` family, 38 seconds). **Not tested by me.** |
| Model providers | Anything LiteLLM resolves: `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, `HF_TOKEN`, `TOGETHER_API_KEY`, `GROQ_API_KEY`, or a self-hosted OpenAI-compatible endpoint | `docs/installation.mdx` |
| Hugging Face Hub at runtime | In the code, Hub calls sit in `hub.py` (push/pull), `campaigns/release*.py`, `execution/hub_asset_*.py` (remote routes), and the `qa` trajectory family. `llm.py` uses `router.huggingface.co` only when the provider is `huggingface`. So native generation with an Anthropic or OpenAI key should not need huggingface.co. **Unverified: not run behind this proxy.** Pulling the published datasets does need it. |
| Remote accounts | Modal or Daytona for Tasksmith, all 16 recipes and `quality run` | `docs/installation.mdx` |
| Time per task | Not found for `code_instruct` or `extend`. Bootstrap is described as "5+ minutes" per repo. Sandbox timeout per test run defaults to 180 s. |
| Cost per task | `code_instruct` $0.038 synthesis only. Repository recipes $0.159 combined. CodeMidas $0.78–1.00 including review. **Tasksmith with the full quality loop: $12.99–15.08 per accepted task**, of which compute is $8.49. A single small quality-loop canary: $0.22 model + about $1.04 compute. | `docs/pipelines/economics.md`, `docs/pipelines/quality_loop.md` |

---

## 8. Build-on-it assessment

Context: 2.5 weeks; the team has a small Python skeleton (repo loader, package writer, 3-state matrix) with
generation stages stubbed; Docker is not yet installed; the hackathon's official interface is unpublished.

| | (a) Fork and extend Repo2RLEnv | (b) Keep the skeleton, borrow pieces | (c) Ignore it |
|---|---|---|---|
| What it means | Add a native generator through the `Pipeline` protocol (their guide says "100–300 lines" plus an RFC) and add probes to the quality loop | Own pipeline; copy or adapt named files and prompts under Apache-2.0 with attribution; emit Harbor-compatible output | Build everything alone, do not cite |
| Effort | Generator: moderate. Quality loop: high. It is about 4,700 lines, tied to their campaign ledger and to Modal/Daytona workers with "no local fallback" | Low to moderate. The useful pieces are small and self-contained | Lowest integration effort, highest build effort |
| Risk | High. Pre-alpha, 57,000 lines, daily commits, experimental interfaces "can change between releases", `harbor==0.25.0` pin, extra cloud account. A week could go on learning their internals. If the organisers' interface differs from Harbor, the fork is stranded | Low. The team controls its own format and schedule | A judge who knows Repo2RLEnv sees an unacknowledged overlap and weaker quality checks than a free tool offers |
| Honest claim | "A new generator and extra probes for Repo2RLEnv." Most of the working system would be theirs | "Our pipeline; these named parts are adapted from Repo2RLEnv." The forward-invention generator, the test card and the variation measure are the team's | Same as (b) but without the credit for knowing the field |
| How judges may see it | Solid engineering, low originality; hard to show what is the team's | Clear ownership plus evidence of field awareness. Declared reuse is allowed by the FAQ | Fine only if nobody checks |

**Recommendation: (b).** Keep the skeleton, borrow deliberately, and name Repo2RLEnv on the slide.

Worth borrowing (all Apache-2.0 own code; keep the licence header and list them in the submission):

| Piece | Path | Why |
|---|---|---|
| Operator mutants, 74 lines | `src/repo2rlenv/pipelines/trajectory/mutants.py` | Drop-in for the test card's mutant row |
| Variant × test calibration | `src/repo2rlenv/pipelines/trajectory/assets/calibrate.py` and the sorting logic in `families/extend.py` | Is the per-test-ID matrix: it writes `{variant: {test name: "passed" \| "failure" \| "error" \| "skipped"}}` for reference, reference again, stub, empty and each mutant |
| Feature-test prompt | `SYSTEM_PROMPT` and `INSTRUCTION` in `families/extend.py` | Contract section; "Import the project inside each test… a name the agent got wrong must fail only the tests that use it"; "Test what the request requires, not incidental choices" |
| Static gates | `check_test_strength`, `check_symbol_collision`, `task_fingerprints` in `pipelines/_oss_instruct.py` | Cheap pre-sandbox filters and a first dedup signal |
| Review prompt and probe protocol | `src/repo2rlenv/quality/loop/prompts/review.md` | Wording for wrong and alternative probes; the "completion marker" idea to tell a broken probe from a rejection |
| Label schema | `src/repo2rlenv/emitter/evaluation.py` (97 lines), `docs/pipelines/task_evaluation_labels.md` | Status, stage and reason codes bound to a content hash |
| Accounting definitions | `docs/pipelines/economics.md` "Measurement definitions" | Candidate yield vs export vs accepted; held vs accounted cost |

Two further steps:
- Make the team's package a valid Harbor task directory so `harbor run -a oracle` and `-a nop` work on it.
  Then `repo2rlenv validate --deep --oracle` is a free outside check. Running their `quality run` on a few of
  the team's tasks would be a strong cross-check, but needs a Modal or Daytona account.
- Spend half a day running `code_instruct` and, if session logs are available, `trajectory_to_env` with
  `families=[extend]` on one small repo once Docker is installed. That turns this desk review into observed
  behaviour and gives a baseline to compare against.

---

## 9. Differentiation table

Team's planned minimum version against Repo2RLEnv 0.9.6.

| Planned element | Repo2RLEnv | Evidence |
|---|---|---|
| Forward-invented feature that changes existing code in an application repo, with a regression set | **Does not** | `code_instruct` invents but writes one new file and has no regression set. `extend` and Tasksmith change existing code with a regression set, but take the feature from a recorded session or a merged PR (§6) |
| Interface section in the instruction | **Partly** | `extend` adds LLM-written "Interface notes"; `code_instruct` adds a fixed delivery contract. No static check that every symbol the tests use is stated: not found |
| Tests written from the instruction with the reference hidden | **Does not** | `code_instruct`: test and solution in one call. `extend`: "You are shown how the original agent implemented it". CodeMidas: tests built by executing the original. Tasksmith: the agent sees the PR diff |
| Per-test-ID 3-state matrix with stub control and reruns | **Partly** | `extend` computes outcomes per test for reference, reference again and start state; `build` adds a stub; `pr_runtime` runs the reference three times and records `flaky_dropped`. The matrix stays in a scratch directory; the task ships only the new/existing lists and counts |
| Test card: operator mutants | **Partly** | Only in `trajectory_to_env` `build` / `extend`: up to 16 mutants, kill rate in `task.toml`. Not in `code_instruct`, Tasksmith or `quality run` |
| Test card: about 5 LLM wrong variants | **Partly** | `quality run`: default one wrong-solution probe, at most 4 probes in total |
| Test card: hard-coded cheat | **Does not** (as a named probe) | Not found. Related but different: test-mutant tamper detection (`pipelines/_mutants.py`), a leakage review criterion, CodeMidas's adversarial attempt |
| Test card: one instruction-only independent solution | **Has** (in `quality run`) | Blind rollout from "the public instruction alone", reviewed by a model. One run. The "valid alternative" probe is a variation of the reference, not independent |
| Test card shipped inside the package | **Does not** | Only the label and a content hash are in `task.toml`. Probes, trials and reviews live in a separate output directory; probes are "never a published training task" |
| Pairwise variation table with a rename-only negative control | **Does not** | Only exact-ish dedup in `code_instruct` (`task_fingerprints`); a near-duplicate warning in `trajectory_to_env`. No metric found |
| Funnel and cost per accepted task | **Has** | `docs/pipelines/economics.md`: `code_instruct` 100/136 at $0.038; CodeMidas 213 → 128 → 101 → 100 at $0.78–1.00; Tasksmith $12.99–15.08 per accepted task. No funnel for `extend` |
| Blind human audit | **Does not** | All reviews are model-run. No human audit of generated tasks found |

**Reading the table.** Repo2RLEnv has each *kind* of check somewhere, but not together on one task type, and
never on an invented in-repo feature. The team's distinct ground is: invention that changes existing code;
tests written blind to the reference; a multi-variant test card that ships with the task; a variation
measure; a human audit. The funnel and cost ledger are table stakes, not a differentiator.
