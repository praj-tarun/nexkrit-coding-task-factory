# Graph Report - graphify-2  (2026-11-30)

## Corpus Check
- cluster-only mode — file stats not available

## Summary
- 1482 nodes · 3221 edges · 90 communities (65 shown, 25 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 298 edges (avg confidence: 0.89)
- Token cost: 36,422 input · 1,314 output

## Graph Freshness
- Built from commit: `50a1f1c7`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Task Factory Orchestration
- Command-Line Interface
- Evidence Cards and Gallery
- Three-State Test Grading
- Unified Diff Parsing
- Voucher and Shipping Task Evidence
- Docker Sandbox Runner
- Benchmark Quality Research
- Python Stub Control
- Pipeline and Container Modules
- Test Validity Research
- Record and Replay Clients
- Agent Loop and Ledger
- Agent Runtimes and Infrastructure
- JUnit Report Parsing
- Wrong-Version Hardening Roles
- Guardrails and Planned Checks
- Mechanical Wrong Versions
- Mined-PR Task Pipelines
- Agent Toolbox
- Feature Benchmark Landscape
- Model Client Interface
- Repository Analysis and Git
- Task Generation Design Concepts
- Flaskr Pipeline Tests
- Wrong-Version Gate Open Problems
- CI Workflow Config
- Roadmap Milestones
- Architecture and Design Principles
- Core Data Models
- Decisions Log
- Reviewer Agents and Judging
- Accepted Tasks and Repositories
- Hackathon Brief and Requirements
- Feature Task Generation Methods
- Container Validation Tests
- Funnel and Spend Dashboard
- Metered Model Calls
- OpenAI Adapter Tests
- Pending Owner Decisions
- Grid Pipeline Tests
- Validity Evidence Options
- Empty Baseline Guard
- Container Test Validation
- Baseline Hang Retry Tests
- Repo2RLEnv Reuse Review
- State-of-the-Art Review
- Factory Workflow Job Config
- Express JSON Hijacking Tasks
- Workflow Dispatch Inputs
- Input Length Limit Tickets
- Research Plan and Personas
- Factory Workflow Settings
- Workflow Steps and Secrets
- Workflow Step Parameters
- Search and Sort Ordering
- Demo Mode Checks
- Git History Tests
- Command Input Option
- Default Shipping Method Ticket
- Duplicate Visit Booking Ticket
- SWE-bench Benchmarks
- Voucher Label Ticket
- Minimal Response Ticket
- Feature Taxonomy Gap
- Blog Search Feature
- Budget Input Option
- Count Input Option
- Packages Input Option
- Author Archive Feature
- Prompt Realism
- Task Standard Frameworks
- Principal Investigator Agent
- SWE-EVO
- Gemini CLI
- Terminal-Bench 2.0
- TestGenEval
- BetterBench
- Innodata
- SWE-bench Verified
- SWE-bench Verified Rubric
- Task Factory

## God Nodes (most connected - your core abstractions)
1. `Sandbox` - 46 edges
2. `Factory` - 36 edges
3. `Toolbox` - 36 edges
4. `validate_in_container()` - 33 edges
5. `Reply` - 31 edges
6. `ScriptedClient` - 31 edges
7. `Ledger` - 26 edges
8. `PipelineOnFlaskr` - 26 edges
9. `grade()` - 26 edges
10. `fresh_copy()` - 26 edges

## Surprising Connections (you probably didn't know these)
- `Build order` --semantically_similar_to--> `Roadmap (17 of 22 milestones done)`  [INFERRED] [semantically similar]
  docs/STATUS.md → DASHBOARD.md
- `R2E-Gym / SWE-Gen (back-translation, discriminative tests)` --semantically_similar_to--> `Wrong-version grid (tests must catch >=80% of wrong versions)`  [INFERRED] [semantically similar]
  docs/RELATED_WORK.md → README.md
- `run()` --calls--> `CmdResult`  [INFERRED]
  tests/test_grading.py → src/task_factory/repo/git.py
- `Known gaps in the checker and the pipeline` --semantically_similar_to--> `Open problem: the gate is only as sharp as its wrong versions`  [INFERRED] [semantically similar]
  docs/STATUS.md → DASHBOARD.md
- `Grid self-check: 40 reviewer-written wrong versions replayed, all verdicts agree` --references--> `Wrong-version grid (tests must catch >=80% of wrong versions)`  [INFERRED]
  docs/STATUS.md → README.md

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

## Communities (90 total, 25 thin omitted)

### Community 0 - "Task Factory Orchestration"
Cohesion: 0.09
Nodes (8): AgentResult, Attempt, Factory, run(), instruction_problems(), _tagged(), _title(), TicketChecks

### Community 1 - "Command-Line Interface"
Cohesion: 0.09
Nodes (21): _attempts(), cmd_analyze(), cmd_dashboard(), cmd_demo(), cmd_env(), cmd_generate(), one(), cmd_harden() (+13 more)

### Community 2 - "Evidence Cards and Gallery"
Cohesion: 0.06
Nodes (34): card(), card_for(), cell(), _covered(), gallery(), is_accepted(), _json(), judged() (+26 more)

### Community 3 - "Three-State Test Grading"
Cohesion: 0.11
Nodes (7): _baseline_summary(), grade(), _passed(), stable_and_ever(), graded(), GradeTests, StubAndRerunGradingTests

### Community 4 - "Unified Diff Parsing"
Cohesion: 0.05
Nodes (25): changed_lines(), FileDiff, files(), _header_paths(), Hunk, hunks(), _name(), parse() (+17 more)

### Community 5 - "Voucher and Shipping Task Evidence"
Cohesion: 0.05
Nodes (50): gpt-6.1-terra (task-making model), gpt-6-luna (task-making model), Reference change: src/oscar/apps/basket/views.py, Evidence card: Accept labelled voucher codes, Open gap: trailing-whitespace remainder wrong version got past tests (req 2 partly covered), Task: Accept labelled voucher codes (VOUCHER: prefix), Finished milestone: labelled voucher codes task accepted, Warning: only 9 of 21 new tests depend on the feature (+42 more)

### Community 6 - "Docker Sandbox Runner"
Cohesion: 0.10
Nodes (11): CmdResult, Sandbox, SandboxConfig, SandboxError, _ready(), _ready(), GitConfigCannotRunOnTheHost, NothingIsLeftBehind (+3 more)

### Community 7 - "Benchmark Quality Research"
Cohesion: 0.06
Nodes (40): Agentic Benchmark Checklist (ABC), Absolute Zero Reasoner, Agent Psychometrics, Anthropic task guidance, AutoBencher, BenchEvolver, BenchJack, BenchScope (+32 more)

### Community 8 - "Python Stub Control"
Cohesion: 0.09
Nodes (10): _functions(), walk(), python_stub(), _reindent(), _Source, stub_files(), function_bodies(), walk() (+2 more)

### Community 9 - "Pipeline and Container Modules"
Cohesion: 0.13
Nodes (3): reference_contents(), run_grid(), summarise()

### Community 10 - "Test Validity Research"
Cohesion: 0.07
Nodes (34): ABC checklist, ACH (Meta mutation-guided test generation), BenchJack, Between Spoilers and Guesswork, Change coverage, Differential testing between two solutions, e-Otter++, EvilGenie (+26 more)

### Community 11 - "Record and Replay Clients"
Cohesion: 0.15
Nodes (7): client(), RecordingClient, ReplayClient, reply_from_dict(), reply_to_dict(), RecordingTests, reply()

### Community 12 - "Agent Loop and Ledger"
Cohesion: 0.07
Nodes (4): _https_transport(), cost_usd(), Price, price_of()

### Community 13 - "Agent Runtimes and Infrastructure"
Cohesion: 0.08
Nodes (29): Aider, arm64 portability, Claude Code headless / Agent SDK, OpenAI Codex CLI, Cost per task, Daytona sandboxes, Local Docker on macOS, FeatBench (+21 more)

### Community 14 - "JUnit Report Parsing"
Cohesion: 0.14
Nodes (8): _outcome(), _read(), read_reports(), _root(), test_id(), FailureMessages, JUnitParsing, Reports

### Community 15 - "Wrong-Version Hardening Roles"
Cohesion: 0.09
Nodes (13): hunt_gaps(), judge_survivors(), _material(), _one_call(), write_wrong_versions(), judge(), Budget, BudgetExceeded (+5 more)

### Community 17 - "Guardrails and Planned Checks"
Cohesion: 0.12
Nodes (17): Milestone done: Cheap guardrails (leakage check, git history stripped, trivial diffs rejected), Open problem: django-oscar suite hangs until the 15-minute limit, Guardrails (current + planned), PLANNED: Dedupe or diversity check across proposed tasks, PLANNED: Export to Harbor format (solve.sh / test.sh / reward), PLANNED: LLM-judge rubric (SWE-bench Verified style), Harbor task format (Terminal-Bench 2.0 harness), LiveCodeBench (time-window contamination control) (+9 more)

### Community 18 - "Mechanical Wrong Versions"
Cohesion: 0.13
Nodes (9): apply_hunks(), mechanical_versions(), _parses(), _spread(), versions_from_edits(), WrongVersion, BuildingWrongVersions, v() (+1 more)

### Community 19 - "Mined-PR Task Pipelines"
Cohesion: 0.11
Nodes (24): Change2Task, Automated environment setup, Fail-to-pass validity rule, Harbor task packaging, LLM judges as weak filters, Yield of mined-PR pipelines, Multi-Docker-Eval, OpenAI SWE-bench Pro audit (Jul 2026) (+16 more)

### Community 20 - "Agent Toolbox"
Cohesion: 0.13
Nodes (6): _clip(), Toolbox, ToolError, AgentLoopTests, call(), AFailedToolIsAnErrorForTheModel

### Community 21 - "Feature Benchmark Landscape"
Cohesion: 0.09
Nodes (23): BugPilot, Commit0, CooperBench, NoCode-bench / Doc2Feat-Bench, FEA-Bench, FeatBench, FeatureArc, FeatureBench (+15 more)

### Community 22 - "Model Client Interface"
Cohesion: 0.17
Nodes (6): get_client(), ModelError, Reply, ToolSpec, estimate_tokens(), OpenAIClient

### Community 23 - "Repository Analysis and Git"
Cohesion: 0.12
Nodes (11): analyze_repo(), _detect_test_command(), apply_diff(), diff_working_tree(), git(), git_cmd(), head_commit(), run() (+3 more)

### Community 24 - "Task Generation Design Concepts"
Cohesion: 0.15
Nodes (21): Tests written blind to the reference, code_instruct pipeline, CodeMidas, trajectory_to_env extend family, Feature invention that modifies existing code, Funnel and cost accounting, Harbor task format (Repo2RLEnv output), Human audit gap (+13 more)

### Community 25 - "Flaskr Pipeline Tests"
Cohesion: 0.29
Nodes (5): Roles, call(), PipelineOnFlaskr, run(), step()

### Community 26 - "Wrong-Version Gate Open Problems"
Cohesion: 0.11
Nodes (14): Milestone done: Stub control and reruns of tests-only state (29 Nov; django-oscar re-checks pending), Open problems (dashboard), Open problem: cloud run can fail while building an environment, Open problem: the gate is only as sharp as its wrong versions, Open problem: django-oscar tests lost on two-core GitHub runner, Open problem: yield figures rest on a handful of candidates, Open problem: tasks spread unevenly across repositories, R2E-Gym / SWE-Gen (back-translation, discriminative tests) (+6 more)

### Community 27 - "CI Workflow Config"
Cohesion: 0.10
Nodes (19): jobs, tests, name, on, pull_request, push, workflow_dispatch, permissions (+11 more)

### Community 28 - "Roadmap Milestones"
Cohesion: 0.11
Nodes (17): IN PROGRESS: Demo mode and model choice per role (first Flask recording still to make), Milestone done: Checker three states in containers, graded per test, Milestone done: Six to eight accepted tasks (eight on 23 Nov, all four repos), Milestone done: Evidence card per task (CARD.md) and task gallery, Milestone done: Runs on GitHub's servers; own tests on every push, Milestone done: Generation on a real model (proposer, implementer, test writer), Milestone done: Interface section with requirement-to-test map (29 Nov; 47 of 52 requirements covered), Milestone done: Same pipeline on second and third stack (Java, JavaScript) (+9 more)

### Community 29 - "Architecture and Design Principles"
Cohesion: 0.14
Nodes (11): Architecture & roadmap, Known limitations (hand-written recipes, root-owned container files), Roadmap tiers: Gates, Floor, Margin, Transparency requirements (reused components, manual-edit log, secrets), Architecture slide (slide 7), Process flow slide (slide 5), Proposed slide content, Coding Task Factory (README) (+3 more)

### Community 30 - "Core Data Models"
Cohesion: 0.05
Nodes (25): GridOptions, ScriptedClient, RepoProfile, StateOutcome, TaskPackage, TaskSpec, TaskType, ValidationReport (+17 more)

### Community 31 - "Decisions Log"
Cohesion: 0.15
Nodes (6): Decisions log, gpt-6.1-terra ($1 / $5 per million tokens), gpt-6-luna ($0.10 / $0.50 per million tokens), Generation results so far, Grid self-check: 40 reviewer-written wrong versions replayed, all verdicts agree, Test writer role (tests from the ticket alone, never reads the reference)

### Community 32 - "Reviewer Agents and Judging"
Cohesion: 0.17
Nodes (16): hackathon-judge reviewer agent, Four known ways benchmark tasks go wrong, task-benchmark-auditor reviewer agent, task-product-owner reviewer agent, task-repo-maintainer reviewer agent, task-test-engineer reviewer agent, task-variation-curator reviewer agent, Submission deck template and slide plan (DECK.md) (+8 more)

### Community 33 - "Accepted Tasks and Repositories"
Cohesion: 0.20
Nodes (15): Accepted tasks (8 of 8 wanted), Task: Accept labelled voucher codes (django-oscar), Task: Preferred default shipping methods (django-oscar), Task: Minimal responses for write requests (express), Task: Opt-in JSON hijacking prefix (express), Task: Strict JSONP callback names (express), Task: Post body character limit (flaskr), Milestone done: Repositories trialled in containers (21 Nov) (+7 more)

### Community 34 - "Hackathon Brief and Requirements"
Cohesion: 0.18
Nodes (15): Coding Task Factory (Track 1), Track 1 judging criteria, Prototype submission deadline (6 Dec 2026), Task package (task.toml, instruction.md, solution diff, tests), Mandatory 3-state validation matrix, Five evaluation criteria with indicative weights, Finalist support (AI credits, mentor connect), Innodata AI Hackathon (+7 more)

### Community 35 - "Feature Task Generation Methods"
Cohesion: 0.17
Nodes (15): BugPilot, FeatureBench, Forward-generated feature tasks, Longtail-SWE, Removal-based feature generation, Self-play SWE-RL, Solver-in-the-loop calibration, SWE-at-Scale (+7 more)

### Community 38 - "Funnel and Spend Dashboard"
Cohesion: 0.16
Nodes (13): Model spend $1.14 of $2.00, Milestone done: Funnel report (candidates, rejections by reason, cost per task), Coding Task Factory progress dashboard, Rejected candidates (3), Rejected: Add a personal post archive (flaskr), Rejected: Sort posts by date or title (flaskr), Rejected: Stable search ordering (django-oscar), Build order (+5 more)

### Community 39 - "Metered Model Calls"
Cohesion: 0.21
Nodes (3): metered_chat(), run_agent(), AnUnreadableReplyIsAModelError

### Community 40 - "OpenAI Adapter Tests"
Cohesion: 0.30
Nodes (4): ToolCall, answer(), FakeTransport, OpenAIAdapterTests

### Community 41 - "Pending Owner Decisions"
Cohesion: 0.15
Nodes (12): Owner check pending: GitHub Actions minutes left, Owner decision pending: policy on hand-fixed tasks, Owner decision pending: when the repository may be made public, Owner decision pending: which accepted tasks may ship, Owner decision pending: raise the spending cap, Owner input pending: team leader name for slide 1, TODO: Reviewer panel inside pipeline on a different model family (30 Nov; needs second vendor key), Waiting on the owner (open items) (+4 more)

### Community 42 - "Grid Pipeline Tests"
Cohesion: 0.23
Nodes (5): Usage, call(), PipelineWithGrid, step(), WrongWriter

### Community 43 - "Validity Evidence Options"
Cohesion: 0.20
Nodes (12): Blind human review of shipped tasks (P11), Forward feature generation (P1), Funnel and cost per accepted task (P8), Independent solution written from instruction alone (P4c), 24 Nov checkpoint (forward task must pass matrix), Option F (fuller version), Option M (reviewer's minimum), Option M- (checkpoint fallback) (+4 more)

### Community 46 - "Container Test Validation"
Cohesion: 0.09
Nodes (20): describe_run(), run_them(), StateResult, summarise(), TestOutcome, Recipe, baseline(), _baseline_cache() (+12 more)

### Community 48 - "Repo2RLEnv Reuse Review"
Cohesion: 0.18
Nodes (11): Automatic interface section (P3), Option R (build on Repo2RLEnv), Repo2RLEnv borrow-don't-fork list, FeatureBench, Repo2RLEnv (Hugging Face, Apache-2.0), Change2Task (Microsoft, MIT), Fact check of SOTA.md section 9, FeatureBench factory ships a masking-based Python adapter (+3 more)

### Community 49 - "State-of-the-Art Review"
Cohesion: 0.31
Nodes (11): SOTA.md faithfulness findings F1-F15, Principal Investigator review of Phase 0 corpus, FeatureLoop (Tencent), mini-SWE-agent, PROBE (formerly STING), Remaining gap: combination of four properties, State of the art: automated coding-task generation (Nov 2026), SWE-Future (Baidu) (+3 more)

### Community 50 - "Factory Workflow Job Config"
Cohesion: 0.18
Nodes (11): COMMAND, COUNT, MODEL, PACKAGES, RECIPE, TASK_FACTORY_BUDGET_USD, jobs, run (+3 more)

### Community 51 - "Express JSON Hijacking Tasks"
Cohesion: 0.24
Nodes (11): JSON hijacking prefix )]}', plus one LF byte, Opt-in JSON hijacking prefix ticket, json hijacking protection app setting, res.json, res.jsonp, res.send (delegating case), jsonp callback name app setting, jsonp strict callback app setting (+3 more)

