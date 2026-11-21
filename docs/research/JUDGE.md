# Hackathon Judge assessment of the build options

**Written:** 2026-11-19. **Role:** jury member, Track 1; senior engineering lead at a company that sells
evaluation data and benchmarks.
**Read:** [HACKATHON.md](../HACKATHON.md), `docs/raw/hackathon-page.txt`, `docs/raw/hackathon-info.txt`,
[IDEAS.md](IDEAS.md), [SOTA.md](SOTA.md), [REVIEW.md](REVIEW.md), [VERIFIED.md](VERIFIED.md) (summary and
consequences), [sota/6-repo2rlenv.md](sota/6-repo2rlenv.md) (§6–§9), [README.md](../../README.md),
[ARCHITECTURE.md](../ARCHITECTURE.md), all of `src/task_factory/` and `tests/`.
**Did not do:** any web research. I ran the project's own test suite and nothing else.

**How to read the numbers.** Every score is my judgement of what would be in front of me on 7 Dec, not a
measurement. Nothing in this project has generated a task yet, so every total rests on a yield nobody has
observed. Judges disagree with each other by about five points on a submission like this; treat a margin
under eight points as no margin.

**Short version.**

- Submitted today, this scores about 15 out of 100. The skeleton is honest and the two tests pass, but
  `task-factory generate` raises `NotImplementedError`.
- Option M and option M− land within three or four points of each other when both go well. The choice
  between them matters much less than two things no option budgets for: whether forward generation yields
  on the real repo, and whether the evidence is readable in the minutes I will give it.
- As planned, every option's weakest criterion is the one where ordinary teams are strongest: the demo.
- My recommendation is M− with the evidence made visible, built in order of points per day, with the
  independent solution as the first stretch item. Details in §7.

---

## 1. How I actually experience a submission

There are two audiences and the documents here treat them as one.

- **Round 1, 7–14 Dec.** Remote, asynchronous. I shortlist ten from a pile. I never meet you. The "live
  demo generating and validating a package" reaches me as a video.
- **Demo Day, 20 Dec.** In the room, in front of Innodata leadership. The same demo is now truly live, with
  questions.

You only reach the second by winning the first, so optimise for the first.

### Round 1: about 12–15 minutes per submission, in this order

| Step | Time | What I do | What I decide here |
|---|---|---|---|
| Deck, on the official template | 2–3 min | Skim. Look for one diagram, one results table, one limitations slide. | Whether this is a pipeline or a prompt. Whether the team knows what it did not do. |
| Demo video | 3–5 min, often at 1.5x | Watch for a command being typed and a package appearing. I skip narration over slides. | Whether it runs. This is most of the 25% for implementation. |
| Repository README | 2 min | Find the setup steps, the sample-output folder, the status line. | Whether I could run it, and whether I trust the status. |
| One sample package | 3 min | Open `instruction.md` first, then the solution diff, then the evidence. I pick the package myself, usually not the first one. | Validity and half of variation. |
| The list of all sample tasks | 1 min | Read the titles only. | The other half of variation. |
| Try to run it | 0–5 min | Only if it is one command and needs no key of mine. Most submissions fail this, so most judges skip it. | A bonus point on implementation when it works. |

I do not read architecture documents, research notes or JSON files. I read what GitHub renders.

### The three things that raise my impression

1. **An uncut take with a clock in it.** One command against the supplied repository, a stage log scrolling,
   a package at the end, the validation table going green and red where it should. If a candidate gets
   rejected on camera and the tool says why, better still.
2. **A sample instruction that reads like a ticket an engineer would accept,** and a solution diff that
   edits existing files in more than one place. The organisers' own example (discount codes with
   eligibility rules and spending thresholds) is the bar.
3. **One screen where I can see the tasks are different and the tests are strict.** A gallery of the tasks
   with one line each on the behaviour changed, and for one task a grid of implementations against tests
   with the wrong ones failing.

### The three things that sink it

1. **Any sign the generator did not run.** "Stubs", "TODO", a video that is a slideshow, or sample packages
   that look hand-written. The README today says "The LLM-backed generation stages are stubs." That
   sentence is honest and must be gone by 6 Dec.
2. **Tasks that are the same task.** Six "add a validation rule to module X" tickets, or features that add
   one new file and touch nothing else.
3. **Claims I can check and that turn out inflated.** "First", "only", "proof", "contamination-free",
   "works on any repository", percentages computed from eight items, or a hand-fix that is not disclosed.
   One of these and I stop taking the other numbers at face value.

### What the current state looks like to me

I checked rather than trusted the README.

- `PYTHONPATH=src python3 -m unittest discover -s tests` runs two tests in about two seconds and both pass,
  on Python 3.14.4. One validates a hand-made discount task on a toy repo; the other shows a weak test
  being rejected. That second test is the best instinct in the codebase.
- `generation/pipeline.py`: `propose_tasks`, `implement_solution` and `write_tests` raise
  `NotImplementedError`. `llm/client.py` has no provider.
- `validation/matrix.py` grades by exit code on the host. `evidence.json` is three states and a log tail.
  State 3 will "fail" on an import error, which shows a missing name and not missing behaviour
  ([REVIEW.md](REVIEW.md) §8 item 4 says the same).
