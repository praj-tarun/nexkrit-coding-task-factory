# Graph Report - graph  (2026-11-30)

## Corpus Check
- cluster-only mode — file stats not available

## Summary
- 1473 nodes · 3173 edges · 93 communities (66 shown, 27 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 323 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `dbaf4467`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Factory
- cli.py
- cards.py
- grade
- diff.py
- Agent Run Results
- Benchmark Checklists and Research
- Validity gates before difficulty signals
- Budgeted Agent Runs
- Benchmark Quality Methods
- Test fairness
- Reply
- Harbor
- Task Packaging and Setup
- Repo Benchmark Papers
- Guardrails (current + planned)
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
- ScriptedClient
- Decisions log
- Evaluation Plan Phases
- Repo2RLEnv Integration Options
- SOTA Faithfulness Findings
- Package Command Tables
- Recipe Model Defaults
- ContainerValidation
- Judge Scoring and Variation
- Factory Workflow Concurrency
- Workflow Env and Steps
- Workflow Artifact Upload
- PipelineWithGrid
- Django-Oscar Stable Search
- Petclinic Duplicate Bookings
- CmdResult
- Recipe Option Defaults
- Coding Benchmarks List
- Express Minimal Response Task
- State of the art: automated coding-task generation (Nov 2026)
- Feature Taxonomy Gaps
- Flaskr Blog Search
- Budget Option Defaults
- Count Option Defaults
- Packages Option Defaults
- Flaskr Author Archive
- Realism Benchmarks
- Eval Frameworks and Standards
- Package Entry Docs
- SWE-EVO Benchmark
- Gemini CLI
- Terminal-Bench 2.0
- TestGenEval Benchmark
- BetterBench Benchmark
- Innodata
- SWE-bench Verified
- Task Factory Root
- Feature taxonomy gap
- Generation Package Init
- LLM Package Init
- Packaging Package Init
- packages
- Results Package Init
- RealSWE
- Validation Package Init
- principal-investigator reviewer agent
- SWE-EVO
- Gemini CLI
- Terminal-Bench 2.0
- TestGenEval
- BetterBench
- Innodata
- SWE-bench Verified
- SWE-bench Verified annotation rubric
- task-factory

## God Nodes (most connected - your core abstractions)
1. `Sandbox` - 47 edges
2. `Factory` - 46 edges
3. `Toolbox` - 37 edges
4. `validate_in_container()` - 32 edges
5. `Reply` - 31 edges
6. `ScriptedClient` - 31 edges
7. `grade()` - 27 edges
8. `PipelineOnFlaskr` - 26 edges
9. `fresh_copy()` - 26 edges
10. `ModelError` - 24 edges

## Surprising Connections (you probably didn't know these)
- `Build order` --semantically_similar_to--> `Roadmap (17 of 22 milestones done)`  [INFERRED] [semantically similar]
  docs/STATUS.md → DASHBOARD.md
- `R2E-Gym / SWE-Gen (back-translation, discriminative tests)` --semantically_similar_to--> `Wrong-version grid (tests must catch >=80% of wrong versions)`  [INFERRED] [semantically similar]
  docs/RELATED_WORK.md → README.md
- `Known gaps in the checker and the pipeline` --semantically_similar_to--> `Open problem: the gate is only as sharp as its wrong versions`  [INFERRED] [semantically similar]
  docs/STATUS.md → DASHBOARD.md
- `Grid self-check: 40 reviewer-written wrong versions replayed, all verdicts agree` --references--> `Wrong-version grid (tests must catch >=80% of wrong versions)`  [INFERRED]
  docs/STATUS.md → README.md
- `SWE-rebench three-part validity rule` --semantically_similar_to--> `Three-state check (baseline pass, reference applied pass, feature removed fail)`  [INFERRED] [semantically similar]
  docs/RELATED_WORK.md → README.md

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Post body limit enforcement flow** — output_tasks_flaskr_post_body_character_limit_instruction_body_limit_5000, output_tasks_flaskr_post_body_character_limit_instruction_post_create_route, output_tasks_flaskr_post_body_character_limit_instruction_post_update_route [EXTRACTED 1.00]
- **Express tasks that all change lib/response.js** — output_tasks_express_minimal_responses_for_write_requests_card_task, output_tasks_express_opt_in_json_hijacking_prefix_card_task, output_tasks_express_strict_jsonp_callback_names_card_task [EXTRACTED 1.00]
- **Four bounded loops (repair, calibration, steering, shortcut audit)** — docs_research_sota_5_benchmark_quality_and_self_improvement_repair_loop, docs_research_sota_5_benchmark_quality_and_self_improvement_difficulty_calibration_loop, docs_research_sota_5_benchmark_quality_and_self_improvement_coverage_steering_loop, docs_research_sota_5_benchmark_quality_and_self_improvement_shortcut_auditor_loop [EXTRACTED 1.00]
- **Generation roles feeding the acceptance gate** — readme_proposer, readme_implementer, readme_test_writer, readme_three_state_check, readme_wrong_version_grid, dashboard_gap_hunter, dashboard_strengthening_round [EXTRACTED 1.00]
- **Candidate build options M, M-, R, F** — docs_research_ideas_option_m, docs_research_ideas_option_m_minus, docs_research_ideas_option_r, docs_research_ideas_option_f [EXTRACTED 1.00]
- **Recommended default stack (mini-SWE-agent, Docker, Harbor)** — docs_research_sota_3_agents_harnesses_sandboxes_mini_swe_agent, docs_research_sota_3_agents_harnesses_sandboxes_docker_local, docs_research_sota_3_agents_harnesses_sandboxes_harbor [EXTRACTED 1.00]
- **Remaining work before the 6 Dec submission** — dashboard_todo_reviewer_panel, dashboard_todo_author_review, dashboard_inprogress_demo_recording, dashboard_todo_code_freeze, dashboard_todo_deck_video, dashboard_todo_submission [EXTRACTED 1.00]
- **Three task-generation families (mine, synthesize, mask)** — docs_research_sota_1_task_generation_pipelines_swe_rebench_v2, docs_research_sota_1_task_generation_pipelines_swe_smith, docs_research_sota_1_task_generation_pipelines_swe_flow [EXTRACTED 1.00]
- **Opt-in response behaviour settings** — output_tasks_express_opt_in_json_hijacking_prefix_instruction_json_hijacking_protection_setting, output_tasks_express_strict_jsonp_callback_names_instruction_jsonp_strict_callback_setting [INFERRED 0.65]
- **Track 1 judging rubric** — docs_raw_hackathon_info_judging_criteria, docs_raw_hackathon_page_evaluation_criteria, docs_research_judge_weighted_scoring, docs_research_judge_recommendation [INFERRED 0.75]
- **Preferred shipping selection flow** — output_tasks_django_oscar_preferred_default_shipping_methods_instruction_get_default_shipping_method, output_tasks_django_oscar_preferred_default_shipping_methods_instruction_preferred_method_codes [INFERRED 0.75]
- **Validity evidence pool (matrix plus wrong and independent solutions)** — docs_raw_hackathon_info_validation_matrix, docs_research_sota_validity_evidence_pool, docs_research_ideas_wrong_solution_pool, docs_research_ideas_independent_solution [INFERRED 0.75]
- **Open requirement-coverage gaps across tasks** — output_tasks_django_oscar_accept_labelled_voucher_codes_card_open_gap_trailing_whitespace, output_tasks_django_oscar_preferred_default_shipping_methods_card_open_req6_no_evidence, output_tasks_express_opt_in_json_hijacking_prefix_card_open_req6_no_evidence, output_tasks_express_strict_jsonp_callback_names_card_open_gap_trailing_newline, output_tasks_flaskr_post_body_character_limit_card_open_req6_no_evidence [INFERRED 0.85]
- **Prior work informing validity checks and guardrails** — docs_related_work_swe_rebench, docs_related_work_swe_smith, docs_related_work_swe_gym, docs_related_work_r2e_gym, docs_related_work_harbor [INFERRED 0.85]
- **Task validation pipeline: three-state check, stub control, wrong-version grid with gap hunters** — three_state_check, stub_control_check, wrong_version_grid, gap_hunter_wrong_versions [INFERRED 0.85]

## Communities (93 total, 27 thin omitted)

### Community 0 - "Factory"
Cohesion: 0.05
Nodes (19): AgentResult, Attempt, Factory, run_them(), instruction_problems(), _tagged(), _title(), TaskPackage (+11 more)

### Community 1 - "cli.py"
Cohesion: 0.05
Nodes (32): _attempts(), cmd_analyze(), cmd_dashboard(), cmd_demo(), cmd_env(), cmd_generate(), one(), cmd_harden() (+24 more)

### Community 2 - "cards.py"
Cohesion: 0.07
Nodes (29): card(), card_for(), cell(), _covered(), gallery(), _json(), judged(), load_all() (+21 more)

### Community 3 - "grade"
Cohesion: 0.06
Nodes (18): _outcome(), _read(), read_reports(), _root(), summarise(), test_id(), TestOutcome, _baseline_summary() (+10 more)

### Community 4 - "diff.py"
Cohesion: 0.05
Nodes (23): changed_lines(), FileDiff, files(), _header_paths(), Hunk, hunks(), _name(), parse() (+15 more)

### Community 5 - "Agent Run Results"
Cohesion: 0.05
Nodes (50): gpt-6.1-terra (task-making model), gpt-6-luna (task-making model), Reference change: src/oscar/apps/basket/views.py, Evidence card: Accept labelled voucher codes, Open gap: trailing-whitespace remainder wrong version got past tests (req 2 partly covered), Task: Accept labelled voucher codes (VOUCHER: prefix), Finished milestone: labelled voucher codes task accepted, Warning: only 9 of 21 new tests depend on the feature (+42 more)

### Community 6 - "Benchmark Checklists and Research"
Cohesion: 0.10
Nodes (11): _environment(), Sandbox, SandboxConfig, SandboxError, _ready(), _ready(), GitConfigCannotRunOnTheHost, NothingIsLeftBehind (+3 more)

### Community 7 - "Validity gates before difficulty signals"
Cohesion: 0.06
Nodes (40): Agentic Benchmark Checklist (ABC), Absolute Zero Reasoner, Agent Psychometrics, Anthropic task guidance, AutoBencher, BenchEvolver, BenchJack, BenchScope (+32 more)

### Community 8 - "Budgeted Agent Runs"
Cohesion: 0.09
Nodes (10): _functions(), walk(), python_stub(), _reindent(), _Source, stub_files(), function_bodies(), walk() (+2 more)

### Community 9 - "Benchmark Quality Methods"
Cohesion: 0.08
Nodes (12): run(), _slug(), load_recipe(), _is_code(), is_code_line(), read_files(), _bump(), _first() (+4 more)

### Community 10 - "Test fairness"
Cohesion: 0.07
Nodes (34): ABC checklist, ACH (Meta mutation-guided test generation), BenchJack, Between Spoilers and Guesswork, Change coverage, Differential testing between two solutions, e-Otter++, EvilGenie (+26 more)

### Community 11 - "Reply"
Cohesion: 0.14
Nodes (9): client(), Reply, ToolSpec, RecordingClient, ReplayClient, reply_from_dict(), reply_to_dict(), RecordingTests (+1 more)

### Community 13 - "Harbor"
Cohesion: 0.08
Nodes (29): Aider, arm64 portability, Claude Code headless / Agent SDK, OpenAI Codex CLI, Cost per task, Daytona sandboxes, Local Docker on macOS, FeatBench (+21 more)

### Community 15 - "Task Packaging and Setup"
Cohesion: 0.12
Nodes (5): Budget, BudgetExceeded, Ledger, Usage, BudgetTests

### Community 16 - "Repo Benchmark Papers"
Cohesion: 0.14
Nodes (6): StateOutcome, TaskType, _dump_toml(), _toml_value(), analyze_repo(), _detect_test_command()

### Community 17 - "Guardrails (current + planned)"
Cohesion: 0.12
Nodes (17): Milestone done: Cheap guardrails (leakage check, git history stripped, trivial diffs rejected), Open problem: django-oscar suite hangs until the 15-minute limit, Guardrails (current + planned), PLANNED: Dedupe or diversity check across proposed tasks, PLANNED: Export to Harbor format (solve.sh / test.sh / reward), PLANNED: LLM-judge rubric (SWE-bench Verified style), Harbor task format (Terminal-Bench 2.0 harness), LiveCodeBench (time-window contamination control) (+9 more)

### Community 18 - "Blind Test Generation"
Cohesion: 0.13
Nodes (9): apply_hunks(), mechanical_versions(), _parses(), _spread(), versions_from_edits(), WrongVersion, BuildingWrongVersions, v() (+1 more)

### Community 19 - "LLM Message Protocol"
Cohesion: 0.11
Nodes (24): Change2Task, Automated environment setup, Fail-to-pass validity rule, Harbor task packaging, LLM judges as weak filters, Yield of mined-PR pipelines, Multi-Docker-Eval, OpenAI SWE-bench Pro audit (Jul 2026) (+16 more)

### Community 20 - "CI Workflow Jobs"
Cohesion: 0.17
Nodes (4): _clip(), Toolbox, ToolError, AFailedToolIsAnErrorForTheModel

### Community 21 - "Tool Call Error Handling"
Cohesion: 0.09
Nodes (23): BugPilot, Commit0, CooperBench, NoCode-bench / Doc2Feat-Bench, FEA-Bench, FeatBench, FeatureArc, FeatureBench (+15 more)

### Community 22 - "Django-Oscar Voucher Task"
Cohesion: 0.15
Nodes (7): get_client(), ModelError, estimate_tokens(), OpenAIClient, chat(), chat(), AnUnreadableReplyIsAModelError

### Community 23 - "Pipeline Factory Calls"
Cohesion: 0.16
Nodes (10): apply_diff(), diff_working_tree(), git(), git_cmd(), head_commit(), run(), fetch_repo(), fresh_copy() (+2 more)

### Community 24 - "Track 1 Hackathon Rules"
Cohesion: 0.15
Nodes (21): Tests written blind to the reference, code_instruct pipeline, CodeMidas, trajectory_to_env extend family, Feature invention that modifies existing code, Funnel and cost accounting, Harbor task format (Repo2RLEnv output), Human audit gap (+13 more)

### Community 25 - "Feature Task Benchmarks"
Cohesion: 0.31
Nodes (5): Roles, call(), PipelineOnFlaskr, run(), step()

### Community 26 - "Express Evidence Cards"
Cohesion: 0.11
Nodes (14): Milestone done: Stub control and reruns of tests-only state (29 Nov; django-oscar re-checks pending), Open problems (dashboard), Open problem: cloud run can fail while building an environment, Open problem: the gate is only as sharp as its wrong versions, Open problem: django-oscar tests lost on two-core GitHub runner, Open problem: yield figures rest on a handful of candidates, Open problem: tasks spread unevenly across repositories, R2E-Gym / SWE-Gen (back-translation, discriminative tests) (+6 more)

### Community 27 - "Container Validation Tests"
Cohesion: 0.10
Nodes (19): jobs, tests, name, on, pull_request, push, workflow_dispatch, permissions (+11 more)

### Community 28 - "Flaskr Body Limit Task"
Cohesion: 0.11
Nodes (17): IN PROGRESS: Demo mode and model choice per role (first Flask recording still to make), Milestone done: Checker three states in containers, graded per test, Milestone done: Six to eight accepted tasks (eight on 23 Nov, all four repos), Milestone done: Evidence card per task (CARD.md) and task gallery, Milestone done: Runs on GitHub's servers; own tests on every push, Milestone done: Generation on a real model (proposer, implementer, test writer), Milestone done: Interface section with requirement-to-test map (29 Nov; 47 of 52 requirements covered), Milestone done: Same pipeline on second and third stack (Java, JavaScript) (+9 more)

### Community 29 - "Fake Transport Test Doubles"
Cohesion: 0.14
Nodes (11): Architecture & roadmap, Known limitations (hand-written recipes, root-owned container files), Roadmap tiers: Gates, Floor, Margin, Transparency requirements (reused components, manual-edit log, secrets), Architecture slide (slide 7), Process flow slide (slide 5), Proposed slide content, Coding Task Factory (README) (+3 more)

### Community 30 - "ScriptedClient"
Cohesion: 0.24
Nodes (5): GridOptions, ScriptedClient, RepoProfile, TaskSpec, OneCrashDoesNotEndTheBatch

### Community 31 - "Decisions log"
Cohesion: 0.15
Nodes (6): Decisions log, gpt-6.1-terra ($1 / $5 per million tokens), gpt-6-luna ($0.10 / $0.50 per million tokens), Generation results so far, Grid self-check: 40 reviewer-written wrong versions replayed, all verdicts agree, Test writer role (tests from the ticket alone, never reads the reference)

### Community 32 - "Evaluation Plan Phases"
Cohesion: 0.17
Nodes (16): hackathon-judge reviewer agent, Four known ways benchmark tasks go wrong, task-benchmark-auditor reviewer agent, task-product-owner reviewer agent, task-repo-maintainer reviewer agent, task-test-engineer reviewer agent, task-variation-curator reviewer agent, Submission deck template and slide plan (DECK.md) (+8 more)

### Community 33 - "Repo2RLEnv Integration Options"
Cohesion: 0.20
Nodes (15): Accepted tasks (8 of 8 wanted), Task: Accept labelled voucher codes (django-oscar), Task: Preferred default shipping methods (django-oscar), Task: Minimal responses for write requests (express), Task: Opt-in JSON hijacking prefix (express), Task: Strict JSONP callback names (express), Task: Post body character limit (flaskr), Milestone done: Repositories trialled in containers (21 Nov) (+7 more)

### Community 34 - "SOTA Faithfulness Findings"
Cohesion: 0.18
Nodes (15): Coding Task Factory (Track 1), Track 1 judging criteria, Prototype submission deadline (6 Dec 2026), Task package (task.toml, instruction.md, solution diff, tests), Mandatory 3-state validation matrix, Five evaluation criteria with indicative weights, Finalist support (AI credits, mentor connect), Innodata AI Hackathon (+7 more)

### Community 35 - "Package Command Tables"
Cohesion: 0.17
Nodes (15): BugPilot, FeatureBench, Forward-generated feature tasks, Longtail-SWE, Removal-based feature generation, Self-play SWE-RL, Solver-in-the-loop calibration, SWE-at-Scale (+7 more)

### Community 36 - "Recipe Model Defaults"
Cohesion: 0.20
Nodes (4): _https_transport(), cost_usd(), Price, price_of()

### Community 38 - "Judge Scoring and Variation"
Cohesion: 0.16
Nodes (13): Model spend $1.14 of $2.00, Milestone done: Funnel report (candidates, rejections by reason, cost per task), Coding Task Factory progress dashboard, Rejected candidates (3), Rejected: Add a personal post archive (flaskr), Rejected: Sort posts by date or title (flaskr), Rejected: Stable search ordering (django-oscar), Build order (+5 more)

### Community 39 - "Factory Workflow Concurrency"
Cohesion: 0.21
Nodes (4): metered_chat(), run_agent(), AgentLoopTests, call()

### Community 40 - "Workflow Env and Steps"
Cohesion: 0.30
Nodes (4): ToolCall, answer(), FakeTransport, OpenAIAdapterTests

### Community 41 - "Workflow Artifact Upload"
Cohesion: 0.15
Nodes (12): Owner check pending: GitHub Actions minutes left, Owner decision pending: policy on hand-fixed tasks, Owner decision pending: when the repository may be made public, Owner decision pending: which accepted tasks may ship, Owner decision pending: raise the spending cap, Owner input pending: team leader name for slide 1, TODO: Reviewer panel inside pipeline on a different model family (30 Nov; needs second vendor key), Waiting on the owner (open items) (+4 more)

### Community 42 - "PipelineWithGrid"
Cohesion: 0.29
Nodes (4): call(), PipelineWithGrid, step(), WrongWriter

### Community 43 - "Django-Oscar Stable Search"
Cohesion: 0.20
Nodes (12): Blind human review of shipped tasks (P11), Forward feature generation (P1), Funnel and cost per accepted task (P8), Independent solution written from instruction alone (P4c), 24 Nov checkpoint (forward task must pass matrix), Option F (fuller version), Option M (reviewer's minimum), Option M- (checkpoint fallback) (+4 more)

### Community 44 - "Petclinic Duplicate Bookings"
Cohesion: 0.32
Nodes (6): hunt_gaps(), judge_survivors(), _material(), _one_call(), write_wrong_versions(), ModelClient

### Community 45 - "CmdResult"
Cohesion: 0.24
Nodes (6): describe_run(), CmdResult, Run, BaselineGuardTests, run(), DescribeRun

### Community 48 - "Express Minimal Response Task"
Cohesion: 0.18
Nodes (11): Automatic interface section (P3), Option R (build on Repo2RLEnv), Repo2RLEnv borrow-don't-fork list, FeatureBench, Repo2RLEnv (Hugging Face, Apache-2.0), Change2Task (Microsoft, MIT), Fact check of SOTA.md section 9, FeatureBench factory ships a masking-based Python adapter (+3 more)

### Community 49 - "State of the art: automated coding-task generation (Nov 2026)"
Cohesion: 0.31
Nodes (11): SOTA.md faithfulness findings F1-F15, Principal Investigator review of Phase 0 corpus, FeatureLoop (Tencent), mini-SWE-agent, PROBE (formerly STING), Remaining gap: combination of four properties, State of the art: automated coding-task generation (Nov 2026), SWE-Future (Baidu) (+3 more)

### Community 50 - "Feature Taxonomy Gaps"
Cohesion: 0.18
Nodes (11): COMMAND, COUNT, MODEL, PACKAGES, RECIPE, TASK_FACTORY_BUDGET_USD, jobs, run (+3 more)

### Community 51 - "Flaskr Blog Search"
Cohesion: 0.24
Nodes (11): JSON hijacking prefix )]}', plus one LF byte, Opt-in JSON hijacking prefix ticket, json hijacking protection app setting, res.json, res.jsonp, res.send (delegating case), jsonp callback name app setting, jsonp strict callback app setting (+3 more)

