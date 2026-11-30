# Graph Report - graph  (2026-11-30)

## Corpus Check
- cluster-only mode — file stats not available

## Summary
- 1473 nodes · 3173 edges · 93 communities (66 shown, 27 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 323 edges (avg confidence: 0.9)
- Token cost: 37,112 input · 1,213 output

## Graph Freshness
- Built from commit: `dbaf4467`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Factory Validation Core
- Command-Line Interface
- Evidence Cards and Gallery
- JUnit Test Results
- Unified Diff Parsing
- Voucher and Shipping Evidence
- Container Sandbox
- Benchmark Research Landscape
- Python Stub Control
- Recipes and Guardrails
- Test Validity Research
- Recorded Model Replies
- Agent Tools and Infrastructure
- Budget and Cost Ledger
- Generation Pipeline and Models
- Guardrails and Planned Work
- Mechanical Wrong Versions
- Mined-PR Task Pipelines
- Agent Toolbox
- Feature Benchmarks
- Model Client Errors
- Hardened Git Operations
- Task Generation Approaches
- Flaskr Pipeline Tests
- Wrong-Version Gate Problems
- CI Workflow
- Roadmap Milestones
- Architecture and Design Principles
- Scripted Client and Specs
- Decisions Log
- Hackathon Reviewer Agents
- Accepted Tasks and Repositories
- Hackathon Track Brief
- Feature Generation Research
- OpenAI Adapter and Prices
- Container Validation Tests
- Progress Dashboard and Funnel
- Metered Agent Loop
- OpenAI Adapter Tests
- Pending Owner Decisions
- Wrong-Version Grid Tests
- Scope Options and Checkpoints
- Hardening Model Roles
- Run Description and Baseline
- Recipe Test Paths
- Baseline Repeat Tests
- Reusable Open-Source Factories
- State-of-the-Art Review
- Factory Workflow Environment
- JSON Hijacking and JSONP
- Workflow Dispatch Inputs
- Body and Name Limits
- Design Decisions and Personas
- Factory Workflow Concurrency
- Workflow Steps
- Workflow Step Parameters
- Search and Sort Ordering
- Demo Mode Checks
- Git History Tests
- Command Input Option
- Default Shipping Methods
- Duplicate Visit Prevention
- SWE-bench Audits
- Labelled Voucher Codes
- Minimal Write Responses
- Feature Taxonomy Gap
- Blog Search
- Budget Input
- Count Input
- Packages Input
- Author Post Archive
- Prompt Realism
- Task Standards
- Principal Investigator Agent
- SWE-EVO
- Gemini CLI
- Terminal-Bench
- TestGenEval
- BetterBench
- Innodata
- SWE-bench Verified
- SWE-bench Annotation Rubric
- Task Factory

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

### Community 0 - "Factory Validation Core"
Cohesion: 0.05
Nodes (19): AgentResult, Attempt, Factory, run_them(), instruction_problems(), _tagged(), _title(), TaskPackage (+11 more)

### Community 1 - "Command-Line Interface"
Cohesion: 0.05
Nodes (32): _attempts(), cmd_analyze(), cmd_dashboard(), cmd_demo(), cmd_env(), cmd_generate(), one(), cmd_harden() (+24 more)

### Community 2 - "Evidence Cards and Gallery"
Cohesion: 0.07
Nodes (29): card(), card_for(), cell(), _covered(), gallery(), _json(), judged(), load_all() (+21 more)

### Community 3 - "JUnit Test Results"
Cohesion: 0.06
Nodes (18): _outcome(), _read(), read_reports(), _root(), summarise(), test_id(), TestOutcome, _baseline_summary() (+10 more)

### Community 4 - "Unified Diff Parsing"
Cohesion: 0.05
Nodes (23): changed_lines(), FileDiff, files(), _header_paths(), Hunk, hunks(), _name(), parse() (+15 more)

### Community 5 - "Voucher and Shipping Evidence"
Cohesion: 0.05
Nodes (50): gpt-6.1-terra (task-making model), gpt-6-luna (task-making model), Reference change: src/oscar/apps/basket/views.py, Evidence card: Accept labelled voucher codes, Open gap: trailing-whitespace remainder wrong version got past tests (req 2 partly covered), Task: Accept labelled voucher codes (VOUCHER: prefix), Finished milestone: labelled voucher codes task accepted, Warning: only 9 of 21 new tests depend on the feature (+42 more)

### Community 6 - "Container Sandbox"
Cohesion: 0.10
Nodes (11): _environment(), Sandbox, SandboxConfig, SandboxError, _ready(), _ready(), GitConfigCannotRunOnTheHost, NothingIsLeftBehind (+3 more)

### Community 7 - "Benchmark Research Landscape"
Cohesion: 0.06
Nodes (40): Agentic Benchmark Checklist (ABC), Absolute Zero Reasoner, Agent Psychometrics, Anthropic task guidance, AutoBencher, BenchEvolver, BenchJack, BenchScope (+32 more)

### Community 8 - "Python Stub Control"
Cohesion: 0.09
Nodes (10): _functions(), walk(), python_stub(), _reindent(), _Source, stub_files(), function_bodies(), walk() (+2 more)

### Community 9 - "Recipes and Guardrails"
Cohesion: 0.08
Nodes (12): run(), _slug(), load_recipe(), _is_code(), is_code_line(), read_files(), _bump(), _first() (+4 more)

### Community 10 - "Test Validity Research"
Cohesion: 0.07
Nodes (34): ABC checklist, ACH (Meta mutation-guided test generation), BenchJack, Between Spoilers and Guesswork, Change coverage, Differential testing between two solutions, e-Otter++, EvilGenie (+26 more)

### Community 11 - "Recorded Model Replies"
Cohesion: 0.14
Nodes (9): client(), Reply, ToolSpec, RecordingClient, ReplayClient, reply_from_dict(), reply_to_dict(), RecordingTests (+1 more)

### Community 13 - "Agent Tools and Infrastructure"
Cohesion: 0.08
Nodes (29): Aider, arm64 portability, Claude Code headless / Agent SDK, OpenAI Codex CLI, Cost per task, Daytona sandboxes, Local Docker on macOS, FeatBench (+21 more)

### Community 15 - "Budget and Cost Ledger"
Cohesion: 0.12
Nodes (5): Budget, BudgetExceeded, Ledger, Usage, BudgetTests

### Community 16 - "Generation Pipeline and Models"
Cohesion: 0.14
Nodes (6): StateOutcome, TaskType, _dump_toml(), _toml_value(), analyze_repo(), _detect_test_command()

### Community 17 - "Guardrails and Planned Work"
Cohesion: 0.12
Nodes (17): Milestone done: Cheap guardrails (leakage check, git history stripped, trivial diffs rejected), Open problem: django-oscar suite hangs until the 15-minute limit, Guardrails (current + planned), PLANNED: Dedupe or diversity check across proposed tasks, PLANNED: Export to Harbor format (solve.sh / test.sh / reward), PLANNED: LLM-judge rubric (SWE-bench Verified style), Harbor task format (Terminal-Bench 2.0 harness), LiveCodeBench (time-window contamination control) (+9 more)

### Community 18 - "Mechanical Wrong Versions"
Cohesion: 0.13
Nodes (9): apply_hunks(), mechanical_versions(), _parses(), _spread(), versions_from_edits(), WrongVersion, BuildingWrongVersions, v() (+1 more)

### Community 19 - "Mined-PR Task Pipelines"
Cohesion: 0.11
Nodes (24): Change2Task, Automated environment setup, Fail-to-pass validity rule, Harbor task packaging, LLM judges as weak filters, Yield of mined-PR pipelines, Multi-Docker-Eval, OpenAI SWE-bench Pro audit (Jul 2026) (+16 more)

### Community 20 - "Agent Toolbox"
Cohesion: 0.17
Nodes (4): _clip(), Toolbox, ToolError, AFailedToolIsAnErrorForTheModel

### Community 21 - "Feature Benchmarks"
Cohesion: 0.09
Nodes (23): BugPilot, Commit0, CooperBench, NoCode-bench / Doc2Feat-Bench, FEA-Bench, FeatBench, FeatureArc, FeatureBench (+15 more)

### Community 22 - "Model Client Errors"
Cohesion: 0.15
Nodes (7): get_client(), ModelError, estimate_tokens(), OpenAIClient, chat(), chat(), AnUnreadableReplyIsAModelError

### Community 23 - "Hardened Git Operations"
Cohesion: 0.16
Nodes (10): apply_diff(), diff_working_tree(), git(), git_cmd(), head_commit(), run(), fetch_repo(), fresh_copy() (+2 more)

### Community 24 - "Task Generation Approaches"
Cohesion: 0.15
Nodes (21): Tests written blind to the reference, code_instruct pipeline, CodeMidas, trajectory_to_env extend family, Feature invention that modifies existing code, Funnel and cost accounting, Harbor task format (Repo2RLEnv output), Human audit gap (+13 more)

### Community 25 - "Flaskr Pipeline Tests"
Cohesion: 0.31
Nodes (5): Roles, call(), PipelineOnFlaskr, run(), step()

### Community 26 - "Wrong-Version Gate Problems"
Cohesion: 0.11
Nodes (14): Milestone done: Stub control and reruns of tests-only state (29 Nov; django-oscar re-checks pending), Open problems (dashboard), Open problem: cloud run can fail while building an environment, Open problem: the gate is only as sharp as its wrong versions, Open problem: django-oscar tests lost on two-core GitHub runner, Open problem: yield figures rest on a handful of candidates, Open problem: tasks spread unevenly across repositories, R2E-Gym / SWE-Gen (back-translation, discriminative tests) (+6 more)

### Community 27 - "CI Workflow"
Cohesion: 0.10
Nodes (19): jobs, tests, name, on, pull_request, push, workflow_dispatch, permissions (+11 more)

### Community 28 - "Roadmap Milestones"
Cohesion: 0.11
Nodes (17): IN PROGRESS: Demo mode and model choice per role (first Flask recording still to make), Milestone done: Checker three states in containers, graded per test, Milestone done: Six to eight accepted tasks (eight on 23 Nov, all four repos), Milestone done: Evidence card per task (CARD.md) and task gallery, Milestone done: Runs on GitHub's servers; own tests on every push, Milestone done: Generation on a real model (proposer, implementer, test writer), Milestone done: Interface section with requirement-to-test map (29 Nov; 47 of 52 requirements covered), Milestone done: Same pipeline on second and third stack (Java, JavaScript) (+9 more)

### Community 29 - "Architecture and Design Principles"
Cohesion: 0.14
Nodes (11): Architecture & roadmap, Known limitations (hand-written recipes, root-owned container files), Roadmap tiers: Gates, Floor, Margin, Transparency requirements (reused components, manual-edit log, secrets), Architecture slide (slide 7), Process flow slide (slide 5), Proposed slide content, Coding Task Factory (README) (+3 more)

### Community 30 - "Scripted Client and Specs"
Cohesion: 0.24
Nodes (5): GridOptions, ScriptedClient, RepoProfile, TaskSpec, OneCrashDoesNotEndTheBatch

### Community 31 - "Decisions Log"
Cohesion: 0.15
Nodes (6): Decisions log, gpt-6.1-terra ($1 / $5 per million tokens), gpt-6-luna ($0.10 / $0.50 per million tokens), Generation results so far, Grid self-check: 40 reviewer-written wrong versions replayed, all verdicts agree, Test writer role (tests from the ticket alone, never reads the reference)

### Community 32 - "Hackathon Reviewer Agents"
Cohesion: 0.17
Nodes (16): hackathon-judge reviewer agent, Four known ways benchmark tasks go wrong, task-benchmark-auditor reviewer agent, task-product-owner reviewer agent, task-repo-maintainer reviewer agent, task-test-engineer reviewer agent, task-variation-curator reviewer agent, Submission deck template and slide plan (DECK.md) (+8 more)

### Community 33 - "Accepted Tasks and Repositories"
Cohesion: 0.20
Nodes (15): Accepted tasks (8 of 8 wanted), Task: Accept labelled voucher codes (django-oscar), Task: Preferred default shipping methods (django-oscar), Task: Minimal responses for write requests (express), Task: Opt-in JSON hijacking prefix (express), Task: Strict JSONP callback names (express), Task: Post body character limit (flaskr), Milestone done: Repositories trialled in containers (21 Nov) (+7 more)

### Community 34 - "Hackathon Track Brief"
Cohesion: 0.18
Nodes (15): Coding Task Factory (Track 1), Track 1 judging criteria, Prototype submission deadline (6 Dec 2026), Task package (task.toml, instruction.md, solution diff, tests), Mandatory 3-state validation matrix, Five evaluation criteria with indicative weights, Finalist support (AI credits, mentor connect), Innodata AI Hackathon (+7 more)

### Community 35 - "Feature Generation Research"
Cohesion: 0.17
Nodes (15): BugPilot, FeatureBench, Forward-generated feature tasks, Longtail-SWE, Removal-based feature generation, Self-play SWE-RL, Solver-in-the-loop calibration, SWE-at-Scale (+7 more)

### Community 36 - "OpenAI Adapter and Prices"
Cohesion: 0.20
Nodes (4): _https_transport(), cost_usd(), Price, price_of()

### Community 38 - "Progress Dashboard and Funnel"
Cohesion: 0.16
Nodes (13): Model spend $1.14 of $2.00, Milestone done: Funnel report (candidates, rejections by reason, cost per task), Coding Task Factory progress dashboard, Rejected candidates (3), Rejected: Add a personal post archive (flaskr), Rejected: Sort posts by date or title (flaskr), Rejected: Stable search ordering (django-oscar), Build order (+5 more)

### Community 39 - "Metered Agent Loop"
Cohesion: 0.21
Nodes (4): metered_chat(), run_agent(), AgentLoopTests, call()

### Community 40 - "OpenAI Adapter Tests"
Cohesion: 0.30
Nodes (4): ToolCall, answer(), FakeTransport, OpenAIAdapterTests

### Community 41 - "Pending Owner Decisions"
Cohesion: 0.15
Nodes (12): Owner check pending: GitHub Actions minutes left, Owner decision pending: policy on hand-fixed tasks, Owner decision pending: when the repository may be made public, Owner decision pending: which accepted tasks may ship, Owner decision pending: raise the spending cap, Owner input pending: team leader name for slide 1, TODO: Reviewer panel inside pipeline on a different model family (30 Nov; needs second vendor key), Waiting on the owner (open items) (+4 more)

### Community 42 - "Wrong-Version Grid Tests"
Cohesion: 0.29
Nodes (4): call(), PipelineWithGrid, step(), WrongWriter

### Community 43 - "Scope Options and Checkpoints"
Cohesion: 0.20
Nodes (12): Blind human review of shipped tasks (P11), Forward feature generation (P1), Funnel and cost per accepted task (P8), Independent solution written from instruction alone (P4c), 24 Nov checkpoint (forward task must pass matrix), Option F (fuller version), Option M (reviewer's minimum), Option M- (checkpoint fallback) (+4 more)

### Community 44 - "Hardening Model Roles"
Cohesion: 0.32
Nodes (6): hunt_gaps(), judge_survivors(), _material(), _one_call(), write_wrong_versions(), ModelClient

### Community 45 - "Run Description and Baseline"
Cohesion: 0.24
Nodes (6): describe_run(), CmdResult, Run, BaselineGuardTests, run(), DescribeRun

### Community 48 - "Reusable Open-Source Factories"
Cohesion: 0.18
Nodes (11): Automatic interface section (P3), Option R (build on Repo2RLEnv), Repo2RLEnv borrow-don't-fork list, FeatureBench, Repo2RLEnv (Hugging Face, Apache-2.0), Change2Task (Microsoft, MIT), Fact check of SOTA.md section 9, FeatureBench factory ships a masking-based Python adapter (+3 more)

### Community 49 - "State-of-the-Art Review"
Cohesion: 0.31
Nodes (11): SOTA.md faithfulness findings F1-F15, Principal Investigator review of Phase 0 corpus, FeatureLoop (Tencent), mini-SWE-agent, PROBE (formerly STING), Remaining gap: combination of four properties, State of the art: automated coding-task generation (Nov 2026), SWE-Future (Baidu) (+3 more)

### Community 50 - "Factory Workflow Environment"
Cohesion: 0.18
Nodes (11): COMMAND, COUNT, MODEL, PACKAGES, RECIPE, TASK_FACTORY_BUDGET_USD, jobs, run (+3 more)

### Community 51 - "JSON Hijacking and JSONP"
Cohesion: 0.24
Nodes (11): JSON hijacking prefix )]}', plus one LF byte, Opt-in JSON hijacking prefix ticket, json hijacking protection app setting, res.json, res.jsonp, res.send (delegating case), jsonp callback name app setting, jsonp strict callback app setting (+3 more)