- No container runtime is installed. The project is not a git repository. There is no `output/` folder.
- About 900 lines in total.

If this were submitted as is: implementation 1.5, validity 2, variation 0, originality 3, impact 1. About
**15 out of 100**. The research is far ahead of the build. Seventeen days remain.

---

## 2. Scores for M, M−, R and F

Scored 0–10 per criterion against the published rubric, then weighted (25 / 25 / 20 / 15 / 15).

"Optimistic" means: two or three people, a model key in hand this week, the supplied repo arrives by about
26 Nov in a stack the tooling covers, and forward generation passes the matrix without manual edits often
enough to make eight or more tasks. "Pessimistic" means: one person, or a low yield, or a late repo in an
awkward stack, so the last pieces are half-wired and the video is made in the final day.

Options are scored **as written in [IDEAS.md](IDEAS.md)**. None of them contains a demo mode, a readable
evidence page or the work of aligning to the official interface. [REVIEW.md](REVIEW.md) §7 sized those at
1.5–4 days in its "unavoidable base"; the building-block list dropped them. So the stated effort for every
option is short by that much, and the impact scores below reflect evidence that mostly sits in JSON.

### Summary

| | Implementation 25% | Validity 25% | Variation 20% | Originality 15% | Impact 15% | **Total** |
|---|---|---|---|---|---|---|
| Current skeleton, as is | 1.5 | 2 | 0 | 3 | 1 | **15** |
| Baseline: typical team | 6 | 5 | 4 | 4 | 6 | **50.5** |
| Baseline: strong team | 7 | 6 | 5 | 5 | 7.5 | **61** |
| **M**, optimistic | 8 | 8.5 | 6.5 | 8 | 7 | **77** |
| **M**, pessimistic | 5 | 6 | 4.5 | 6 | 4 | **51.5** |
| **M−**, optimistic | 8 | 8 | 6 | 7.5 | 7 | **74** |
| **M−**, pessimistic | 6 | 6 | 5 | 6 | 5.5 | **57** |
| **R**, optimistic | 6 | 7 | 4 | 4 | 5 | **54** |
| **R**, pessimistic | 3 | 4 | 3 | 3 | 3 | **32.5** |
| **F**, optimistic | 8 | 8.5 | 6.5 | 7.5 | 8 | **77.5** |
| **F**, pessimistic | 5 | 5.5 | 4 | 5 | 4 | **48** |
| **My recommendation (§7)**, optimistic | 8 | 9 | 7 | 8 | 8.5 | **81** |
| **My recommendation (§7)**, pessimistic | 6.5 | 6.5 | 5 | 6 | 7 | **62** |

If I had to bet today, with team size, credits, repo and interface all unknown:

| | M | M− | R | F | Recommendation |
|---|---|---|---|---|---|
| One person | 57 | 63 | 40 | 50 | 67 |
| Two or three people | 71 | 71 | 45 | 68 | 76 |

My guess at the thresholds, with no knowledge of the field size: about 65 to make the top ten, about 75 to
be in the conversation for the top three.

### M: reviewer's minimum

| Criterion | Opt. | Pess. | Reason |
|---|---|---|---|
| Implementation | 8 | 5 | Opt: containerised, 8–12 tasks on the supplied repo, 2–3 on a second with frozen prompts. Not 9 because I cannot run generation without your key and some tasks will carry logged manual edits. Pess: 4–6 tasks, second repo squeezed to one task or dropped. |
| Validity | 8.5 | 6 | Opt: the strongest evidence in the track. Not 9 because it is JSON I have to dig for, one model family wrote everything, and nothing maps requirements to tests. Pess: matrix, stub and mutants only; the model-written pool and the independent solution half-built. |
| Variation | 6.5 | 4.5 | Opt: a table with a negative control is more than anyone else will bring, but I score the tasks first and the table second, and 8–12 tasks from one grid on one repo is not a wide spread. Pess: too few tasks for a table to mean anything. |
| Originality | 8 | 6 | Sensible scope, adoption with credit, counts instead of percentages, limitations stated. This criterion rewards exactly the judgement shown in the documents. Pess: the judgement is still there but the scope visibly overran. |
| Impact | 7 | 4 | Opt: clear value, dense presentation, no planned demo staging. Pess: the video is recorded on the last night and the evidence is never rendered. |

**What drives the 25-point spread.** Team size first, forward-generation yield second. M has eleven pieces.
A solo builder who starts all of them finishes few, and by the 24 Nov rule falls back to M− having already
spent days on pieces M− does not use.

### M−: checkpoint fallback

| Criterion | Opt. | Pess. | Reason |
|---|---|---|---|
| Implementation | 8 | 6 | Same foundation as M with more slack for reliability and the second repo. |
| Validity | 8 | 6 | Loses the independent solution. The rubric's four clauses (solvable, reference passes, tests detect missing or wrong behaviour, regressions protected) are still all addressed; "solvable" rests on the reference alone. |
| Variation | 6 | 5 | The reduced table (files, functions, grid cell, rename-only duplicate rejected) carries most of the visible value. The dropped coverage column is the part I would not have parsed anyway. |
| Originality | 7.5 | 6 | Slightly less distinctive; slightly better scope judgement. |
| Impact | 7 | 5.5 | No "a model that never saw the reference solved it" line. The freed days go to the demo, if they are actually spent there. |