### Community 52 - "Budget Option Defaults"
Cohesion: 0.20
Nodes (10): model, recipe, default, description, workflow_dispatch, default, description, options (+2 more)

### Community 53 - "Count Option Defaults"
Cohesion: 0.20
Nodes (10): 5000-character body limit, Body limit flash message, Post body character limit ticket, POST /create route, POST /<id>/update route, Reviewer panel brief for post body character limit, Keep control characters out of pet names ticket, 30 UTF-16 code unit pet name size limit (+2 more)

### Community 54 - "Packages Option Defaults"
Cohesion: 0.25
Nodes (8): Pairwise variation table (P6), N1 evidence card and task gallery, Hackathon Judge persona, Judge weighted scoring of options, Research corpus plan, Design decisions D1-D7, Supervisor personas (Principal Investigator and Hackathon Judge), Cross-task variation measure is undefined

### Community 55 - "Flaskr Author Archive"
Cohesion: 0.25
Nodes (7): concurrency, cancel-in-progress, group, name, on, permissions, contents

### Community 56 - "Realism Benchmarks"
Cohesion: 0.29
Nodes (7): OPENAI_API_KEY, steps, env, if, name, run, uses

### Community 57 - "Eval Frameworks and Standards"
Cohesion: 0.29
Nodes (7): with, if-no-files-found, name, path, python-version, ref, retention-days