### Community 52 - "Workflow Dispatch Inputs"
Cohesion: 0.20
Nodes (10): model, recipe, default, description, workflow_dispatch, default, description, options (+2 more)

### Community 53 - "Body and Name Limits"
Cohesion: 0.20
Nodes (10): 5000-character body limit, Body limit flash message, Post body character limit ticket, POST /create route, POST /<id>/update route, Reviewer panel brief for post body character limit, Keep control characters out of pet names ticket, 30 UTF-16 code unit pet name size limit (+2 more)

### Community 54 - "Design Decisions and Personas"
Cohesion: 0.25
Nodes (8): Pairwise variation table (P6), N1 evidence card and task gallery, Hackathon Judge persona, Judge weighted scoring of options, Research corpus plan, Design decisions D1-D7, Supervisor personas (Principal Investigator and Hackathon Judge), Cross-task variation measure is undefined

### Community 55 - "Factory Workflow Concurrency"
Cohesion: 0.25
Nodes (7): concurrency, cancel-in-progress, group, name, on, permissions, contents

### Community 56 - "Workflow Steps"
Cohesion: 0.29
Nodes (7): OPENAI_API_KEY, steps, env, if, name, run, uses

### Community 57 - "Workflow Step Parameters"
Cohesion: 0.29
Nodes (7): with, if-no-files-found, name, path, python-version, ref, retention-days

