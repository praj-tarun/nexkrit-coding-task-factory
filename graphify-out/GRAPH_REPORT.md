# Graph Report - nexkrit-coding-task-factory  (2026-11-29)

## Corpus Check
- 132 files · ~178,979 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 45 file(s) not represented in the graph (top: .diff 24, .toml 18, .example 1)
- WARNING: 45 of 179 files seen (25%) have no supported extractor and are missing from this graph entirely. It may look complete while representing only part of the codebase.

## Summary
- 1221 nodes · 2707 edges · 79 communities (55 shown, 24 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 227 edges (avg confidence: 0.87)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `a2ac43a8`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Reviewer Agent Personas
- Date and Card Utilities
- grade
- Patch and Hunk Application
- Stdlib Imports Cluster
- Agent Run Results
- Benchmark Checklists and Research
- pertest.py
- Budgeted Agent Runs
- Benchmark Quality Methods
- CLI Commands
- python_stub
- Agent Harnesses and CLIs
- Agent Tool Sandbox
- Sandbox
- Task Packaging and Setup
- Repo Benchmark Papers
- Reply
- Blind Test Generation
- LLM Message Protocol
- CI Workflow Jobs
- Tool Call Error Handling
- Django-Oscar Voucher Task
- Pipeline Factory Calls
- Track 1 Hackathon Rules
- Feature Task Benchmarks
- Express Evidence Cards
- Container Validation Tests
- Flaskr Body Limit Task
- Fake Transport Test Doubles
- pathlib
- models.py
- Evaluation Plan Phases
- Repo2RLEnv Integration Options
- SOTA Faithfulness Findings
- Package Command Tables
- Recipe Model Defaults
- DiffAndRecipeTests
- Judge Scoring and Variation
- Factory Workflow Concurrency
- Workflow Env and Steps
- Workflow Artifact Upload
- wrong_versions.py
- Django-Oscar Stable Search
- Petclinic Duplicate Bookings
- Reply
- Recipe Option Defaults
- Coding Benchmarks List
- Express Minimal Response Task
- junit.py
- Feature Taxonomy Gaps
- Flaskr Blog Search
- Budget Option Defaults
- Count Option Defaults
- Packages Option Defaults
- Flaskr Author Archive
- Realism Benchmarks
- Eval Frameworks and Standards
- SWE-EVO Benchmark
- Gemini CLI
- Terminal-Bench 2.0
- TestGenEval Benchmark
- BetterBench Benchmark
- Innodata
- SWE-bench Verified
- Task Factory Root
- guardrails.py
- test_grading.py
- test_stub.py
- HistoryTests

## God Nodes (most connected - your core abstractions)
1. `Sandbox` - 34 edges
2. `validate_in_container()` - 32 edges
3. `Toolbox` - 29 edges
4. `Reply` - 29 edges
5. `Recipe` - 29 edges
6. `Ledger` - 29 edges
7. `Factory` - 28 edges
8. `grade()` - 25 edges
9. `fresh_copy()` - 23 edges
10. `Usage` - 23 edges

## Surprising Connections (you probably didn't know these)
- `_ready()` --calls--> `Sandbox`  [INFERRED]
  tests/test_container_validation.py → src/task_factory/sandbox/container.py
- `run()` --calls--> `CmdResult`  [INFERRED]
  tests/test_grading.py → src/task_factory/repo/git.py
- `_ready()` --calls--> `Sandbox`  [INFERRED]
  tests/test_pipeline.py → src/task_factory/sandbox/container.py
- `run()` --calls--> `Factory`  [INFERRED]
  tests/test_pipeline.py → src/task_factory/generation/pipeline.py
- `PipelineWithGrid` --uses--> `Factory`  [INFERRED]
  tests/test_wrong_versions.py → src/task_factory/generation/pipeline.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Post body limit enforcement flow** — output_tasks_flaskr_post_body_character_limit_instruction_body_limit_5000, output_tasks_flaskr_post_body_character_limit_instruction_post_create_route, output_tasks_flaskr_post_body_character_limit_instruction_post_update_route [EXTRACTED 1.00]
- **The four repositories the factory has accepted tasks on** — docs_status_django_oscar, docs_status_spring_petclinic, docs_status_express, docs_status_flaskr [EXTRACTED 1.00]
- **Four bounded loops (repair, calibration, steering, shortcut audit)** — docs_research_sota_5_benchmark_quality_and_self_improvement_repair_loop, docs_research_sota_5_benchmark_quality_and_self_improvement_difficulty_calibration_loop, docs_research_sota_5_benchmark_quality_and_self_improvement_coverage_steering_loop, docs_research_sota_5_benchmark_quality_and_self_improvement_shortcut_auditor_loop [EXTRACTED 1.00]
- **Candidate build options M, M-, R, F** — docs_research_ideas_option_m, docs_research_ideas_option_m_minus, docs_research_ideas_option_r, docs_research_ideas_option_f [EXTRACTED 1.00]
- **Recommended default stack (mini-SWE-agent, Docker, Harbor)** — docs_research_sota_3_agents_harnesses_sandboxes_mini_swe_agent, docs_research_sota_3_agents_harnesses_sandboxes_docker_local, docs_research_sota_3_agents_harnesses_sandboxes_harbor [EXTRACTED 1.00]
- **Reviewer panel personas and their decision record** — claude_agents_task_benchmark_auditor_task_benchmark_auditor, claude_agents_task_product_owner_task_product_owner, claude_agents_task_repo_maintainer_task_repo_maintainer, claude_agents_task_test_engineer_task_test_engineer, claude_agents_task_variation_curator_task_variation_curator, docs_decisions_reviewer_panel [EXTRACTED 1.00]
- **Three task-generation families (mine, synthesize, mask)** — docs_research_sota_1_task_generation_pipelines_swe_rebench_v2, docs_research_sota_1_task_generation_pipelines_swe_smith, docs_research_sota_1_task_generation_pipelines_swe_flow [EXTRACTED 1.00]
- **Opt-in response behaviour settings** — output_tasks_express_opt_in_json_hijacking_prefix_instruction_json_hijacking_protection_setting, output_tasks_express_strict_jsonp_callback_names_instruction_jsonp_strict_callback_setting, lib_response_module [INFERRED 0.65]
- **Acceptance gate: validation matrix, wrong-version grid, strengthening round, generation results** — docs_hackathon_validation_matrix, docs_decisions_wrong_version_grid, docs_decisions_strengthening_round, docs_status_generation_results [INFERRED 0.75]
- **Track 1 judging rubric** — docs_raw_hackathon_info_judging_criteria, docs_raw_hackathon_page_evaluation_criteria, docs_research_judge_weighted_scoring, docs_research_judge_recommendation [INFERRED 0.75]
- **Preferred shipping selection flow** — output_tasks_django_oscar_preferred_default_shipping_methods_instruction_get_default_shipping_method, output_tasks_django_oscar_preferred_default_shipping_methods_instruction_preferred_method_codes, src_oscar_apps_shipping_repository_module [INFERRED 0.75]
- **Validity evidence pool (matrix plus wrong and independent solutions)** — docs_raw_hackathon_info_validation_matrix, docs_research_sota_validity_evidence_pool, docs_research_ideas_wrong_solution_pool, docs_research_ideas_independent_solution [INFERRED 0.75]

## Communities (79 total, 24 thin omitted)

### Community 0 - "Reviewer Agent Personas"
Cohesion: 0.07
Nodes (59): hackathon-judge reviewer agent, principal-investigator reviewer agent, Four known ways benchmark tasks go wrong, task-benchmark-auditor reviewer agent, task-product-owner reviewer agent, task-repo-maintainer reviewer agent, task-test-engineer reviewer agent, task-variation-curator reviewer agent (+51 more)

### Community 1 - "Date and Card Utilities"
Cohesion: 0.06
Nodes (36): card(), _cell(), _covered(), diff_size(), gallery(), _json(), ledger_events(), load_task() (+28 more)

### Community 2 - "grade"
Cohesion: 0.10
Nodes (7): _baseline_summary(), grade(), Grading, _passed(), graded(), GradeTests, StubAndRerunGradingTests

### Community 3 - "Patch and Hunk Application"
Cohesion: 0.11
Nodes (10): apply_hunks(), Hunk, is_code_line(), mechanical_versions(), _spread(), versions_from_edits(), WrongVersion, BuildingWrongVersions (+2 more)

### Community 4 - "Stdlib Imports Cluster"
Cohesion: 0.13
Nodes (10): size_label(), apply_diff(), CmdResult, diff_working_tree(), git(), head_commit(), run(), fetch_repo() (+2 more)

### Community 5 - "Agent Run Results"
Cohesion: 0.13
Nodes (5): Attempt, Factory, run(), instruction_problems(), _title()

### Community 6 - "Benchmark Checklists and Research"
Cohesion: 0.06
Nodes (40): Agentic Benchmark Checklist (ABC), Absolute Zero Reasoner, Agent Psychometrics, Anthropic task guidance, AutoBencher, BenchEvolver, BenchJack, BenchScope (+32 more)

### Community 7 - "pertest.py"
Cohesion: 0.09
Nodes (18): describe_run(), run_them(), summarise(), TestOutcome, Recipe, baseline(), _baseline_cache(), files_in_diff() (+10 more)

### Community 8 - "Budgeted Agent Runs"
Cohesion: 0.10
Nodes (8): AgentResult, metered_chat(), run_agent(), Budget, BudgetExceeded, Ledger, Usage, BudgetTests

### Community 9 - "Benchmark Quality Methods"
Cohesion: 0.07
Nodes (34): ABC checklist, ACH (Meta mutation-guided test generation), BenchJack, Between Spoilers and Guesswork, Change coverage, Differential testing between two solutions, e-Otter++, EvilGenie (+26 more)

### Community 10 - "CLI Commands"
Cohesion: 0.06
Nodes (32): cmd_analyze(), cmd_dashboard(), cmd_demo(), cmd_env(), cmd_generate(), cmd_harden(), cmd_validate(), _earlier_grid() (+24 more)

### Community 11 - "python_stub"
Cohesion: 0.10
Nodes (8): _functions(), walk(), python_stub(), _reindent(), _Source, function_bodies(), walk(), PythonStubTests

### Community 12 - "Agent Harnesses and CLIs"
Cohesion: 0.08
Nodes (29): Aider, arm64 portability, Claude Code headless / Agent SDK, OpenAI Codex CLI, Cost per task, Daytona sandboxes, Local Docker on macOS, FeatBench (+21 more)

### Community 13 - "Agent Tool Sandbox"
Cohesion: 0.11
Nodes (10): get_client(), ModelError, estimate_tokens(), _https_transport(), OpenAIClient, cost_usd(), Price, price_of() (+2 more)

### Community 14 - "Sandbox"
Cohesion: 0.11
Nodes (11): _environment(), GridOptions, Roles, Sandbox, SandboxConfig, SandboxError, run(), call() (+3 more)

### Community 15 - "Task Packaging and Setup"
Cohesion: 0.11
Nodes (24): Change2Task, Automated environment setup, Fail-to-pass validity rule, Harbor task packaging, LLM judges as weak filters, Yield of mined-PR pipelines, Multi-Docker-Eval, OpenAI SWE-bench Pro audit (Jul 2026) (+16 more)

### Community 16 - "Repo Benchmark Papers"
Cohesion: 0.09
Nodes (23): BugPilot, Commit0, CooperBench, NoCode-bench / Doc2Feat-Bench, FEA-Bench, FeatBench, FeatureArc, FeatureBench (+15 more)

### Community 17 - "Reply"
Cohesion: 0.26
Nodes (5): Reply, ToolCall, reply_from_dict(), reply_to_dict(), WrongWriter

### Community 18 - "Blind Test Generation"
Cohesion: 0.15
Nodes (21): Tests written blind to the reference, code_instruct pipeline, CodeMidas, trajectory_to_env extend family, Feature invention that modifies existing code, Funnel and cost accounting, Harbor task format (Repo2RLEnv output), Human audit gap (+13 more)

### Community 19 - "LLM Message Protocol"
Cohesion: 0.28
Nodes (7): hunt_gaps(), judge_survivors(), _material(), _one_call(), write_wrong_versions(), judge(), ModelClient

### Community 20 - "CI Workflow Jobs"
Cohesion: 0.10
Nodes (19): jobs, tests, name, on, pull_request, push, workflow_dispatch, permissions (+11 more)

### Community 21 - "Tool Call Error Handling"
Cohesion: 0.15
Nodes (5): _clip(), Toolbox, ToolError, AgentLoopTests, call()

### Community 22 - "Django-Oscar Voucher Task"
Cohesion: 0.17
Nodes (16): Accept labelled voucher codes evidence card, django-oscar repository at a5ed3c9c17d4, Accept labelled voucher codes ticket, BasketVoucherForm, VoucherAddView, VOUCHER: label prefix, Preferred default shipping methods evidence card, Repository.get_default_shipping_method (+8 more)

### Community 23 - "Pipeline Factory Calls"
Cohesion: 0.19
Nodes (6): call(), DescribeRun, PipelineOnFlaskr, _ready(), step(), TicketChecks

### Community 24 - "Track 1 Hackathon Rules"
Cohesion: 0.18
Nodes (15): Coding Task Factory (Track 1), Track 1 judging criteria, Prototype submission deadline (6 Dec 2026), Task package (task.toml, instruction.md, solution diff, tests), Mandatory 3-state validation matrix, Five evaluation criteria with indicative weights, Finalist support (AI credits, mentor connect), Innodata AI Hackathon (+7 more)

### Community 25 - "Feature Task Benchmarks"
Cohesion: 0.17
Nodes (15): BugPilot, FeatureBench, Forward-generated feature tasks, Longtail-SWE, Removal-based feature generation, Self-play SWE-RL, Solver-in-the-loop calibration, SWE-at-Scale (+7 more)

### Community 26 - "Express Evidence Cards"
Cohesion: 0.17
Nodes (15): lib/response.js module, Minimal responses evidence card, Opt-in JSON hijacking prefix evidence card, JSON hijacking prefix )]}', plus one LF byte, Opt-in JSON hijacking prefix ticket, json hijacking protection app setting, res.json, res.jsonp (+7 more)