### Community 58 - "Package Entry Docs"
Cohesion: 0.33
Nodes (7): Stable search ordering, Backend title field convention (title_s, title_exact), Product title tie-breaker for explicit sorts, Post ID tie-breaker for equal sort keys, Newest, Oldest and Title A-Z sort links, Sort posts by date or title, sort query parameter

### Community 61 - "Terminal-Bench 2.0"
Cohesion: 0.40
Nodes (5): default, description, options, type, command

### Community 62 - "TestGenEval Benchmark"
Cohesion: 0.50
Nodes (5): Repository.get_default_shipping_method, Invalid shipping method preferences error, Preferred default shipping methods ticket, preferred_method_codes argument, Reviewer panel brief for preferred default shipping methods

### Community 63 - "BetterBench Benchmark"
Cohesion: 0.40
Nodes (5): duplicate.visitDate field error, New visit form route, OwnerRepository.save, Pet.getVisits() saved visits, Prevent duplicate visit bookings ticket

### Community 64 - "Innodata"
Cohesion: 0.50
Nodes (4): LiveCodeBench, SWE-bench, SWE-bench Verified, OpenAI SWE-bench Verified and SWE-bench Pro audits

### Community 65 - "SWE-bench Verified"
Cohesion: 0.67
Nodes (4): Accept labelled voucher codes ticket, BasketVoucherForm, VoucherAddView, VOUCHER: label prefix