**What drives the spread.** The same two things, with less exposure. M− gives up about three points at the
top to gain about six at the bottom.

### R: build on Repo2RLEnv

| Criterion | Opt. | Pess. | Reason |
|---|---|---|---|
| Implementation | 6 | 3 | Opt: it runs, but its quality loop needs Modal or Daytona ([sota/6](sota/6-repo2rlenv.md) §7), so I cannot repeat it, and most of the working system is not yours. Pess: the official interface is not Harbor and the fork is stranded. |
| Validity | 7 | 4 | Their quality loop is real. It is also theirs. |
| Variation | 4 | 3 | Their deduplication only, unless you add your own. |
| Originality | 4 | 3 | "A new generator and extra probes for someone else's tool." Fair engineering, low on this criterion. |
| Impact | 5 | 3 | Hard to show on screen what is yours. |

Not competitive. The deep-dive's own recommendation (keep the skeleton, borrow named files with credit) is
right and I have nothing to add. Stop spending time on R.

### F: fuller version

| Criterion | Opt. | Pess. | Reason |
|---|---|---|---|
| Implementation | 8 | 5 | As M. Harbor export adds nothing here unless the official interface is Harbor, in which case it is not optional. |
| Validity | 8.5 | 5.5 | As M. |
| Variation | 6.5 | 4 | As M. |
| Originality | 7.5 | 5 | Half a point off M for scope: the criterion says "sensible scope". Pess: an overrun is itself a scope finding. |
| Impact | 8 | 4 | A two-model table is the kind of result my eye goes to. I would also challenge it (ten tasks, one attempt). |

F buys about one point over M for three or four more days. Do not choose F. Take the one cheap part of it
(a second model run through the independent-solution machinery) only if credits and time appear.

---

## 3. The baseline, and where each option beats it

### What a typical competent team submits

A model reads the repo and proposes features. The same model writes the code and the tests in one or two
calls. A script runs the 3-state check by exit code on the host. The output is a folder per task. There is
a small web page or a tidy terminal UI. One repository. Five to ten tasks, some of them near-duplicates. A
confident video.

| Criterion | Typical | Strong | Reason |
|---|---|---|---|
| Implementation | 6 | 7 | Runs on the supplied repo. "Generalises" is asserted, or shown once on a toy. Some silent hand-fixing. |
| Validity | 5 | 6 | The mandated matrix and nothing else. It shows tests catch a *missing* feature. It shows nothing about *wrong* behaviour. |
| Variation | 4 | 5 | Different feature names, categories declared in the prompt, no check for duplicates. |
| Originality | 4 | 5 | Standard design. A generic limitations slide. |
| Impact | 6 | 7.5 | This is where ordinary teams are good: a clean UI and a rehearsed video. |
| **Total** | **50.5** | **61** | |

The top three will come from the strong end. Compare yourselves with 61, not 50.

### Where the options beat it

| Criterion | M / M− advantage over the strong baseline (optimistic) | Does it matter |
|---|---|---|
| Validity | +2 to +2.5 (5 to 6 points) | Yes. The largest and most defensible margin. The rubric says "missing **or wrong** behaviour"; the baseline has no answer to "wrong". |
| Originality | +2.5 to +3 (about 4 points) | Yes, but only if the limitations and the reuse list are on a slide and in the README, not in a 44 KB review file. |
| Implementation | +1 (2.5 points) | Only through the second repository and a container. Without the second repository there is no margin here at all. |
| Variation | +1 to +1.5 (2 to 3 points) | Small. A table does not make tasks different. The margin comes from what the proposer grid produces, which nobody has seen yet. |
| Impact | −0.5 to 0 | No. As planned, the options trail the baseline on the clarity of the demo. |

| Option | Margin over typical (50.5) | Margin over strong (61) | Large enough? |
|---|---|---|---|
| M optimistic | +26 | +16 | Yes |
| M pessimistic | +1 | −10 | No. Indistinguishable from an ordinary entry, with a worse video. |
| M− optimistic | +23 | +13 | Yes |
| M− pessimistic | +7 | −4 | No |
| R, either case | +3 to −18 | below | No |
| F optimistic | +27 | +16 | Yes, at a schedule risk that is not worth one point over M |

The pattern: when delivery goes well the margin is comfortable and comes mostly from validity. When it goes
badly the margin disappears, because rigorous work that is unfinished or unseen scores the same as no work.

---

## 4. Piece-by-piece value for money

**Method.** "Points" are weighted points out of 100 that the piece adds in my scoring, on top of a pipeline
that already generates and validates tasks, assuming the piece lands cleanly and I can see it. Pieces that
move the same criterion do not add up without limit: validity saturates at about 9. Effort is from
[IDEAS.md](IDEAS.md) where it gives one, otherwise my estimate.

