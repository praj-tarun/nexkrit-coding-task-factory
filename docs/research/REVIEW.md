# Principal Investigator review of the Phase 0 corpus

**Reviewed:** 2026-11-19. **Reviewer role:** sceptical senior benchmark researcher ([PLAN.md §4](PLAN.md)).
**Scope:** [SOTA.md](SOTA.md), the five reports in [sota/](sota/), [PLAN.md](PLAN.md), [HACKATHON.md](../HACKATHON.md),
[ARCHITECTURE.md](../ARCHITECTURE.md), [SWE_BENCH.md](../SWE_BENCH.md), [RELATED_WORK.md](../RELATED_WORK.md),
the raw organiser notes in `docs/raw/`, and the code in `src/task_factory/`.

**What I did and did not do.** I read every file above in full. I did no web searches and opened no source.
So I cannot confirm that any cited paper says what a report claims. Everything below is about internal
consistency, strength of evidence, and whether the plan fits the time. Effort figures marked "my estimate"
are mine and are rough.

**Short version.** The five reports are better than the synthesis. They label unverified claims, flag
conflicts and say "my inference" where it applies. SOTA.md then drops several of those labels, takes one
report's side where two disagree, and states three novelty openings (O1, O2, O3) more strongly than the
reports support. Separately, the three facts that most constrain the build are not research questions and
are not answered anywhere: what the official interface is, whether we get model credits before 6 Dec, and
whether the plan runs on this laptop against the repo we will be given.

Shorthand: R1–R5 = the reports `sota/1-…` to `sota/5-…`.

---

## 1. Faithfulness of the synthesis

Cases where SOTA.md says more than the reports support, ordered by how much the direction depends on them.