### Community 52 - "Workflow Dispatch Inputs"
Cohesion: 0.20
Nodes (10): model, recipe, default, description, workflow_dispatch, default, description, options (+2 more)

### Community 53 - "Input Length Limit Tickets"
Cohesion: 0.20
Nodes (10): 5000-character body limit, Body limit flash message, Post body character limit ticket, POST /create route, POST /<id>/update route, Reviewer panel brief for post body character limit, Keep control characters out of pet names ticket, 30 UTF-16 code unit pet name size limit (+2 more)

### Community 54 - "Research Plan and Personas"
Cohesion: 0.25
Nodes (8): Pairwise variation table (P6), N1 evidence card and task gallery, Hackathon Judge persona, Judge weighted scoring of options, Research corpus plan, Design decisions D1-D7, Supervisor personas (Principal Investigator and Hackathon Judge), Cross-task variation measure is undefined

### Community 55 - "Factory Workflow Settings"
Cohesion: 0.25
Nodes (7): concurrency, cancel-in-progress, group, name, on, permissions, contents

### Community 56 - "Workflow Steps and Secrets"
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

### Community 62 - "Default Shipping Method Ticket"
Cohesion: 0.50
Nodes (5): Repository.get_default_shipping_method, Invalid shipping method preferences error, Preferred default shipping methods ticket, preferred_method_codes argument, Reviewer panel brief for preferred default shipping methods