I split two pieces, because their halves have very different value:

- **P4b** into operator mutants (borrowed, half a day), model-written wrong variants including the
  hard-coded cheat (about two days), and the rounds of adding tests (under a day).
- **P6** into the reduced table (files and functions changed, grid cell, rename-only duplicate rejected) and
  the coverage-overlap column.

I also added six pieces that no document plans. They are defined in §6 and labelled N1–N6.

### Gates: not ranked, because without them there is no submission

| Piece | Effort (days) | What it is worth | Would I notice it |
|---|---|---|---|
| P0 Foundation | 3–4 | Everything depends on it. Direct value about 2.5 points (container, per-test results). | No. I notice a `docker run` line in the README and test names in the evidence. |
| P1 Forward generation | 3–5 | This *is* the baseline's 50 points. Done well (tests written without seeing the reference, a grid that varies behaviour) it adds about 3 more. | Yes. It is the product. |
| N6 Align to the official interface | 0.5–2 | Zero if done. Minus 5 to 8 if not: "Packages must … follow the supplied task interface" is in the problem statement. | Only when it is missing. |
| P10 Submission | 3 | About 6–9 direct points on communication, and it is the only route by which any other point reaches me. | It is all I see. |

These four total 9.5 to 14 days. [REVIEW.md](REVIEW.md) §7 gives a solo builder 12 to 14 working days. A
solo builder therefore has between zero and four days for everything in the ranked list below.

### Ranked by points per day

| Rank | Piece | Criterion moved | Points | Days | Points/day | Noticed in 5 minutes? |
|---|---|---|---|---|---|---|
| 1 | **P6 reduced**: changed files and functions, grid cell, a rename-only duplicate shown rejected | Variation, a little originality | 2.4 | 0.75 | 3.2 | Yes, if drawn as a gallery and one rejected card. No, if it is a matrix of numbers. |
| 2 | **P12** second repository, prompts frozen | Implementation | 3.75 | 1–1.5 | 3.0 | Yes. One slide, one video segment. The rubric names it. |
| 3 | **P8 + N5** funnel and cost, broken down by rejection reason, with rejected candidates shipped | Originality, implementation | 2.1 | 0.75 | 2.8 | Yes, as one table. |
| 4 | **N1** evidence card and task gallery in Markdown | Impact, validity, variation | 2.7 | 1 | 2.7 | Yes. It is the thing I open. |
| 5 | **P4b part 1**: operator mutants | Validity | 1.25 | 0.5 | 2.5 | As one row on the card. Python only. |
| 5 | **P4a** stub control and reruns | Validity | 1.25 | 0.5 | 2.5 | As one line. Its real value is closing the import-error hole in state 3. |
| 7 | **P11** human review, manual edits logged | Validity, originality | 2.4 | 1 | 2.4 | Yes, as a table. The cheapest piece that speaks the sponsor's language. |
| 8 | **N2** demo mode: fast live path, labelled replay, re-validation with no key | Impact, implementation | 2.75 | 1–1.5 | 2.2 | Yes. |
| 9 | **N3** requirement-to-test mapping | Validity, impact | 1.6 | 0.75 | 2.1 | Yes, on the card. |
| 10 | **N4** regression control | Validity | 0.6 | 0.25–0.5 | 1.7 | Yes, as one row. |
| 11 | **P4b part 2**: about five model-written wrong variants, including the hard-coded cheat | Validity, originality, impact | 3.0 | 2 | 1.5 | Yes, as a red and green grid. It is the best single moment available for the video. |
| 12 | **P4c** independent solution from the instruction alone | Validity, impact | 2.0 | 1–2 | 1.3 | Yes, as one number per task. |
| 12 | **P5 light**: one grid cell that changes an existing rule, with the affected existing tests updated | Variation | 1.0 | 0.75 | 1.3 | Yes, in the task list. The explainer names this task type. |
| 14 | **P3** interface section and symbol check | Validity, originality | 1.0 | 1 | 1.0 | No. But tests written without the reference fail without it, so it is closer to a gate than its rank suggests. |
| 14 | **P7 reduced**: a second model run through P4c | Impact | 0.75 | 0.75 | 1.0 | Yes, and it will draw questions. |
| 16 | **P6 coverage-overlap column** | Variation, originality | 0.9 | 1 | 0.9 | No. |
| 17 | **P4b part 3**: rounds of adding tests to catch survivors | Validity | 0.3 | 0.75 | 0.4 | No. |
| 17 | **P5 full**: fourth test class | Variation | 1.0 | 2–3 | 0.4 | No. |
| 19 | **P9** Harbor export | Impact | 0.4 | 1–1.5 | 0.3 | No. If the official interface is Harbor it stops being P9 and becomes N6. |
| 20 | **P4d** separate exploit agent | Validity | 0.25 | 1–2 | 0.2 | No, beyond what the cheat variant already shows. |
| 21 | **P2** removal-based generation | Implementation | 0.6 | 3–5 | 0.15 | No. |
| — | **P7 full**: calibration loop | None | 0 or negative | 2+ | — | Reads as scope sprawl. |

### Rigorous but invisible, and how to make each visible