### Community 58 - "Search and Sort Ordering"
Cohesion: 0.33
Nodes (7): Stable search ordering, Backend title field convention (title_s, title_exact), Product title tie-breaker for explicit sorts, Post ID tie-breaker for equal sort keys, Newest, Oldest and Title A-Z sort links, Sort posts by date or title, sort query parameter

### Community 61 - "Command Input Option"
Cohesion: 0.40
Nodes (5): default, description, options, type, command

### Community 62 - "Default Shipping Methods"
Cohesion: 0.50
Nodes (5): Repository.get_default_shipping_method, Invalid shipping method preferences error, Preferred default shipping methods ticket, preferred_method_codes argument, Reviewer panel brief for preferred default shipping methods

### Community 63 - "Duplicate Visit Prevention"
Cohesion: 0.40
Nodes (5): duplicate.visitDate field error, New visit form route, OwnerRepository.save, Pet.getVisits() saved visits, Prevent duplicate visit bookings ticket

### Community 64 - "SWE-bench Audits"
Cohesion: 0.50
Nodes (4): LiveCodeBench, SWE-bench, SWE-bench Verified, OpenAI SWE-bench Verified and SWE-bench Pro audits

### Community 65 - "Labelled Voucher Codes"
Cohesion: 0.67
Nodes (4): Accept labelled voucher codes ticket, BasketVoucherForm, VoucherAddView, VOUCHER: label prefix