| # | SOTA.md location | What SOTA.md says | What the reports actually say |
|---|---|---|---|
| F1 | §1 item 4; §3 O1; §9 row 2 | "Only TaskPilot does it automatically, with no code and no validity numbers." | R2 §(f) F2 lists **SWE-Future** (Baidu, Jun 2026) as a fully automated generator of never-existed tasks, 60 of them features, with a test patch and gold patch built by agents. It also lists **FeatureLoop** (agent-authored, human-reviewed, 123 → 61) and BugPilot FeatAdd (invents and implements features automatically, then discards them). R2 never mentions TaskPilot; R1 never mentions SWE-Future. SOTA.md took R1's sentence and dropped R2's table. Also, R1 says TaskPilot's release is "not stated" after reading the first 100k characters. That is not the same as "no code". |
| F2 | §2 row "Write the instruction"; §3 O3 | Interface sections are "hand-written or copied from removed code. Automatic generation is open." "Done by hand elsewhere." | R4 §(e) row 4: "Between Spoilers and Guesswork" (Oct 2026) "generates these hints automatically from the two patches" using the same define-in-solution, use-in-tests rule O3 proposes. R2 §(c) C2 item 2: "The interface list can be derived mechanically" (NoCode-bench static analysis; SWE-rebench V2 extraction). R2 §(c) C1: FeatureArc's contract is LLM-generated; Scale-SWE's statement writer must state new interfaces. SOTA.md §7 itself lists SWE-rebench V2's "interface extraction" prompts as code to borrow. O3 contradicts §7 of the same file. |
| F3 | §2 row "Prove test strength"; §3 O2; §4 row 3 | "Done only as after-the-fact repair of existing benchmarks, never at generation time." | R2 §(d): FeatureLoop runs "contract-valid alternatives" and "targeted faulty variants" while building tasks (on selected candidates, with human review). R4 §(d) row 1 and §(e) row 1: ExpertCrowd-SWE (9 Nov 2026) calibrates every task with reference, untouched, inert and "alternative" control patches, but it was read as **abstract only**. R1 §(c) C2: SSR runs inverse mutation testing at generation time. R5 §6: BenchEvolver uses a three-way validity vote at generation time. The honest statement is "not found as an automated, shipped, per-task artefact", which is narrower. |
| F4 | §4 row 5 | Shortcut audit: "per-task audit trail at generation time is not [published]." | R4 §(f) and R5 §1.1: Terminal-Bench runs an exploit agent on every task before acceptance and an author reads each trajectory. R5 §6: the hacker-fixer and weak-to-strong papers label about 1,900 tasks hackable or not. What is missing is shipping the transcript in the package. That is packaging, not a method. |
| F5 | §2 row "Write the instruction"; §9 row 6 | "Without one [an Interface section], solve rates collapse (25.9% → 8.4% on SWE-bench Pro)." | R2 §(a) item 5 and §(c) C2 item 3: the ablation removes **requirements and interface together**. The interface-only evidence is weaker: FeatureBench Lite 10.0% → 3.3% and 20.0% → 16.7% on 30 tasks (that is 3 → 1 and 6 → 5 tasks), and 10.3% → 29.4% on a 68-instance subset (R4 §(c)). |
| F6 | §2 row "Validate the task" | "LLM judges are weak at test fairness (F1 10–13% on Python, ExLabel)." | R4 §(e) row 6: 10.0–13.3% is the *plain-judge baseline* in the ExLabel paper. The same paper reports SPICE at 37.5–75.8% and ExLabel itself at 73.0–79.4%. R4 §(a) item 7 says "F1 0–79% depending on method and model". SOTA.md quotes the floor and attaches the name of the method that scored highest. |
| F7 | §1 item 1 | "Buyers now want fresh tasks with a *measured defect rate*. That is the market our factory serves." | No source says this. R5 §5.1: OpenAI says benchmarks should be "privately authored by experienced engineers with human oversight throughout". R5 §5.2: "Every vendor leads with human authorship and review", and Innodata's own page says "automated evaluation alone is not enough". The "gap a task factory can fill" sentence in R5 is the agent's reading. The buyer evidence, read plainly, cuts against a fully automated factory. |
| F8 | §1 item 6; §9 row 7 | "A bash-only loop of about 100 lines ties vendor harnesses on repo tasks." | R3 §(e): the Verified comparison is on a benchmark the same report calls saturated and contaminated. The Terminal-Bench rows "compare two different evaluators … treat them as 'within noise', not as a controlled experiment". On Harbor-Index the native harness is +2.4 to +8.5 points and cuts timeouts from 42% to 26%. None of this is about *writing* a feature plus tests in an unfamiliar repo. |
| F9 | §2 row "Get a working environment" | "Independent benchmark tops out near 40% build success." | R1 §(d) table 4: 39.72% is a strict fail-to-pass metric, and R1 adds an explicit "Conflict to note" that setup numbers "are not comparable across papers". |
| F10 | §2 row "Write the tests" | "Feature tests are far weaker than bug tests (15.1% vs about 45%)." | R4 §(b): one IBM Java study, one generator, and the metric is fail-to-pass *generation success*, not test strength. R4 names the cause (guessing names that do not exist yet) and says our pipeline "avoids the guessing". The denominator is also unclear: the private project is 84% feature requests and scores 4% overall, so 15.1% cannot be that set. |
| F11 | §2 row "Write the reference solution" | Solution-first ordering "gives higher validity (97.7% vs 79.3%, BenchEvolver)". | R5 §3 and §6 describe BenchEvolver as evolving harder descendants of seed tasks, with novelty measured as a new "algorithm category". That reads like algorithmic problems, not repo features. No report shows the result transfers. |
| F12 | §4 row 1 | Removal tasks are "exposed to memorisation, since the reference is public upstream code". | R5 §4.3: "This is my inference from the memorisation results above, not a measured result." SOTA.md kept the claim and dropped the label. It kept the label for O5, so the standard is uneven. |
| F13 | §2 row "Ensure variation"; §3 O4 | "No taxonomy of feature types." "Nobody measures whether two tasks exercise different behaviour." | R2 §(g): FeatureLoop has ten requirement-evolution types, but "names partially verified; full definitions not extracted". RACE-bench has five step types. R5 §3: BenchScope measures effective dimensionality from task × model outcomes, which is a measure of whether tasks behave differently, applied after the fact. "No taxonomy" rests on a closest-prior-work paper nobody finished reading. |
| F14 | §1 item 3; §4 row 1 | "Four groups do it." | R1 names SWE-Flow, FeatureBench, SWE-Nexus, SWE-Hub. R2 §(f) F1 names FeatureBench, SWE-Dev, SWE-Flow, Commit0. The union is six. Harmless for the decision, embarrassing on a slide. |
| F15 | §10 opening | "The five reports cover most of what the seven tracks in PLAN.md were meant to find." | Track G (landscape scan, other hackathon entries, sponsor) was not run. Track B asked for a code-level deep dive; R1 §(f) is README and GitHub-metadata level ("README does not show how to target one given repo", "mining code not confirmed"). PLAN.md §5 puts verification (Phase 3) before synthesis (Phase 4). SOTA.md was written first, so §1 states as findings what §9 lists as unverified. |

Fair credit: SOTA.md's reliability banner, the §9 list, the "agent's own estimate" label on cost (§6), the
"agent's inference" label on O5 and the scope warning in §8 are all correct and useful. The problem is
selective, not general.

**Fix.** Rewrite §1 items 1, 4, 5, 6 and the O1–O3 rows from the table above. Add SWE-Future, FeatureLoop,
ExpertCrowd-SWE and "Between Spoilers and Guesswork" to §9. Nothing from §1 or §3 goes on a slide until then.

---

## 2. Contradictions between reports