| Piece | Why I would miss it | How to show it |
|---|---|---|
| P0 per-test results | They live in `evidence.json`. | Print the test names in the card: "7 new tests: fail on base, pass on reference. 41 existing tests: pass on both." |
| P0 container | Infrastructure. | One line in the README that re-validates a shipped package: a single `docker run`, no key. |
| P3 interface check | It prevents a failure, so there is nothing to see. | On the card, one line: "9 names used by the tests, 9 stated in the instruction." Keep one candidate that the check rejected. |
| P4a reruns | A column of identical results. | "5 of 5 runs identical, random order." One line, then move on. |
| P4b pool | A list of patch files. | A grid: implementations down the side, tests across the top. Label the cheat row with the organisers' own words from the event page: **shortcut attempt, rejected**. The page headline is "tests that AI models can't shortcut". |
| P4b rounds of adding tests | Process, not result. | Do not show it. Report the count of wrong variants caught before any test was added, and after. |
| P6 coverage overlap | A pairwise table of fractions. | A small heatmap, and the story of the one duplicate it caught. Or drop it and reuse the coverage data for N4. |
| P8 funnel | A log. | One table: candidates in, rejected at each gate with the reason, accepted out, cost and minutes per accepted task. Each row of [ARCHITECTURE.md](../ARCHITECTURE.md)'s guardrail table becomes a row with a count. |
| P11 review | A statement of diligence. | A table: tasks reviewed, tasks flagged, each manual edit with a one-line reason. The FAQ requires the last part anyway. |

---

## 5. Attacking the pitch

The proposed sentence ([SOTA.md](SOTA.md) §8):

> "Existing open tools either invent stand-alone exercises (Repo2RLEnv), rebuild removed code (FeatureBench,
> CodeMidas), or depend on human review (FeatureLoop). We invent features that change existing code, and
> ship each task with a pool-based test-quality record and a cost-per-accepted-task funnel."

### What I would challenge

1. **The headline difference is the entry ticket for this track.** "We invent features that change existing
   code" is the brief. The organisers' example is discount codes on a shopping cart. Every team in Track 1
   will do this. The sentence separates you from four tools on GitHub and from nobody in the room.
2. **The description of Repo2RLEnv contradicts your own deep-dive.** "Invent stand-alone exercises"
   describes `code_instruct` only. [sota/6-repo2rlenv.md](sota/6-repo2rlenv.md) §6 says the `extend` family
   changes an existing project and keeps a regression set, with interface notes and a mutant gate. The
   pitch sentence was written from [VERIFIED.md](VERIFIED.md) before that correction and was not updated.
   A judge who knows the tool hears a misstatement in your first breath.
3. **"Depend on human review" is offered as a weakness, and your own plan has a human review as a
   differentiator** (P11, and the last row of the differentiation table). The sponsor sells human review.
   [REVIEW.md](REVIEW.md) F7 already noted that the vendor evidence "cuts against a fully automated
   factory". Pick one position.
4. **The funnel is in the pitch, and the differentiation table two screens later calls it "table stakes,
   not a differentiator".** Take it out of the sentence.
5. **"Pool-based test-quality record" is jargon.** I do not know what it is until you show me. Say what you
   did: you ran N wrong implementations against every task's tests and you show which were caught.
6. **The differentiation table compares you with a tool you have not run.** [SOTA.md](SOTA.md) §7: "None of
   these has been run by us." The deep-dive: "Nothing was installed or run." It is a pre-alpha project with
   daily commits, read at one commit on 19 Nov. Eight rows of "Does not" and "Partly" on a slide on 20 Dec
   is a claim about someone else's code that you cannot stand behind.
7. **Several rows are about where a file lives.** "Test card shipped inside the package: only a label and
   hash." So the difference is packaging. That is fine, if you present it as "you can re-run it" and not
   as novelty.

### Questions I would ask in Q&A

- How many candidates did you generate to get these tasks? How many did you fix by hand, and where is the
  list?
- The same model wrote the feature, the reference, the tests and the wrong answers. Who checked the
  homework?
- Who confirmed that the "wrong" variants are wrong? How many of them failed to import, and did you count
  those as caught?
- Tests were written with the reference hidden. When a blind test failed against the reference, what did
  the repair loop show the test writer? If it showed the failure, the reference leaked. Do you have the
  comparison with tests written with the reference visible, or is the benefit assumed?
- Your variation table says two tasks touch different files. How do I know the behaviour is different? Who
  assigned the grid cells, the generator or someone else?
- "Blind human audit": who, how many people, blind to what? If you are one person, you reviewed your own
  work.
- Who says the invented features are realistic? Is any of them already in a later version of this
  repository?
- You were told there are three repositories. Does it run on the other two? Show me the command and what
  you changed between them.
- How long does one task take, and what does it cost? Can you run it now on a repository I name?
- The explainer listed new features, modifications and bug fixes. Why only one type?
- Are these tasks hard enough to tell two frontier models apart? What is your evidence?
- Why not use Repo2RLEnv or FeatureBench directly and spend the two weeks on the generator?

Have a one-sentence answer to each. "We do not know; here is what we measured instead" is an acceptable
answer and scores under originality.