### Community 63 - "Duplicate Visit Booking Ticket"
Cohesion: 0.40
Nodes (5): duplicate.visitDate field error, New visit form route, OwnerRepository.save, Pet.getVisits() saved visits, Prevent duplicate visit bookings ticket

### Community 64 - "SWE-bench Benchmarks"
Cohesion: 0.50
Nodes (4): LiveCodeBench, SWE-bench, SWE-bench Verified, OpenAI SWE-bench Verified and SWE-bench Pro audits

### Community 65 - "Voucher Label Ticket"
Cohesion: 0.67
Nodes (4): Accept labelled voucher codes ticket, BasketVoucherForm, VoucherAddView, VOUCHER: label prefix

### Community 66 - "Minimal Response Ticket"
Cohesion: 0.67
Nodes (4): Minimal responses for write requests ticket, Prefer return=minimal request header, Preference-Applied response header, res.send

### Community 67 - "Feature Taxonomy Gap"
Cohesion: 0.67
Nodes (3): Feature taxonomy gap, RACE-bench, SWE-Compass

### Community 68 - "Blog Search Feature"
Cohesion: 1.00
Nodes (3): Blog index route GET /, Blog search form with q input, Search posts on the blog index

### Community 69 - "Budget Input Option"
Cohesion: 0.67
Nodes (3): default, description, budget