### Community 66 - "Task Factory Root"
Cohesion: 0.67
Nodes (4): Minimal responses for write requests ticket, Prefer return=minimal request header, Preference-Applied response header, res.send

### Community 67 - "Feature taxonomy gap"
Cohesion: 0.67
Nodes (3): Feature taxonomy gap, RACE-bench, SWE-Compass

### Community 68 - "Generation Package Init"
Cohesion: 1.00
Nodes (3): Blog index route GET /, Blog search form with q input, Search posts on the blog index

### Community 69 - "LLM Package Init"
Cohesion: 0.67
Nodes (3): default, description, budget

### Community 70 - "Packaging Package Init"
Cohesion: 0.67
Nodes (3): default, description, count

### Community 71 - "packages"
Cohesion: 0.67
Nodes (3): packages, default, description

### Community 72 - "Results Package Init"
Cohesion: 1.00
Nodes (3): Author archive route /author/<author_id>, Author username link on blog index, Add a personal post archive

## Ambiguous Edges - Review These
- `Fact check of SOTA.md section 9` → `SOTA.md faithfulness findings F1-F15`  [AMBIGUOUS]
  docs/research/REVIEW.md · relation: conceptually_related_to

## Knowledge Gaps
- **171 isolated node(s):** `task-factory`, `Property-based tests`, `ABC checklist`, `BenchJack`, `EvilGenie` (+166 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 496 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **27 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Factory` connect `Factory` to `cli.py`, `cards.py`, `Benchmark Checklists and Research`, `PipelineWithGrid`, `Petclinic Duplicate Bookings`, `Repo Benchmark Papers`, `CI Workflow Jobs`, `Django-Oscar Voucher Task`, `Feature Task Benchmarks`, `ScriptedClient`?**
  _High betweenness centrality (0.035) - this node is a cross-community bridge._
- **Are the 17 inferred relationships involving `Sandbox` (e.g. with `Factory` and `CmdResult`) actually correct?**
  _`Sandbox` has 17 INFERRED edges - model-reasoned connections that need verification._
- **What connects `task-factory`, `Property-based tests`, `ABC checklist` to the rest of the system?**
  _171 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Factory` be split into smaller, more focused modules?**
  _Cohesion score 0.051055867415129644 - nodes in this community are weakly interconnected._
- **Why does `Sandbox` connect `Benchmark Checklists and Research` to `Factory`, `cli.py`, `ContainerValidation`, `Benchmark Quality Methods`, `PipelineWithGrid`, `CmdResult`, `pertest.py`, `Repo Benchmark Papers`, `Blind Test Generation`, `Feature Task Benchmarks`, `ScriptedClient`?**
  _High betweenness centrality (0.024) - this node is a cross-community bridge._
- **Are the 14 inferred relationships involving `Factory` (e.g. with `AgentResult` and `Toolbox`) actually correct?**
  _`Factory` has 14 INFERRED edges - model-reasoned connections that need verification._

### Low-confidence Hints
_AMBIGUOUS edges — the extractor was unsure. Verify before acting on these._

- **What is the exact relationship between `Fact check of SOTA.md section 9` and `SOTA.md faithfulness findings F1-F15`?**
  _Edge tagged AMBIGUOUS (relation: conceptually_related_to) - confidence is low._