### Claims that would make me trust the team less

- "First", "only", "nobody". [REVIEW.md](REVIEW.md) §10 and [VERIFIED.md](VERIFIED.md) already say so.
  Seven of the main sources are under six weeks old and Demo Day is a month away.
- "Proof", "certificate", "guarantee".
- "Contamination-free". The repository is public; only your reference solution is new.
- "Works on any repository" or "language-agnostic", when `repo/analyzer.py` picks a test command from a
  short list of file names.
- "Fully automatic", next to a list of manual edits.
- Percentages from small counts. "100% of wrong variants rejected" from five variants reads as either naive
  or evasive. "5 of 5" reads as honest.
- A research-paper comparison table presented to a hackathon jury. It signals that you are arguing with
  arXiv when I am comparing you with the team that presented before you.
- More than about one minute on related work in a five-minute pitch.

### The sentence I would want to hear

> "Give it a working repository and it writes feature tasks like your discount-code example. Each one comes
> with a one-page record you can re-run yourself: the reference passes, the untouched repository fails,
> five deliberately wrong implementations fail, including one that tries to cheat, and every test that
> passed before still passes. Here are eight from the repository you supplied and three from one it had
> never seen, what each cost, and the candidates it threw away."

Related work gets one line on one slide: "The checks are adapted from published practice (PROBE, SWE-ABS,
Repo2RLEnv, IBM `swe-hints`); the full list of reused parts is in the README." Naming them shows you know
the field. Arguing with them does not help you.

---

## 6. What is missing that I will look for

None of the documents plans for these. N1–N6 are the labels used in §4.

### N2. How the live demo is staged

The page requires "a live demo generating and validating a package". [REVIEW.md](REVIEW.md) flags this
twice (§5 item 16, §7 risk 5). [IDEAS.md](IDEAS.md) has no piece for it; P10 says only "demo video".

- **Nobody knows how long one package takes.** The research quotes minutes to an hour per agent task. A
  live segment has to finish in three to four minutes or I lose the thread.
- **Needed:** a fast live path (a pre-built image, a small feature, a visible stage log); a replay mode
  that plays back a recorded run and is labelled as a replay on screen; something worth looking at while
  the agent works, such as the gallery of tasks already made.
- **When generation fails live.** It will: the gates are meant to reject candidates. Plan for it. A
  rejection with a printed reason is a good demo of a guardrail. Start two or three candidates together so
  that one is likely to be accepted. Never restart silently.
- **For Round 1,** record one uncut take with a wall clock visible. If you speed it up, say so on screen.
- **A path that needs no key.** I will not have your API key and you must not commit one, whatever the FAQ
  typo says. The command I can run is re-validation of a shipped package. Make that one line.

### N1. What the evidence looks like on screen

Today the evidence is `validation/evidence.json` with three states and a log tail, and `report.py` prints
three lines. I read what GitHub renders.

- A `TEST_CARD.md` in each package, readable in thirty seconds.
- An index of all packages in the sample-output folder: one row per task with the behaviour in one line,
  the modules touched, the size of the diff, the counts from the card, the cost, and whether it was edited
  by hand.
- Keep the JSON for machines. Nobody on the jury opens it.

### N3. Requirement-to-test mapping

The first item under "How to stand out" on the event page is "Prove each implementation meets its
requirements." The problem statement says validation evidence "should show that implementations satisfy
the requirements". Nothing in the plan connects a requirement to a test.

- Number the acceptance criteria in `instruction.md`.
- Tag each feature test with the criteria it checks.
- Show the table on the card. Flag any criterion with no test and any test with no criterion.

This is under a day and it answers the organisers' first stated wish directly.

### N4. A regression control

The rubric's fourth validity clause is "regression checks protect existing functionality". The plan covers
it only by running the existing suite on the reference. Two gaps:

- If the supplied repository has few tests around the code a feature changes, the regression check protects
  nothing, and no document checks for that. Report, per task, how many existing tests execute the changed
  functions. (This is a better use of the coverage data than the overlap column in P6.)
- There is a negative control for variation (the rename-only duplicate) and none for regression. Add one
  wrong variant that implements the feature and breaks an existing behaviour, and show the existing tests
  catching it.

### N5. Rejected candidates, shown

The strongest thing in the current test file is the weak-test case being rejected. Carry that through:
ship a `rejected/` folder with two or three real rejected candidates and the reason for each, and break the
funnel down by reason.

### N6. The official interface, and the stack

- No piece budgets for aligning to the interface when it lands. P9 is Harbor only.
- If the repositories are JavaScript or TypeScript web applications with a database
  ([REVIEW.md](REVIEW.md) §5 item 4), the borrowed operator mutants (Python) and any pytest-specific
  per-test parsing do not apply. There is no plan B. A common format such as JUnit XML, which pytest, Jest
  and Maven can all emit, would keep per-test results independent of the stack.
- The development machine is arm64. If I run on x86-64 and a package fails, that is your problem, not mine.

### Other gaps