| # | Topic | Report A | Report B | Which is more likely right |
|---|---|---|---|---|
| C1 | Who invents never-existed features | R1 §(a) item 10 and G1: only TaskPilot | R2 §(f) F2: SWE-Future (automated), FeatureLoop (semi), no TaskPilot | Both are partial. R2 read SWE-Future and FeatureLoop in HTML and quotes them. R1 read TaskPilot to 100k characters. The union is the truth: at least three systems, two with humans out of the generation step. |
| C2 | Test-quality probes at creation time | R4 §(j) 1: "No generation pipeline certifies test quality at creation time" | R2 §(d): FeatureLoop does both probes during construction. R4's own ExpertCrowd-SWE row (abstract only). | R2. R4's line is an absence claim from a search; R2's is a quotation. |
| C3 | Is interface extraction automatic anywhere | R2 §(h) gap 3: "do it by hand … or from removed code" | R2 §(c) C2 item 2 (same report) and R4 §(e) row 4: automatic extraction exists and is evaluated | R4. R2 contradicts itself within twenty lines. |
| C4 | Order of work | R5 §7 lesson 3: write the solution before the spec. R3 §(c).1: "the implementer writes both the solution and the tests". | R4 §(e) and §(i): write tests from the instruction with the reference hidden. R2 §(d): SWE-Future writes the test patch first; FeatureLoop isolates test author from reference author. | Not settled by the corpus. The orderings can be chained (solution → instruction + interface → blind tests) but nobody in the corpus reports doing that, and the solution-first number may come from a different task domain (F11). SOTA.md §2 and §5 adopt two of them without noticing the tension. |
| C5 | First removal-based feature synthesis | R1 §(b): SWE-Flow (Jun 2025) is "first" | R2 §(f) F1: SWE-Dev is May 2025, Commit0 is Dec 2024, same mechanism | R2. Do not say "first" about anyone. |
| C6 | How good LLM judges are | R1 §(d): best F1 0.50; 78.72% accuracy. R4: F1 0–79%. | R5 §9.1: 87% on clarity, 60–68% on test adequacy, precision 0.93–0.95 at recall 0.37. RELATED_WORK §3: 67% on test correctness. | All can be true: different decisions and metrics. The consistent reading is R5's: a flag, not a gate. SOTA.md's "F1 10–13%" is the outlier (F6). |
| C7 | Epoch's "Flawed" verdict on SWE-bench Verified | R3 §(b).1: unverified, search snippet | R5 sources: review dated 2026-09-03, "Read" | R5. |
| C8 | Minimal loop versus vendor harness | R3 §(a) item 6: parity | R3 §(e): +2.4 to +8.5 for native harnesses on hard tasks; R3 §(b).4: best mini-swe-agent entry on the official Terminal-Bench 4.1 board is 27.0% (weaker model) | The cautious half. Parity is shown for strong models on bug-fix tasks only. |
| C9 | Cost per task | R3 §(h).3: fifty tasks "in the low hundreds of dollars" | R4 §(h): about $5 per instance for a strengthening loop alone. R5 §8: $1.45–$4.98 per task for auditing. R1 §(d) table 3: about 2.29M tokens per agent-invented feature (BugPilot). | R3's budget leaves out the certificate, the independent solvers and discarded candidates. See §7. |
| C10 | Effort | R4 §(i): about 7–10 days for checks 1–5 | R5 §(d): "all five fit in about two weeks", 4–6 days for a certificate that overlaps R4's checks | Neither. Both "assume … a sandboxed solver harness" (R5 §(d) preamble). That harness does not exist. |
| C11 | Share of features in SWE-bench Verified | R5 §3: about 9% | R2 §(e): 9%, 13.6% or 18–22% (flagged CONFLICT) | Unresolved. Keep it off slides. |
| C12 | Terminal-Bench 2.0 hackability | 15% (R5 §8, June paper) | 53% (R5 §8, October paper) | Flagged by R5 itself. Different attackers. Quote neither as "the" rate. |
| C13 | Does the hackathon layout match Harbor | HACKATHON.md §4 and SWE_BENCH.md §0: "matches the Harbor task format" | RELATED_WORK.md §1: Harbor uses `solve.sh` and `test.sh` and "emits no standalone `.diff` files … probably a variant" | RELATED_WORK.md. The interface is unknown. |
| C14 | Organiser timeline | HACKATHON.md §1: finalists 15 Dec, mentor connect 16 Dec, top 10 | `raw/hackathon-info.txt` §8: finalists 7–14 Dec, mentor connect from 15 Dec, top 10–15 | The event page, but the notes are an AI-written summary of a session and should not be trusted over it for anything. |

Smaller date and number slips (SWE-Bench Pro Verified dated Sept in R3, Oct in R4; SWE-ABS 19.71% versus
19.78%) are already flagged in the reports and do not affect decisions.

---

## 3. Weak evidence, ranked by how much the direction leans on it

1. **"FeatureBench's factory is removal-only and cannot invent features."** A README, three weeks old, read
   once; R1 §(f) says it "does not show how to target one given repo". SOTA.md §9 calls this "our whole
   differentiation". Nobody has opened the code.
2. **"Forward feature generation is open."** Built from absence claims in papers read to 100k characters
   (TaskPilot, SWE-Hub "Section 7 cut"). Limitations and release statements sit at the end of papers. An
   absence claim from a truncated read is the weakest kind of evidence in this corpus.
3. **"Nobody ships a per-task test-quality artefact."** A search result. The two closest works are an
   abstract-only read (ExpertCrowd-SWE, ten days old) and a partially read paper (FeatureLoop).
4. **No yield or cost number exists for the step we plan to build.** R1 §(d) table 1 says so directly.
   R3 §(c).1's "more than half of attempts" for a medium feature is labelled "my inference, not a published
   number". The $1–5 per run figure is also the agent's estimate. The feasibility of §8 rests on two guesses.
5. **TestPrism 59.67% → 28.00%.** One preprint, v2 dated 8 Nov 2026. Its "valid" labels come from the source
   benchmark's own verifier (R4 §(j) 3), which is the instrument under suspicion. It is the main argument for
   "the matrix is not enough".