### Community 66 - "Minimal Write Responses"
Cohesion: 0.67
Nodes (4): Minimal responses for write requests ticket, Prefer return=minimal request header, Preference-Applied response header, res.send

### Community 67 - "Feature Taxonomy Gap"
Cohesion: 0.67
Nodes (3): Feature taxonomy gap, RACE-bench, SWE-Compass

### Community 68 - "Blog Search"
Cohesion: 1.00
Nodes (3): Blog index route GET /, Blog search form with q input, Search posts on the blog index

### Community 69 - "Budget Input"
Cohesion: 0.67
Nodes (3): default, description, budget

### Community 70 - "Count Input"
Cohesion: 0.67
Nodes (3): default, description, count

### Community 71 - "Packages Input"
Cohesion: 0.67
Nodes (3): packages, default, description

### Community 72 - "Author Post Archive"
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

- **Why does `Factory` connect `Factory Validation Core` to `Command-Line Interface`, `Evidence Cards and Gallery`, `Container Sandbox`, `Wrong-Version Grid Tests`, `Hardening Model Roles`, `Generation Pipeline and Models`, `Agent Toolbox`, `Model Client Errors`, `Flaskr Pipeline Tests`, `Scripted Client and Specs`?**
  _High betweenness centrality (0.034) - this node is a cross-community bridge._