| Gap | Why I will notice | What to do |
|---|---|---|
| **How "generalises" is shown** | P12 says "second repo". The explainer says three repositories are supplied and the factory "should still work on the others". | Use the organisers' other repositories, not one of your choosing. Tag the commit where prompts were frozen. Show the same command with a different path, and the configuration difference between runs, ideally none. |
| **Readability of generated instructions** | I open `instruction.md` first. There is no template and no example anywhere in the project; the only instruction in the codebase is a placeholder in a test. | Fix a structure: context, numbered acceptance criteria, interface, examples, out of scope. Read every shipped one aloud. |
| **Variation at a glance** | I read titles for one minute. | The gallery in N1. Name the grid's axes with the rubric's three words: behaviour, rules, interactions. Put each shipped task in a cell where I can see it. |
| **The deck template** | "Strictly on the official template". Nobody has downloaded it. | Get it today. Its headings decide what you must say. |
| **Cost and time numbers** | "Responsible use of resources" is in the rubric. The only figures in the documents are estimates ($10–40 per accepted task in [REVIEW.md](REVIEW.md) §7). | Log tokens, dollars and minutes from the first run. They cannot be reconstructed afterwards. |
| **The public repository** | A required deliverable. The project is not under version control. One large commit on 6 Dec looks like a dump, and a "prompts frozen" claim needs history to be believable. | `git init` today. Decide what of `docs/research/` is published; replace it with one short limitations file for readers like me. Remove the saved web page and its scripts from `docs/raw/`. |
| **The reused-components list** | The FAQ requires it. | A table in the README: component, licence, what it is used for. |
| **Difficulty** | The page says tasks should "fairly challenge AI coding systems". With P7 cut, nothing speaks to whether the tasks are trivial. | Report diff size and files touched per task. If P4c exists, report whether a cheaper model solved each task. Call it a small sample. |
| **Task count** | "Meaningful variation beats a high task count." | Ship six to eight that are plainly different. Do not pad to twelve. |
| **Between 6 Dec and 20 Dec** | Finalists get credits and a mentor. | Decide now what you would add with credits (the two-model table is the obvious candidate) so it is a plan and not a scramble. |

---

## 7. My recommendation

### Which option

**M− as the committed plan, with the evidence made visible (N1–N5), built in the order of the ranked list,
and P4c as the first stretch item.** Not M, not F, not R.

Reasons:

- M beats M− by about three points when both go well, and loses to it by about six when they do not.
- The pieces I added are worth more per day than the pieces M adds, and they repair the criterion where
  every option trails an ordinary team.
- P4c is the right first stretch: it reuses the agent runner, and "a model that never saw the reference
  solved it from the instruction alone" is one line I would remember.

### Changes to M−

| Change | Why |
|---|---|
| Add N6, N1, N2 as required pieces | Without them the work is done and unseen. |
| Add N3, N4, N5 | Each is under a day and answers a rubric clause word for word. |
| Split P4b. Build mutants first, then two or three model-written variants plus the cheat and the regression-breaker. Skip the rounds of adding tests unless time is left over. | The first half-day carries nearly half of the value. |
| Keep P6 reduced and present it as the gallery plus one rejected duplicate | I cannot read a pairwise matrix in the time I have. |
| P12 runs on the organisers' other repositories | That is what "the supplied repository" and "generalises" mean to this jury. |
| Allow one grid cell that changes an existing rule (P5 light) | The explainer names it; it costs under a day; skip the fourth test class. |
| Ship six to eight tasks | The page says so. |

### Three tiers, so the plan degrades in a known order

| Tier | Pieces | Days | Who reaches it |
|---|---|---|---|
| 0. Gates | P0, P1, N6, P10 | 9.5–14 | Everyone, or there is no submission |
| 1. Floor | P8 + N5, P4a, operator mutants, N1, N2, P12 | about 5 | One person, if the gates run to the low end |
| 2. Margin | Model-written wrong variants with cheat and N4, P3 + N3, P6 reduced, P11 | about 5 | Two people |
| 3. Stretch | P4c, a second model through P4c, P5 light, coverage column | 2–4 | Three people, or a good yield |

Tier 0 plus Tier 1 is about 67 points if it goes well. Adding Tier 2 is about 78. Tier 3 takes it to about
81.

### Week 1 (19–26 Nov): make one task real, and measure it

- **Today.** `git init` and a public repository. Install a container runtime. Email the organisers about
  the interface, the repositories, credits and the key wording. Download the deck template. Start with
  whatever model key you already have; do not wait for credits.
- **By 21 Nov.** Model client and an agent running inside a container. Validation moved off the host.
  Logging of tokens, dollars and minutes switched on from the first call.
- **By 24 Nov (the existing checkpoint).** On a small shop-like stand-in repository, or the supplied one if
  it has arrived: one forward-generated feature passes the matrix with no manual edit. Record the yield,
  the minutes and the cost. Those three numbers set the task count, the budget and the length of the demo.
- **By 26 Nov.** Per-test results, stub control, reruns, operator mutants. A first `TEST_CARD.md`. Three
  accepted tasks. **Record a rough two-minute screen capture of a run.** It will be ugly. It tells you what
  the demo needs while there is still time to build it.