6. **STING 380 versus 50.** One preprint. It is the only reason to prefer LLM-written wrong solutions over
   operator mutants. R4 §(d) row 3 also reports LLM mutants compile only 67% of the time.
7. **Interface effect.** Confounded headline number (F5), then n = 30 and n = 68.
8. **Minimal-loop parity** (F8, C8).
9. **OpenAI audit figures.** Vendor posts about benchmarks the vendor is retiring. The 59.4% is of 138
   problems chosen *because o3 failed them* (R4 §(c)). SOTA.md says "audited hard problems", which is
   accurate but will be heard as "59% of Verified". Word it carefully.
10. **The organiser facts.** The 3-state matrix as "mandatory", the package layout and "three repos" all
    come from `raw/hackathon-info.txt`, which opens "Here is all the information specifically for Track 1…".
    That is a model's summary of a call. HACKATHON.md marks these *(explainer)*, which is right, but
    ARCHITECTURE.md and the code treat them as the specification.
11. **Vendor and aggregator leaderboards** in R3 §(b). Not load-bearing for us. Ignore.

One mild reassurance, for what it is worth: the arXiv identifiers and dates across the five reports are
mutually consistent in order, so the citations do not look garbled. That says nothing about content.

---

## 4. Novelty claims under attack

### The "open" items in SOTA.md §3

| # | Closest prior work in the corpus | Remaining gap | Hostile one-liner | Defensible? |
|---|---|---|---|---|
| **O1** forward features with a funnel | SWE-Future (automated, 60 feature tasks, R2 F2). FeatureLoop publishes a funnel of sorts (123 → 61). TaskPilot. Change2Task reports funnel and about $1.90 per task for a feature-addition family (R1 C1), though PR-derived. | Reporting only: candidates → kept and dollars per kept task for automated forward tasks. On one or two repos and 10–20 tasks it is an anecdote. | "SWE-Future already generates never-existed feature tasks automatically; you added a spreadsheet." | As a reported number, yes. As "first" anything, no. |
| **O2** per-task test-quality certificate | FeatureLoop (both probes at construction). ExpertCrowd-SWE (control patches per task, unread). TestPrism (scores tests against 5 valid + 5 invalid). SWE-ABS, STING (post hoc). SSR inverse mutation. Harbor already supports multiple reference solutions and `harbor check` (R3 §(f)). | Doing it automatically, with no human, at generation time, and shipping the labelled implementations inside the package. Moderate, and it shrinks if ExpertCrowd-SWE does what its abstract suggests. | "FeatureLoop already probes its tests with valid alternatives and faulty variants; you automated a subset and let the same model mark its own homework." | Yes, if the circularity in §8 is handled and the words "certificate" and "proof" go. |
| **O3** automatic Interface section | "Between Spoilers and Guesswork" does exactly this. NoCode-bench, SWE-rebench V2, FeatureArc, Scale-SWE. Leak lints: SWE-Future, FeatureLoop. | None that I can see. | "This is last month's DefUse hint generator plus a grep." | No. Adopt it and cite it. |
| **O4** variation measured from behaviour | BenchScope (post hoc, needs many models). RACE-bench step types. FeatureLoop's ten evolution types and seven software forms. CalibForge near-duplicate filter. BenchEvolver memory. SEBGen (unread; R5 marks it unverified, and its "skill diversity" dimension could overlap). | Real: nobody in the corpus reports execution-derived overlap between generated tasks in one repo. But the proposed measure is under-specified (see §8 item 5) and unvalidated. | "You invented a metric, scored yourselves on it, and report that you did well." | Yes, the best of the seven, if it is presented as observable overlap with a negative control and not as a metric. |
| **O5** modification tasks, fourth test class | SWE-bench semantics already cover it: a test updated in the test patch stops being pass-to-pass by construction (SWE_BENCH.md §2–3). FeatBench is modification-only and identifies "new/changed tests". SWE-Compass has Feature Enhancement. RACE-bench names "change existing semantics". | A label and a display. SOTA.md already admits the gap is "the agent's inference". No report looked at the test-evolution or test-repair literature. | "Every PR-mined benchmark handles updated tests through the test patch; you renamed a subset of FAIL_TO_PASS." | Weak. Not worth pitch time. |
| **O6** loop ledger | SWE-smith per-strategy yield and cost. OpenSWE full cost disclosure. BenchEvolver stop rules. CalibForge probe curve. | None as a method. | "That is a log file." | Not novelty. It is good evidence for "responsible use of resources". File it there. |
| **O7** small application repos | FeatureLoop (CLI, service, TUI, browser). SWE-Lancer. SWE-bench Pro commercial set. DeepSWE, APEX-SWE, Surge (R5 §5.2). | None that is ours: the organisers choose the repo. | "The organisers picked the repo; every team in the track has the same 'opening'." | No. Drop it. |

### The pieces of the candidate direction in SOTA.md §8