- **Are the 17 inferred relationships involving `Sandbox` (e.g. with `Factory` and `CmdResult`) actually correct?**
  _`Sandbox` has 17 INFERRED edges - model-reasoned connections that need verification._
- **What connects `task-factory`, `Property-based tests`, `ABC checklist` to the rest of the system?**
  _171 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Factory Validation Core` be split into smaller, more focused modules?**
  _Cohesion score 0.051055867415129644 - nodes in this community are weakly interconnected._
- **Why does `Sandbox` connect `Container Sandbox` to `Factory Validation Core`, `Command-Line Interface`, `Container Validation Tests`, `Recipes and Guardrails`, `Wrong-Version Grid Tests`, `Run Description and Baseline`, `Git and Container Wrappers`, `Generation Pipeline and Models`, `Mechanical Wrong Versions`, `Flaskr Pipeline Tests`, `Scripted Client and Specs`?**
  _High betweenness centrality (0.026) - this node is a cross-community bridge._
- **Are the 14 inferred relationships involving `Factory` (e.g. with `AgentResult` and `Toolbox`) actually correct?**
  _`Factory` has 14 INFERRED edges - model-reasoned connections that need verification._

### Low-confidence Hints
_AMBIGUOUS edges — the extractor was unsure. Verify before acting on these._

- **What is the exact relationship between `Fact check of SOTA.md section 9` and `SOTA.md faithfulness findings F1-F15`?**
  _Edge tagged AMBIGUOUS (relation: conceptually_related_to) - confidence is low._