### Community 70 - "Count Input Option"
Cohesion: 0.67
Nodes (3): default, description, count

### Community 71 - "Packages Input Option"
Cohesion: 0.67
Nodes (3): packages, default, description

### Community 72 - "Author Archive Feature"
Cohesion: 1.00
Nodes (3): Author archive route /author/<author_id>, Author username link on blog index, Add a personal post archive

## Ambiguous Edges - Review These
- `Fact check of SOTA.md section 9` → `SOTA.md faithfulness findings F1-F15`  [AMBIGUOUS]
  docs/research/REVIEW.md · relation: conceptually_related_to

## Knowledge Gaps
- **171 isolated node(s):** `task-factory`, `Property-based tests`, `ABC checklist`, `BenchJack`, `EvilGenie` (+166 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 495 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **25 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Sandbox` connect `Docker Sandbox Runner` to `Command-Line Interface`, `Container Validation Tests`, `Pipeline and Container Modules`, `Grid Pipeline Tests`, `Container Test Validation`, `Mechanical Wrong Versions`, `Repository Analysis and Git`, `Flaskr Pipeline Tests`, `Core Data Models`?**
  _High betweenness centrality (0.028) - this node is a cross-community bridge._
- **Are the 12 inferred relationships involving `Sandbox` (e.g. with `CmdResult` and `run_grid()`) actually correct?**
  _`Sandbox` has 12 INFERRED edges - model-reasoned connections that need verification._
- **What connects `task-factory`, `Property-based tests`, `ABC checklist` to the rest of the system?**
  _171 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Task Factory Orchestration` be split into smaller, more focused modules?**
  _Cohesion score 0.08521870286576169 - nodes in this community are weakly interconnected._
- **Why does `ValidationReport` connect `Core Data Models` to `Task Factory Orchestration`, `Command-Line Interface`, `Pipeline and Container Modules`, `Container Test Validation`, `Flaskr Pipeline Tests`?**
  _High betweenness centrality (0.019) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `Factory` (e.g. with `Grading` and `PipelineOnFlaskr`) actually correct?**
  _`Factory` has 4 INFERRED edges - model-reasoned connections that need verification._

### Low-confidence Hints
_AMBIGUOUS edges — the extractor was unsure. Verify before acting on these._

- **What is the exact relationship between `Fact check of SOTA.md section 9` and `SOTA.md faithfulness findings F1-F15`?**
  _Edge tagged AMBIGUOUS (relation: conceptually_related_to) - confidence is low._