| Piece | Verdict |
|---|---|
| Forward generation steered by a feature-type grid | The grid is R2 §(g)'s own proposal ("not something a paper does"), assembled from other papers' axes. Fine as engineering. A hostile reader calls it "a category list in the prompt". Its value depends entirely on the duplicate check in O4. |
| Removal-based second strategy | Taken (six groups), carries a contamination problem, and needs runtime tracing that R1 §(e) lists as fragile. Not cheap to build. FeatureBench's MIT CLI already exists. |
| Interface section and lint | See O3. Build it because blind test-writing fails without it (R4 §(b): 4% → 20% with name hints; R2: FeatureArc 18.1% compile failures). Do not pitch it. |
| Test-quality certificate | See O2. |
| Modification tasks with an "expected to change" class | See O5. |
| Behaviour-signature metric and near-duplicate rejection | See O4. |
| Loop ledger | See O6. |
| Umbrella line: "every task ships with executable proof that its tests are both strong and fair" | "Proof" is wrong. R4 §(j) 3 says fairness has no ground truth. Hostile version: "A model invented the feature, wrote the answer, the tests and the wrong answers, then judged the result. Where is the independent evidence?" |
| "Theirs masks existing features; ours creates new ones and certifies the tests" | Unverified against FeatureBench's code, and incomplete: it must also be distinguished from SWE-Future and FeatureLoop. |

### Wording that survives

- **O2:** "Each package includes the implementations we tested the tests against (reference, stub, N operator
  mutants, M model-written wrong variants, K solutions written from the instruction alone) and how each was
  classified, so anyone can re-run them. Earlier work applies such probes after release or with human review
  (SWE-ABS, STING, FeatureLoop); we run them automatically when the task is created. Labels on model-written
  variants were checked by a person for [n] tasks."
- **O4:** "We do not claim a diversity metric. For every pair of tasks we report files and functions
  changed, overlap in pre-existing code the feature tests execute, and grid cell. A deliberately trivial
  variant (rename only) is flagged as a duplicate by the same check."
- **O1:** "For [n] forward-generated feature candidates on [repo] we report how many survived each gate and
  the cost per accepted task. We did not find these figures in the feature-task generators we read (list)."
- **Everything else:** "we adopt X from Y". Adopting current practice with judgement is itself what the 15%
  "engineering judgement" criterion asks for.

---

## 5. What the corpus missed

### Non-research gaps (these block decisions today)

1. **The official task interface.** HACKATHON.md §10 lists it as open. Every packaging decision, including
   whether Harbor matters at all, is a guess until it arrives (C13). Nobody has asked the organisers.