### Community 28 - "Flaskr Body Limit Task"
Cohesion: 0.16
Nodes (14): examples/tutorial/flaskr/blog.py module, Post body character limit evidence card, 5000-character body limit, Body limit flash message, Post body character limit ticket, POST /create route, POST /<id>/update route, Reviewer panel brief for post body character limit (+6 more)

### Community 29 - "Fake Transport Test Doubles"
Cohesion: 0.29
Nodes (3): answer(), FakeTransport, OpenAIAdapterTests

### Community 31 - "models.py"
Cohesion: 0.17
Nodes (10): Strategy, StateOutcome, StateResult, TaskPackage, TaskType, _outcome(), _run_state(), validate_package() (+2 more)

### Community 32 - "Evaluation Plan Phases"
Cohesion: 0.20
Nodes (12): Blind human review of shipped tasks (P11), Forward feature generation (P1), Funnel and cost per accepted task (P8), Independent solution written from instruction alone (P4c), 24 Nov checkpoint (forward task must pass matrix), Option F (fuller version), Option M (reviewer's minimum), Option M- (checkpoint fallback) (+4 more)

### Community 33 - "Repo2RLEnv Integration Options"
Cohesion: 0.18
Nodes (11): Automatic interface section (P3), Option R (build on Repo2RLEnv), Repo2RLEnv borrow-don't-fork list, FeatureBench, Repo2RLEnv (Hugging Face, Apache-2.0), Change2Task (Microsoft, MIT), Fact check of SOTA.md section 9, FeatureBench factory ships a masking-based Python adapter (+3 more)

### Community 34 - "SOTA Faithfulness Findings"
Cohesion: 0.31
Nodes (11): SOTA.md faithfulness findings F1-F15, Principal Investigator review of Phase 0 corpus, FeatureLoop (Tencent), mini-SWE-agent, PROBE (formerly STING), Remaining gap: combination of four properties, State of the art: automated coding-task generation (Nov 2026), SWE-Future (Baidu) (+3 more)

### Community 35 - "Package Command Tables"
Cohesion: 0.18
Nodes (11): COMMAND, COUNT, MODEL, PACKAGES, RECIPE, TASK_FACTORY_BUDGET_USD, jobs, run (+3 more)

### Community 36 - "Recipe Model Defaults"
Cohesion: 0.20
Nodes (10): model, recipe, default, description, workflow_dispatch, default, description, options (+2 more)

### Community 38 - "Judge Scoring and Variation"
Cohesion: 0.25
Nodes (8): Pairwise variation table (P6), N1 evidence card and task gallery, Hackathon Judge persona, Judge weighted scoring of options, Research corpus plan, Design decisions D1-D7, Supervisor personas (Principal Investigator and Hackathon Judge), Cross-task variation measure is undefined

### Community 39 - "Factory Workflow Concurrency"
Cohesion: 0.25
Nodes (7): concurrency, cancel-in-progress, group, name, on, permissions, contents

### Community 40 - "Workflow Env and Steps"
Cohesion: 0.29
Nodes (7): OPENAI_API_KEY, steps, env, if, name, run, uses

### Community 41 - "Workflow Artifact Upload"
Cohesion: 0.29
Nodes (7): with, if-no-files-found, name, path, python-version, ref, retention-days

### Community 42 - "wrong_versions.py"
Cohesion: 0.15
Nodes (10): _slug(), base_contents(), _bump(), _first(), line_changes(), parse_diff(), _read(), reference_contents() (+2 more)

### Community 43 - "Django-Oscar Stable Search"
Cohesion: 0.33
Nodes (7): Stable search ordering, Backend title field convention (title_s, title_exact), Product title tie-breaker for explicit sorts, Post ID tie-breaker for equal sort keys, Newest, Oldest and Title A-Z sort links, Sort posts by date or title, sort query parameter

### Community 44 - "Petclinic Duplicate Bookings"
Cohesion: 0.33
Nodes (7): Prevent duplicate visit bookings evidence card, duplicate.visitDate field error, New visit form route, OwnerRepository.save, Pet.getVisits() saved visits, Prevent duplicate visit bookings ticket, VisitController

### Community 45 - "Reply"
Cohesion: 0.10
Nodes (8): client(), NotConfiguredClient, ScriptedClient, ToolSpec, RecordingClient, ReplayClient, RecordingTests, reply()

### Community 46 - "Recipe Option Defaults"
Cohesion: 0.40
Nodes (5): default, description, options, type, command

### Community 47 - "Coding Benchmarks List"
Cohesion: 0.50
Nodes (4): LiveCodeBench, SWE-bench, SWE-bench Verified, OpenAI SWE-bench Verified and SWE-bench Pro audits

### Community 48 - "Express Minimal Response Task"
Cohesion: 0.67
Nodes (4): Minimal responses for write requests ticket, Prefer return=minimal request header, Preference-Applied response header, res.send

### Community 49 - "junit.py"
Cohesion: 0.15
Nodes (7): failure_messages(), _outcome(), parse_junit(), parse_junit_files(), test_id(), FailureMessages, JUnitParsing

### Community 50 - "Feature Taxonomy Gaps"
Cohesion: 0.67
Nodes (3): Feature taxonomy gap, RACE-bench, SWE-Compass

### Community 51 - "Flaskr Blog Search"
Cohesion: 1.00
Nodes (3): Blog index route GET /, Blog search form with q input, Search posts on the blog index

### Community 52 - "Budget Option Defaults"
Cohesion: 0.67
Nodes (3): default, description, budget

### Community 53 - "Count Option Defaults"
Cohesion: 0.67
Nodes (3): default, description, count

### Community 54 - "Packages Option Defaults"
Cohesion: 0.67
Nodes (3): packages, default, description

### Community 55 - "Flaskr Author Archive"
Cohesion: 1.00
Nodes (3): Author archive route /author/<author_id>, Author username link on blog index, Add a personal post archive

### Community 75 - "guardrails.py"
Cohesion: 0.19
Nodes (9): _changed_lines(), _is_code(), leaked_lines(), _norm(), package_problems(), trivial_change(), diff(), LeakageTests (+1 more)

### Community 77 - "test_stub.py"
Cohesion: 0.21
Nodes (3): stub_files(), _parses(), StubFilesTests

## Ambiguous Edges - Review These
- `Fact check of SOTA.md section 9` → `SOTA.md faithfulness findings F1-F15`  [AMBIGUOUS]
  docs/research/REVIEW.md · relation: conceptually_related_to

## Knowledge Gaps
- **120 isolated node(s):** `task-factory`, `principal-investigator reviewer agent`, `Open problems (dashboard)`, `gpt-6.1-terra (generation model)`, `Funnel report (11 candidates, 8 accepted)` (+115 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 375 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **24 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Toolbox` connect `Tool Call Error Handling` to `Stdlib Imports Cluster`, `Agent Run Results`, `Budgeted Agent Runs`, `Reply`, `pathlib`?**
  _High betweenness centrality (0.029) - this node is a cross-community bridge._
- **Are the 11 inferred relationships involving `Sandbox` (e.g. with `CmdResult` and `Recipe`) actually correct?**
  _`Sandbox` has 11 INFERRED edges - model-reasoned connections that need verification._
- **What connects `task-factory`, `principal-investigator reviewer agent`, `Open problems (dashboard)` to the rest of the system?**
  _120 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Reviewer Agent Personas` be split into smaller, more focused modules?**
  _Cohesion score 0.0701344243132671 - nodes in this community are weakly interconnected._
- **Why does `validate_in_container()` connect `pertest.py` to `grade`, `Stdlib Imports Cluster`, `Agent Run Results`, `CLI Commands`, `wrong_versions.py`, `guardrails.py`, `Sandbox`, `Container Validation Tests`, `models.py`?**
  _High betweenness centrality (0.027) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `validate_in_container()` (e.g. with `.image_id()` and `.is_protected()`) actually correct?**
  _`validate_in_container()` has 4 INFERRED edges - model-reasoned connections that need verification._

### Low-confidence Hints
_AMBIGUOUS edges — the extractor was unsure. Verify before acting on these._

- **What is the exact relationship between `Fact check of SOTA.md section 9` and `SOTA.md faithfulness findings F1-F15`?**
  _Edge tagged AMBIGUOUS (relation: conceptually_related_to) - confidence is low._