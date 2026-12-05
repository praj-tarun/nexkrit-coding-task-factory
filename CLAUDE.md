# CLAUDE.md

Coding Task Factory: Innodata AI Hackathon, Track 1 (team NEXKRIT: Tarun Prajapati, leader, and Shubham Jain). A repo-agnostic pipeline that turns a
real repository into validated coding tasks (instruction + reference solution + tests + evidence) for evaluating
AI coding systems. Deadline **6 Dec 2026** (submission planned 5 Dec; code freeze was 3 Dec).

## Where progress is tracked

- [DASHBOARD.md](DASHBOARD.md): numbers, roadmap, owner to-dos, open problems. **Generated: never edit by hand.**
  Rebuild with `task-factory dashboard` (reads `output/`, `ledger/ledger.jsonl`, `docs/roadmap.toml`).
- [docs/roadmap.toml](docs/roadmap.toml): the plan as data (milestone `state`: done / in_progress / todo / blocked).
  Change milestone state here, then rebuild the dashboard.
- [docs/STATUS.md](docs/STATUS.md): hand-written detail: owner items (§4), build order, known gaps (§5), results (§6).
- [docs/DECISIONS.md](docs/DECISIONS.md): numbered decision log. Add new decisions here rather than rewriting old ones.
- [GALLERY.md](GALLERY.md) and each `output/tasks/<id>/CARD.md`: generated, like the dashboard.

## Commands

```bash
pip install -e ".[dev]"
PYTHONPATH=src python -m unittest discover -s tests -v   # own tests; container tests skip without docker/images
task-factory env recipes/flaskr.toml                      # build env image + record baseline (needs docker)
task-factory validate <package_dir> --recipe recipes/<name>.toml   # three-state check, no model key needed
task-factory generate --recipe recipes/<name>.toml --model gpt-6.1-terra -n 1   # costs money (see budget)
task-factory harden output/tasks/<id> --recipe recipes/<name>.toml --model gpt-6.1-terra
task-factory demo --replay                                # recorded demo; no key, no model cost
task-factory dashboard                                    # rebuild DASHBOARD.md, GALLERY.md, cards
```

On this Windows machine `python3` / `python` may not be on PATH in Git Bash; use the venv's interpreter.
Long runs go through GitHub Actions: **Task factory** workflow (`.github/workflows/factory.yml`), which commits
`output/` and the ledger back. Pull afterwards.

## Layout

- `src/task_factory/`: `cli.py` (entry point), `generation/pipeline.py` (proposer → implementer → test writer,
  repair rounds; `PROPOSER` prompt drives variation), `generation/hardening.py` (wrong-version grid,
  gap hunter, strengthening), `validation/` (per-test three-state check `pertest.py`, `wrong_versions.py`,
  `stub.py`, `guardrails.py`), `sandbox/` (recipes + docker runner), `llm/` (client interface, OpenAI adapter,
  record/replay, `prices.py`), `agents/` (agent loop and role tools), `ledger.py` (cost log and hard cap),
  `dashboard.py`, `cards.py`, `packaging/`, `repo/` (hardened git, diff parsing).
- `recipes/*.toml`: one per target repo (django-oscar, spring-petclinic, express, flaskr). All repo-specific facts
  live here, never in code.
- `output/tasks/` accepted packages, `output/rejected/` rejected ones with `rejection.json`. Only click (the
  submission repository) belongs here; earlier-stack packages are in `examples/earlier-stacks/`.
- `demo/flaskr/`: recorded model replies for `demo --replay`. `examples/handwritten/`: hand-written checker fixture,
  not generator output.
- `.claude/agents/`: reviewer personas (task-* panel, benchmark auditor, hackathon-judge, principal-investigator).
- `graphify-out/`: generated knowledge graph of the repo (`GRAPH_REPORT.md`); refresh with `graphify update .`.

## Rules that matter

- **Stdlib only** (`dependencies = []`); tests use `unittest`. Don't add packages without asking.
- **No manual edits to generated tasks** (decision 21). A task that fails review is dropped or regenerated.
  Reviewer findings go into role prompts, never into a task's files.
- **Spending cap**: `TASK_FACTORY_BUDGET_USD` (currently $5.00, decision 25; about $3.88 spent as of 5 Dec), enforced in code across
  the whole ledger. Don't run `generate`/`harden`/live `demo` without the owner's go-ahead.
- **Secrets** live in `.env` (gitignored; see `.env.example`). Never commit them.
- **Validation is the source of truth**: acceptance = three states hold (pass with reference, fail without feature,
  no regression) **and** tests catch ≥ 80% of wrong versions, overall and per kind. Don't weaken guardrails to get a task
  through. Every guardrail change needs a test.
- Containers run with no network; working copies hold only the base commit; `.git` is read-only inside containers.
  Keep these properties.
- Writing style in docs: plain British English, dates as "21 Nov", honest about limits (the principal-investigator
  agent checks claims before anything is published).
- Repository is private; it must be made public for submission (owner decides when).