2. **Model access before the deadline.** The event page lists "AI Credits for Finalists: Unlock model API
   access and credits" (`raw/hackathon-page.txt` lines 189–190) and "Organiser-provided model API access and
   dedicated AI credits for finalists" (line 253). Read plainly, API access may be a finalist perk, and
   finalists are named after the 6 Dec deadline. HACKATHON.md §7 and `config/factory.example.toml` ("AI
   credits come from the organisers") assume the generous reading. If the strict reading is right, the team
   pays for every token in §7's budget and D4 is decided by whatever key the team already has.
3. **Whether it runs here.** No container runtime is installed. The machine is arm64 with 16 GB RAM and
   10 cores. The host Python is 3.14. R3 §(f) quotes SWE-bench's guide asking for 16 GB *inside* Docker and
   warns that arm64-validated tasks can fail on a judge's x86-64 machine. The validator currently runs
   generated code directly on the host (ARCHITECTURE.md "Known limitations"), which becomes a safety problem
   the moment an agent is given a shell.
4. **What the target repos look like.** The explainer's example is "an e-commerce clothing website". If the
   repos are JS/TS web apps with a database, most tooling evidence here (mutmut, pytest plugins,
   Python-library benchmarks) does not apply, tests may need services, and R4 §(j) 6 says JS/TS is "nearly
   absent" from test-strengthening work. R1 §(e) says multi-service systems are out of scope for published
   pipelines.
5. **Team size and hours.** Nothing in the plan states who is building. Feasibility cannot be judged
   without it.
6. **The project is not yet a git repository.** A public GitHub repo is a required deliverable.

### Research gaps

7. **How to make a model propose a good feature.** D1's core step has no how-to anywhere: what repo context
   the proposer needs, how to keep proposals implementable and non-trivial, what fails. The corpus surveys
   who does forward generation and not how.
8. **Realism of invented features.** The brief says "realistic". FeatureLoop grounds each direction in at
   least two public issues; SWE-Future forecasts from issue and PR history (R2 F2). No report asks how we
   would ground or evidence realism on a repo handed to us, possibly as a zip with no issue tracker.
9. **Are "invented" features already upstream?** If the supplied repo is an old commit of a public project,
   a model may propose features that later versions contain, and the contamination argument collapses.
   FeatureLoop filters for this. R5 §4.3 notes no one has measured contamination on synthetic tasks.
   SWE_BENCH.md §6 still says "fresh synthetic tasks (no contamination)".
10. **Competing entries (Track G).** Originality is judged against the other teams, not against arXiv.
    Every team will have the matrix and an LLM generator. Nobody looked at what a typical entry will be.
11. **The jury.** R5 §5.2 found Innodata's public language ("audit-ready evidence", "automated evaluation
    alone is not enough"). SOTA.md §10 item 5 files the sponsor under "low priority". For 15% of the score
    this is the cheapest pitch input available.
12. **Code-level reading of what we plan to borrow.** SWE-gen, Change2Task and FeatureBench were assessed
    from READMEs.
13. **Per-test-ID grading across frameworks.** Everything in SOTA.md §5 assumes it. R1 §(e) shows it is its
    own sub-problem (LLM-written log parsers with five regeneration rounds). No practical plan exists for
    pytest, Jest or JUnit output.
14. **Small-sample statistics.** How to report a kill rate from 8 variants, an acceptance rate from 2
    solvers, or a solve-rate spread from 12 tasks. R5 §2 touches this for IRT only.
15. **Software-engineering literature outside benchmarks:** test evolution and repair (bears on O5),
    requirements ambiguity, mutant subsumption and equivalence. Only mutation tooling is covered.
16. **Demo engineering.** A live demo "generating and validating a package" is a required deliverable. R3
    reports minutes to an hour per agent task. Nothing addresses latency, caching or what happens when the
    live candidate is rejected on stage.
17. **Anything after 19 Nov.** At least seven of the load-bearing sources are under six weeks old. The finale is
    20 Dec. "Nobody does X" has a half-life of weeks in this area.

---

## 6. Decisions D1–D7

| # | Enough evidence? | What I would decide | Main risk | Cheapest thing that settles it |
|---|---|---|---|---|
| **D1** how to generate | Enough to choose, not enough to scope. The brief's own example is a forward feature, so forward generation is primary on rubric grounds, whatever its novelty. No yield figure exists. | Forward generation as the one strategy we make reliable. Bug-fix tasks as a cheap second type, reusing the mutant machinery from D2. No tracing-based removal. | Low yield or trivial features; tests that mirror the reference. | One-day spike: five forward features on a stand-in app repo, counted honestly (follow-up 3). |
| **D2** proving tests | Yes. Four reports converge on labelled-implementation pools. | Per-test-ID matrix, stub control, reruns; operator mutants on the diff; about five model-written wrong variants; one solution written from the instruction alone; a blind human audit of every shipped task. | Circular evidence (§8). Strengthening loop overfits tests to the reference (SWE-ABS 10.6%). | Already settled. The open question is cost, answered by follow-up 3. |
| **D3** variation | No. No measure in the corpus is validated, and the proposed one is ill-defined across tasks. | Declared grid of three axes, plus pairwise overlap of changed functions and of test coverage over pre-existing code. Report it as a table. Reject near-duplicates. No steering archive. | Taxonomy theatre (R5 §3, BenchScope); a measure that says "all different" for everything. | Half-day spike on three hand-made tasks, one a rename-only copy (follow-up 6). |
| **D4** harness | No. Provider and credits are unknown. | Use whatever headless agent CLI the available key supports for implementer and solver, inside a container. It is the least code. Fall back to a mini-SWE-agent-style loop only if the provider forces it. Do not write our own loop for its own sake. | No credits before 6 Dec; rate limits; one vendor for every role. | Ask the organisers (follow-up 2). |
| **D5** format | No, and research cannot answer it. | Keep the internal model neutral and the writer thin. Build no Harbor export until the spec arrives. If nothing arrives by about 26 Nov, add a Harbor export as a hedge. | Rework late in the schedule. | Ask the organisers (follow-up 1). |
| **D6** loops | Yes. | Repair loop, two rounds. Test-strengthening loop, two rounds, inside D2. No difficulty calibration loop, no strategy budget. The ledger falls out of logging. | A repair "fixes" a failure by weakening a test or drifting the spec (R5 §8). | None needed. Guard: a repair may not delete assertions, and pools are re-run after any repair. |
| **D7** showing impact | No, and at our scale it cannot be had. R5 §2: single-attempt probes are noisy and "a 3–5 solver panel cannot support IRT". | Do not claim the tasks separate strong from weak models. Show a small table (two models, all tasks, counts) labelled as a small sample. Lead the impact story with the re-runnable evidence, in the sponsor's own "audit-ready" vocabulary. | Over-claiming from a dozen tasks. | None. It is a wording decision. |

---

## 7. Feasibility

**Is SOTA.md §8 achievable?** No, not as listed. SOTA.md says so itself and then does not choose.

**Where the skeleton is.** About 900 lines. Loading, analysis, packaging and an exit-code matrix on the host
work. `propose_tasks`, `implement_solution`, `write_tests` and the LLM client raise `NotImplementedError`.
There is no container, no agent loop, no per-test grading and no solver. Every estimate in R4 §(i) and R5
§(d) starts from infrastructure that is not there (C10).

**Rough sizing (my estimate, person-days).**

| Block | Days |
|---|---|
| Container runtime, repo image, validator running inside it | 1–2 |
| LLM client and agent integration | 1–2 |
| Proposer, implementer and test writer working well enough to pass the matrix | 3–5 (the real unknown) |
| Per-test-ID grading, reruns, stub control | 1–2 |
| Aligning to the official interface when it lands | 0.5–2 |
| Report page and a demo mode | 1–2 |
| Video, deck on the official template, README, public repo | 2–3 |
| **Unavoidable base** | **10–18** |
| Interface section and lint | 1–2 |
| Wrong-solution pool with strengthening | 3–4 |
| Valid-alternative pool | 2–3 |
| Exploit agent and harness hardening | 1–2 |
| Variation signature, archive, steering | 4–6 |
| Modification tasks with a fourth test class | 2–3 |
| Removal-based strategy | 3–5 |
| **All of §8 on top** | **16–25** |

That is 26–43 person-days against 17 calendar days, of which the last three belong to the video and deck.
A solo builder has perhaps 12–14 working days. Four people full-time could approach it and would spend much
of the gain on coordination.

**Money (my estimate).** A task with the D2 evidence needs roughly six to ten agent runs. At R3's $1–5 per
frontier run that is $10–40 per accepted task, multiplied by one over the yield, which nobody knows. Twelve
tasks at 40% yield is at most roughly $300–1,200 if every role uses a frontier model, and far less with a cheap tier
for wrong variants and solvers. Fine with credits, material without them (§5 item 2).

**Minimum version that is still distinctive.**

1. Forward feature generation on the supplied repo, in a container, with a bounded repair loop.
2. Instruction with an automatically extracted Interface section. Tests written from the instruction and
   interface with the reference hidden, then checked against the reference.
3. Per-test-ID 3-state matrix, stub control, three to five reruns.
4. A **test card** per task: operator-mutant kill count on the changed lines, about five model-written wrong
   variants including a hard-coded cheat, and one solution written from the instruction alone by a different
   model where possible. Counts, not percentages. The implementations ship in the package.
5. A variation table: grid cell, changed functions, coverage overlap, with one deliberate near-duplicate
   shown being rejected.
6. Funnel and cost per accepted task, from logs.
7. Eight to twelve tasks on the chosen repo and two or three on a second repo with prompts frozen, to show
   it "generalises beyond one hand-prepared example".
8. Two people blind-review every shipped task against the four defect classes; publish the result,
   including disagreements and every manual edit (the FAQ requires the last).

Items 4, 5 and 8 together are what a typical entry will not have.

**Cut order.** First: modification tasks (O5). Second: removal-based strategy. Third: solver-based
difficulty calibration. Fourth: the exploit agent (keep the hard-coded-cheat variant and a short harness
checklist). Fifth: Harbor export, unless the official interface turns out to be Harbor. Sixth: steering
archive beyond prompt conditioning. Seventh: a second language. If time is still short, cut the independent
solution from item 4 before cutting the human audit.

**Critical path.** Model access → agent in a container → first forward task passes the matrix with no manual
edit → per-test-ID grading and controls → wrong pool and one independent solve → batch of tasks plus second
repo → variation table, ledger, human audit → freeze by 3 Dec → video and deck.

**Checkpoint.** If by 24 Nov no forward-generated task has passed the matrix end to end without a manual
edit, drop the independent solution from item 4 and the coverage overlap from item 5, and ship matrix,
controls, mutants and the audit.

**Schedule risks, largest first.**

1. Forward-generation yield and quality: no number exists anywhere (§3 item 4).
2. The interface spec arrives late or differs from the assumed layout.
3. No organiser credits before the deadline, or rate limits that stretch a batch across days.
4. The supplied repo needs services, or is in a stack the tooling does not cover; plus arm64 versus the
   judges' machines.
5. The live demo: a full task may take tens of minutes and can be rejected by our own gates. It needs a
   recorded-response mode and one short live path.
6. More research. PLAN.md still describes thirteen agents and six phases. Each further day of reading is a
   day off item 1 of the critical path.

---

## 8. Methodological risks in the project itself

1. **One model family in every role.** Reference, tests, wrong variants, "independent" solution and judge
   will likely come from one vendor's models, because credits come from one place. Their blind spots are
   shared. R5 §4.3 (BenchEvolver), R5 §9.2 (self-preference) and R5 §9.3 item 4 all warn of this, and SOTA.md
   §5 does not carry the warning over. A kill rate against self-written wrong answers is an upper bound on
   test strength. Mitigations: operator mutants as a model-independent floor; a different family for the
   solver even if it is a cheap one; people for the audit.
2. **Labels without ground truth, in both directions.** A model-written "wrong" variant that is actually
   correct and gets rejected is counted as a kill when it is evidence of an unfair test. A surviving variant
   waved through as "equivalent" by the same model hides a weak test. Variants that fail to compile (R4: a
   third of LLM mutants) are trivially "killed" and inflate the rate. Report kills by reason, exclude
   non-running variants, and have a person check the labels on a sample.
3. **Strengthening until the number looks good.** If tests are added until every variant dies, the kill rate
   is 100% by construction. Report the rate before strengthening, and score the final tests against a fresh
   set of variants generated after the tests are frozen. Re-run the reference and the independent solution
   after every added test (SOTA.md §5 has this rule; keep it).
4. **The matrix is a self-consistency check.** R3 §(c).1 says so. With exit-code grading, state 3 "fails" on
   an import error, which shows a missing name, not missing behaviour. The stub control exists to close
   this; until it is built the matrix proves less than ARCHITECTURE.md claims.
5. **The variation measure is not defined across tasks.** SOTA.md O4 and R5 §(d) 4 propose distance based on
   "which wrong solutions fail which tests". Wrong solutions are specific to one task and cannot be run
   against another task's tests, so two tasks' kill patterns share no axis. What is comparable is the set of
   pre-existing lines each task's tests execute, and the functions each reference changes. Even then,
   features in different files will score "different" whether or not the behaviour differs. Hence the
   negative control: a rename-only copy must score as a duplicate, and two tasks with the same rule shape in
   different modules should be discussed, not hidden.
6. **Self-assigned grid labels.** If the proposer picks the cell, "we cover 9 of 12 cells" restates the
   prompt. R5 §3 calls this out with BenchScope. Have someone other than the generator assign cells, or show
   that cells differ in the execution data.
7. **Tiny samples.** Twelve tasks, two or three solvers, one attempt each. R5 §2 cites about 2% paired
   standard error per run on 500 tasks; on a dozen the uncertainty swamps any model difference. Flake reruns
   of five have little power either (R4 §(g): about 170 for 95% confidence). Print counts, state the limits.
8. **Tuning on the demo repo.** Prompts adjusted until the supplied repo yields well, then a yield reported
   on that repo, is fitting to the hand-prepared example. Freeze prompts, then run a second repo.
9. **Manual rescue.** The FAQ allows manual fixes if recorded. A funnel that silently includes hand-fixed
   tasks is worthless as evidence. Log edits at the moment they happen.
10. **"Contamination-free."** Not supported. R5 §4.3: the repository is still in training data, and nobody
    has measured contamination on synthetic tasks. Say "the reference solution has never been published".
11. **Hard and broken look the same.** If any solver result is shown, an all-fail task must be inspected
    before it is called hard (R5 §2). SOTA.md §4 row 2 has this right.

---

## 9. Follow-ups, ranked

| # | What to find out | Why it changes a decision | Type |
|---|---|---|---|
| 1 | The official interface spec, the three repos and their delivery date. Is it Harbor? Are modification and bug-fix tasks scored? What machine and runtime will judges use? | Decides D5, whether Harbor export is mandatory or wasted, the language of all tooling, and whether arm64 validation is acceptable. | Question for the organisers (support+innodata@hack2skill.com) |
| 2 | Do non-finalists get model API access before 6 Dec? Which provider, what limits? Also confirm the API-key FAQ wording. | Decides D4, the budget, whether a second model family is affordable, and how many tasks we can make. | Question for the organisers |
| 3 | Install a container runtime. On a small stand-in application repo with tests, drive an agent to produce five forward features with tests. Record how many pass the matrix with no manual edit, wall-clock time, tokens and dollars. Try tests written blind from the instruction against tests written with the solution visible. | The only source of a yield and cost number for D1. Sets the task count, tests the C4 ordering question, and tells us how long a live demo takes. | Hands-on spike, 1–1.5 days |
| 4 | Read in full, not through a truncating reader: FeatureLoop (construction probes, the ten evolution types), SWE-Future, ExpertCrowd-SWE, "Between Spoilers and Guesswork", TaskPilot (release and numbers). | Decides whether the O1, O2 and O4 wording in §4 survives, and confirms O3 is taken. | Desk research, 2–3 hours |
| 5 | Clone FeatureBench and read the `fb generate` path. Can it target an arbitrary repo? Is it removal-only? | SOTA.md §9 calls this "our whole differentiation". Also decides whether to borrow from it. | Hands-on, half a day |
| 6 | On three hand-made tasks, one a rename-only copy of another, compute changed-function overlap and coverage overlap. Does the copy stand out? | Decides whether D3 has a measure or only a table of labels. | Hands-on spike, half a day |
| 7 | Who on the team blind-reviews tasks, with what rubric, and how many can they do? | The human audit is the only evidence in the plan that is not circular. If nobody can do it, the O2 wording must weaken. | Team decision, one hour |
| 8 | Search GitHub for other entries to this hackathon and similar student "task factory" projects. Re-read Innodata's public evaluation pages for the jury's vocabulary. | Changes the pitch and what counts as distinctive, not the build. | Desk research, 1–2 hours |

Everything else in PLAN.md Phases 1–5 should stop. The remaining uncertainty is in building, not reading.

---

## 10. Verdict

**Yes, with conditions.** The corpus is good enough to choose the direction now.

Reasons for yes:

- The direction (forward feature tasks, with re-runnable evidence about the tests) follows from the rubric
  and the organisers' own example. It does not depend on any contested novelty claim.
- On what to build for validity (D2) and which loops to skip (D6), four reports agree and cite overlapping
  sources.
- The reports label their own uncertainty well enough that the weak spots can be found, as this review shows.

Conditions:

1. **Correct SOTA.md before anyone quotes it.** Fix F1–F8 in §1. O3 and O7 come off the novelty list. O1 and
   O2 are reworded as in §4.
2. **Send follow-ups 1 and 2 today.** The interface and the credits are worth more than any further paper.
3. **Run follow-up 3 before fixing scope.** No task count, budget or demo plan is credible without one
   measured yield.
4. **Adopt the minimum version and the cut order in §7 now,** with the 24 Nov checkpoint.
5. **Put the human audit in the plan.** Without it the validity evidence is one model agreeing with itself.

What the corpus is not good enough for: any sentence containing "first", "only", "nobody" or "proof".