### Week 2 (27 Nov–3 Dec): widen, then freeze

- Wrong variants with the cheat and the regression-breaker. Interface section and requirement mapping.
- Run the batch to six to eight tasks. Tag the commit. Run the other repositories with nothing changed.
- Gallery, rejected duplicate, funnel by reason, `rejected/` folder. Human review with edits logged.
- Demo mode: fast path and labelled replay. One-line re-validation with no key.
- Stretch, only if all of the above is done: P4c.
- **Code freeze on 3 Dec.** 4–5 Dec: video, deck, README, and a clean clone on a second machine, x86-64 if
  you can borrow one. Submit on 5 Dec.

### Cut immediately

- Option R, and any further reading of Repo2RLEnv beyond the files you will borrow.
- Option F as a target. P7 in any form before Tier 2 is finished. P2. P5 in full. P4d. P9 unless the
  interface requires it.
- The coverage-overlap column, unless its data is being collected anyway for N4.
- All remaining research phases in [PLAN.md](PLAN.md). The reviewer said the same. This file is the last
  research document this project needs.
- The differentiation table as a slide. Keep it as a note for Q&A.
- Percentages, and the words listed in §5.

### Three things that must be true by 6 Dec to place in the top three

1. **It runs, on camera, on their repository, and on a second one.** One command on the supplied repository
   produces an accepted package in an uncut take of a few minutes, and the same command with no prompt
   changes produces at least two accepted tasks on another supplied repository.
2. **Every shipped task has a one-page record I can read in thirty seconds and re-run with one command and
   no key.** Reference passes. Untouched repository fails. Stub fails. Named wrong variants fail, the
   shortcut attempt among them. Existing tests stay green and one regression-breaking variant is caught.
   Each requirement points at its tests. Manual edits are listed.
3. **Reading only the titles of six to eight tasks, I see different behaviours, rules and interactions,**
   and the instruction I open at random reads like a ticket a working engineer would accept.

### The single most likely way this fails

Forward generation and the foundation take the whole schedule. The repository arrives late or in a stack
the tooling was not built for, the yield is low, and the days set aside for the video and deck shrink to
the last thirty-six hours. The result is a careful pipeline with four tasks, evidence in JSON, and a video
I cannot follow. That scores about 50, the same as an ordinary entry, after three times the work. The
research has already been done to a higher standard than the hackathon requires; the risk now is entirely
in building and in showing.

---

## 8. Decisions I need from the team

Each of these would let me tighten the scores in §2.

| # | Decision | Why I need it | How it changes the recommendation |
|---|---|---|---|
| 1 | **How many people, and how many hours a day until 6 Dec?** | Decides which tier is reachable. It is the largest single driver of every spread in §2. | One person: commit to Tier 0 and Tier 1 only, and take Tier 2 in ranked order as time allows. Two: through Tier 2, with one person owning the cards, gallery and demo from 22 Nov. Three or more: Tier 3. |
| 2 | **Which model key do you have today, and what is the spending cap?** | Without it P0 cannot start. [REVIEW.md](REVIEW.md) estimates $300–1,200 for twelve fully evidenced tasks on a frontier model. | Under about $100: six tasks, a cheaper model for wrong variants, no P4c. A second model family available: P4c becomes worth doing and the "one model marked its own homework" objection weakens. |
| 3 | **Have the interface and the three repositories arrived? What stack?** | Decides N6, whether P9 is mandatory, whether the borrowed Python mutants apply, and what P12 runs on. | Harbor-based: build the export now, as a gate. JavaScript or TypeScript with a database: drop operator mutants, rely on model-written variants, and add a day to P0 for services. |
| 4 | **Which of the three repositories will you pick?** | Demo length and the regression claim both depend on it. | Pick the one with the fastest and broadest existing test suite, not the most interesting domain. |
| 5 | **Who reviews the tasks, and is that person someone other than the builder?** | Decides whether P11 can be called blind. | If only the author: call it "author review", keep the manual-edit log, and expect about one point less. |
| 6 | **What is the policy on hand-fixed tasks?** | The funnel and the word "automatic" depend on it. | Ship unedited tasks only, if the yield allows; the story is much cleaner. If edits are needed, mark each edited task on its card and report the two counts separately. |
| 7 | **What will you run the demo on, and can you borrow an x86-64 machine?** | The development laptop is arm64 with 16 GB. | If not: say on a slide which platform the evidence was produced on. |
| 8 | **Is the goal the top ten or the top three, and can someone travel to New Delhi on 20 Dec?** | Round 1 rewards the video and README; Demo Day rewards live Q&A. | Top ten: everything goes to Round 1 material. Top three: also rehearse the answers in §5 and prepare the truly live path in N2. |
| 9 | **What goes in the public repository?** | I will see all of it. | Publish the limitations, the reuse list and the manual-edit log. Keep the long research files out of the top level, or out altogether. |
| 10 | **Which stand-in repository for the 24 Nov spike, if the supplied ones have not arrived?** | The yield number is only useful if the stand-in resembles the real target. | Choose a small application with business rules and a test suite, in the stack the explainer hinted at (an e-commerce site), not a library. |
