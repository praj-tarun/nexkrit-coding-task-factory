"""Command-line entry point.

    task-factory analyze  <repo> [--ref REF]
    task-factory generate --recipe recipes/<name>.toml --model MODEL [-n N] [--budget USD]
    task-factory harden   <package_dir>... --recipe recipes/<name>.toml --model MODEL   (wrong-version grid)
    task-factory validate <package_dir>... --recipe recipes/<name>.toml   (in containers, per test)
    task-factory env      recipes/<name>.toml [--source PATH] [--runs N]
    task-factory dashboard                          (rebuild DASHBOARD.md, GALLERY.md and every task's CARD.md)
    task-factory demo     [--model MODEL [--record] | --replay] [--recipe recipes/<name>.toml]
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import signal
import sys
import time
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path

from .cards import card_for
from .config import FactoryConfig, load_env_file
from .dashboard import write as write_dashboard
from .generation.pipeline import Factory, GridOptions, Roles, existing_titles, funnel
from .ledger import Budget, BudgetExceeded, Ledger
from .llm.client import ModelError, get_client
from .llm.recording import RecordingClient, ReplayClient
from .packaging.harbor import HarborExportError, export_harbor
from .packaging.writer import read_package, write_evidence
from .repo.analyzer import analyze_repo
from .repo.loader import fetch_repo, fresh_copy
from .sandbox.container import Sandbox, SandboxError
from .sandbox.recipe import load_recipe
from .validation.pertest import baseline, killed_state, stable_and_ever, validate_in_container
from .validation.report import format_report, summarize


def cmd_analyze(args, cfg: FactoryConfig) -> int:
    path, commit = fetch_repo(args.repo, cfg.workspace_dir, args.ref)
    profile = analyze_repo(path, args.repo, commit)
    d = asdict(profile)
    d["path"] = str(profile.path)
    d["source_files"] = f"{len(profile.source_files)} files"
    d["test_files"] = f"{len(profile.test_files)} files"
    print(json.dumps(d, indent=2))
    return 0


def _factory(args, cfg: FactoryConfig, output_dir: Path | None = None):
    """The pieces `generate`, `harden` and `demo` share: spending cap, environment, model roles, grid options.

    With `args.replay` (a recording folder) every role plays back recorded replies; with `args.record` every
    role's live replies are also written there. Only `demo` sets either.
    """
    load_env_file()
    cap = args.budget if args.budget is not None else float(os.environ.get("TASK_FACTORY_BUDGET_USD", 0))
    if cap <= 0:
        raise SystemExit("no spending cap: pass --budget or set TASK_FACTORY_BUDGET_USD in .env")
    budget = Budget(cap, Ledger(Path(args.ledger)))
    recipe = load_recipe(args.recipe)
    sandbox, base, image, _ = _environment(recipe, args.source, cfg)
    record, replay = getattr(args, "record", None), getattr(args, "replay", None)
    recorded = getattr(args, "recorded_models", {})

    def client(role_model: str | None, role: str):
        if replay:
            return ReplayClient(Path(replay) / f"{role}.jsonl", f"{recorded.get(role, 'unknown')} (replay)")
        live = get_client(args.provider, role_model or args.model, effort=args.effort,
                          cache_key=f"task-factory-{recipe.name}-{role}")
        return RecordingClient(live, Path(record) / f"{role}.jsonl") if record else live

    grid = None if args.no_grid else GridOptions(limit=args.grid_limit, model_versions=args.wrong_versions,
                                                 targeted_versions=args.targeted_versions,
                                                 min_caught_rate=args.min_caught_rate)
    roles = Roles(client(args.proposer_model, "proposer"), client(args.implementer_model, "implementer"),
                  client(args.test_model, "tests"), client(args.wrong_model, "wrong") if grid else None)
    factory = Factory(recipe, sandbox, image, base, cfg.workspace_dir, output_dir or cfg.output_dir, roles, budget=budget,
                      repairs=args.repairs, baseline_runs=args.runs, keep=args.keep, grid=grid)
    print(f"spending cap ${cap:.2f}; spent so far ${budget.ledger.spent():.4f}; models {roles.models()}")
    return factory, recipe, budget, cap


def _show(attempt) -> None:
    if attempt.report is not None:
        print(format_report(attempt.report))
    print(f"{'ACCEPTED' if attempt.accepted else 'REJECTED'} {attempt.task_id}: {attempt.reason} -> {attempt.package_dir}")
    for note in attempt.notes:
        print(f"  note: {note}")


def _attempts(items, make, budget: Budget, cap: float) -> list:
    """`make(item, attempts so far)` for each item, each shown as it ends; stops when the money runs out."""
    attempts = []
    for item in items:
        attempt = make(item, attempts)
        attempts.append(attempt)
        _show(attempt)
        if attempt.out_of_budget:
            break
    print(funnel(attempts))
    print(f"spent in total ${budget.ledger.spent():.4f} of ${cap:.2f}")
    return attempts


def cmd_generate(args, cfg: FactoryConfig) -> int:
    """Generate candidates for one repository and check each. Needs a model key and a spending cap."""
    factory, recipe, budget, cap = _factory(args, cfg)

    def one(_, done: list):
        avoid = existing_titles(recipe, cfg.output_dir, Path("examples")) + [a.title for a in done if a.title]
        return factory.generate(list(dict.fromkeys(avoid)))

    return 0 if any(a.accepted for a in _attempts(range(args.n), one, budget, cap)) else 1


def cmd_harden(args, cfg: FactoryConfig) -> int:
    """Run the three-state check and the wrong-version grid on existing packages, strengthening their tests."""
    if args.no_grid:
        raise SystemExit("harden is the grid; it cannot run with --no-grid")
    factory, _, budget, cap = _factory(args, cfg)
    attempts = _attempts(map(Path, args.packages), lambda pkg_dir, _: factory.harden_existing(pkg_dir), budget, cap)
    return 0 if all(a.accepted for a in attempts) else 1


def cmd_demo(args, cfg: FactoryConfig) -> int:
    """One candidate, generated and checked end to end, ending with its evidence card.

    Live by default (needs a model key and a spending cap). `--record` also saves every role's replies;
    `--replay` plays a saved recording back with no key, no network and no cost. The containers run for real
    either way, so the three states and the wrong-version grid are computed again. Packages go to
    `workspace/demo/output`, never to `output/`, so a demo cannot add to the shipped tasks.
    """
    if args.record and args.replay:
        raise SystemExit("choose --record or --replay, not both")
    recipe = load_recipe(args.recipe)
    recording = Path(args.recording or Path("demo") / recipe.name)
    demo = cfg.workspace_dir / "demo"
    out = demo / "output"
    if args.replay:
        meta_path = recording / "meta.json"
        if not meta_path.exists():
            raise SystemExit(f"no recording in {recording}: make one with `task-factory demo --record --model MODEL`")
        meta = json.loads(meta_path.read_text())
        if meta.get("recipe") != recipe.name or meta.get("commit") != recipe.commit:
            raise SystemExit(f"the recording in {recording} was made for {meta.get('recipe')} at "
                             f"{str(meta.get('commit'))[:12]}, not {recipe.name} at {recipe.commit[:12]}")
        args.replay, args.record = str(recording), None
        args.recorded_models = meta.get("models", {})
        args.ledger = str(demo / "ledger.jsonl")  # a replay spends nothing; keep it out of the real ledger
        args.budget = args.budget or 1.0
        args.model = args.model or "replay"
        print(f"replaying {recording}: recorded {meta.get('recorded_at', '?')} with {args.recorded_models}")
    else:
        if not args.model:
            raise SystemExit("a live demo needs --model (or use --replay to play back a recording)")
        args.record = str(recording) if args.record else None

    shutil.rmtree(out, ignore_errors=True)
    factory, recipe, budget, cap = _factory(args, cfg, output_dir=out)
    spent_before, started = budget.ledger.spent(), time.monotonic()
    avoid = existing_titles(recipe, cfg.output_dir, Path("examples"))
    attempt = factory.generate(avoid)
    _show(attempt)
    seconds = time.monotonic() - started
    spent = budget.ledger.spent() - spent_before
    print(f"demo finished in {seconds / 60:.1f} min; model cost ${spent:.4f}")

    if args.record:
        models = {"proposer": args.proposer_model, "implementer": args.implementer_model, "tests": args.test_model,
                  "wrong": args.wrong_model}
        (recording / "meta.json").write_text(json.dumps({
            "recipe": recipe.name, "commit": recipe.commit,
            "models": {role: m or args.model for role, m in models.items()},
            "recorded_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "accepted": attempt.accepted, "task": attempt.title, "reason": attempt.reason,
            "cost_usd": round(spent, 6), "minutes": round(seconds / 60, 1)}, indent=2) + "\n")
        print(f"recording saved in {recording}; play it back with `task-factory demo --replay`")
        if not attempt.accepted:
            print("note: this recording ends in a rejection; record again for a demo that ships a task")

    if attempt.accepted and attempt.package_dir:
        print("\n" + card_for(Path(attempt.package_dir), Path(args.ledger)))
    return 0 if attempt.accepted else 1


def _environment(recipe, source: str | None, cfg: FactoryConfig, rebuild: bool = False):
    """Clone the recipe's repository and make sure its environment image exists."""
    sandbox = Sandbox()
    if not sandbox.available():
        raise SandboxError("docker is not reachable: start Docker or a compatible runtime and try again")
    base, _ = fetch_repo(source or recipe.source, cfg.workspace_dir, recipe.commit)
    work = fresh_copy(base, recipe.commit, cfg.workspace_dir, f"{recipe.name}-env")
    try:
        image, build = sandbox.ensure_image(recipe, work, rebuild)
    finally:
        shutil.rmtree(work, ignore_errors=True)
    return sandbox, base, image, build


def cmd_env(args, cfg: FactoryConfig) -> int:
    recipe = load_recipe(args.recipe)
    sandbox, base, image, build = _environment(recipe, args.source, cfg, args.rebuild)
    print(f"image: {image} ({'built in %.0f s' % build.duration_s if build else 'already built'})")
    stored = baseline(sandbox, recipe, image, base, cfg.workspace_dir, args.runs, args.refresh)
    for i, run in enumerate(stored["runs"], 1):
        print(f"baseline run {i}: {run['duration_s']} s, exit {run['exit_code']}, {run['counts']}")
    stable, ever = stable_and_ever([r["tests"] for r in stored["runs"]])
    print(f"stable passing tests: {len(stable)}; flaky: {len(ever - stable)}")
    for test in sorted(ever - stable):
        print(f"  flaky: {test}")
    return 0


def cmd_dashboard(args, cfg: FactoryConfig) -> int:
    print(f"wrote {write_dashboard(Path('.'), Path(args.out))}")
    return 0


def _earlier_grid(pkg_dir: Path) -> dict | None:
    """The wrong-version grid already on record for this package. A re-check runs the states, not the grid;
    the grid's result still holds, since it ran on the same solution and tests."""
    try:
        return json.loads((pkg_dir / "validation" / "evidence.json").read_text()).get("wrong_versions")
    except (OSError, ValueError):
        return None


def cmd_validate(args, cfg: FactoryConfig) -> int:
    """The three-state check in containers, graded per test. The package's wrong-version grid is kept."""
    recipe = load_recipe(args.recipe)
    sandbox, base, image, _ = _environment(recipe, args.source, cfg)
    reports = []
    for pkg_dir in map(Path, args.packages):
        pkg = read_package(pkg_dir)
        repeated = None
        for tries_left in (1, 0):  # a killed run is repeated once, as in generation
            report = validate_in_container(pkg, recipe, sandbox, image, base, cfg.workspace_dir, args.runs, args.keep)
            killed = killed_state(report)
            if not killed or not tries_left:
                break
            repeated = f"the {killed.name} run was killed or timed out after {killed.duration_s:.0f} s"
            print(f"{pkg_dir.name}: repeating the check, {repeated}")
        if repeated:
            report.environment = {**(report.environment or {}), "check_repeated": repeated}
        report.wrong_versions = _earlier_grid(pkg_dir)
        write_evidence(report, pkg_dir)
        if report.valid:
            try:
                export_harbor(pkg_dir, recipe)
            except HarborExportError as exc:
                print(f"{pkg_dir.name}: no Harbor files: {exc}")
        print(format_report(report))
        reports.append(report)
    print(summarize(reports))
    return 0 if all(r.valid for r in reports) else 1


def cmd_harbor(args, cfg: FactoryConfig) -> int:
    """Add the Harbor 0.25 files to checked packages. No container, no model."""
    recipe = load_recipe(args.recipe)
    failed = 0
    for pkg_dir in map(Path, args.packages):
        try:
            done = export_harbor(pkg_dir, recipe)
            print(f"{pkg_dir.name}: Harbor files written ({done['fail_to_pass']} fail-to-pass, "
                  f"{done['pass_to_pass']} pass-to-pass)")
        except HarborExportError as exc:
            failed += 1
            print(f"{pkg_dir.name}: {exc}")
    return 1 if failed else 0


def _harbor_reward(out: Path) -> float | None:
    """The reward of the one trial under `out`: its verifier's reward.txt, else the trial's result.json."""
    for path in sorted(out.rglob("reward.txt")):
        try:
            return float(path.read_text().strip())
        except ValueError:
            pass
    for path in sorted(out.rglob("result.json")):
        try:
            rewards = ((json.loads(path.read_text()).get("verifier_result") or {}).get("rewards") or {})
        except (OSError, ValueError, AttributeError):
            continue
        if "reward" in rewards:
            return float(rewards["reward"])
    return None


def cmd_harbor_check(args, cfg: FactoryConfig) -> int:
    """The organisers' validation matrix: `harbor run` with the nop agent (reward 0.0 expected) and with the
    oracle agent (1.0 expected), on each package. Needs docker and the harbor command (pip install "harbor==0.25.*")."""
    import subprocess

    if shutil.which("harbor") is None:
        print('task-factory: error: the harbor command is not installed: pip install "harbor==0.25.*" '
              "(it also needs docker)", file=sys.stderr)
        return 2
    expected = {"nop": 0.0, "oracle": 1.0}
    all_ok = True
    for pkg_dir in map(Path, args.packages):
        record: dict = {"checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "runs": {}}
        for agent, want in expected.items():
            out = Path(args.out) / pkg_dir.name / agent
            shutil.rmtree(out, ignore_errors=True)
            out.mkdir(parents=True, exist_ok=True)
            cmd = ["harbor", "run", "-p", str(pkg_dir), "-a", agent, "-k", "1", "-o", str(out), "--no-delete", "-y"]
            started = time.time()
            proc = subprocess.run(cmd, capture_output=True, text=True, timeout=args.timeout)
            reward = _harbor_reward(out)
            ok = reward is not None and abs(reward - want) < 1e-9
            all_ok &= ok
            record["runs"][agent] = {"command": " ".join(cmd), "exit_code": proc.returncode, "reward": reward,
                                     "expected": want, "ok": ok, "seconds": round(time.time() - started, 1),
                                     "log_tail": (proc.stdout + proc.stderr)[-1500:]}
            print(f"{pkg_dir.name}: {agent} reward {reward} (expected {want}) {'ok' if ok else 'MISMATCH'}")
        record["ok"] = all(r["ok"] for r in record["runs"].values())
        (pkg_dir / "validation").mkdir(exist_ok=True)
        (pkg_dir / "validation" / "harbor.json").write_text(json.dumps(record, indent=2) + "\n")
    return 0 if all_ok else 1


def cmd_review(args, cfg: FactoryConfig) -> int:
    """The reviewer panel (review/panel.py) on accepted packages, on a model family other than the generator's."""

    from .review.panel import review_package, review_set

    load_env_file()
    cap = args.budget if args.budget is not None else float(os.environ.get("TASK_FACTORY_BUDGET_USD", 0))
    if cap <= 0:
        raise SystemExit("no spending cap: pass --budget or set TASK_FACTORY_BUDGET_USD in .env")
    budget = Budget(cap, Ledger(Path(args.ledger)))
    client = get_client(args.provider, args.model)
    repo = None
    if args.recipe:
        recipe = load_recipe(args.recipe)
        base, _ = fetch_repo(recipe.source, cfg.workspace_dir, recipe.commit)
        repo = fresh_copy(base, recipe.commit, cfg.workspace_dir, f"{recipe.name}-review")
    agents = Path(args.agents)
    pkgs = [Path(p) for p in args.packages]
    failed = 0
    try:
        for pkg in pkgs:
            # A package that already has a brief is skipped, so a run cut short (a vendor quota, say) can be
            # finished without paying for the briefs it already wrote. --redo reviews it again.
            if (pkg / "review" / "panel.json").exists() and not args.redo:
                print(f"{pkg.name}: already reviewed, skipped (--redo to review again)")
                continue
            try:
                record = review_package(client, pkg, repo, agents, budget=budget)
            except ModelError as e:
                failed += 1
                print(f"{pkg.name}: review failed: {str(e)[:300]}")
                continue
            verdicts = ", ".join(f"{k.removeprefix('task-')}: {r.get('verdict')}" for k, r in record["reviews"].items())
            print(f"{pkg.name}: {verdicts}")
        if len(pkgs) >= 3 and args.set_out:
            record = review_set(client, pkgs, agents, Path(args.set_out), budget=budget)
            print(f"set: {record['review'].get('verdict')} -> {args.set_out}")
    finally:
        if repo is not None:
            shutil.rmtree(repo, ignore_errors=True)
    print(f"spent so far ${budget.ledger.spent():.4f} of ${cap:.2f}")
    return 1 if failed else 0


def main(argv: list[str] | None = None) -> int:
    # A cancelled CI job gets SIGTERM. As SystemExit it unwinds like Ctrl-C does, so a running container and
    # the working copies are removed on the way out.
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))
    p = argparse.ArgumentParser(
        prog="task-factory", formatter_class=argparse.RawDescriptionHelpFormatter,
        description="Coding Task Factory: turns a repository into validated coding tasks (Harbor 0.25 format).",
        epilog="Check the shipped tasks without a model key (needs docker):\n"
               "  task-factory env recipes/click.toml\n"
               "  task-factory validate output/tasks/click-* --recipe recipes/click.toml\n"
               "  task-factory harbor-check output/tasks/click-*      # needs: pip install \"harbor==0.25.*\"\n"
               "harbor writes a package's Harbor files; harbor-check runs Harbor's nop and oracle agents on it.")
    p.add_argument("--config", help="path to factory TOML config")
    sub = p.add_subparsers(dest="command", required=True)

    a = sub.add_parser("analyze", help="inspect a repository")
    a.add_argument("repo", help="a git URL or a local path")
    a.add_argument("--ref", help="branch, tag or commit to inspect")

    def model_options(q, demo: bool = False) -> None:
        if demo:
            q.add_argument("--recipe", default="recipes/flaskr.toml", help="default: the Flask app, about 3 minutes")
        else:
            q.add_argument("--recipe", required=True, help="the target repository's recipe, e.g. recipes/click.toml")
        q.add_argument("--source", help="clone from here instead of the recipe's URL")
        q.add_argument("--provider", default="openai", help="model vendor (default: openai)")
        q.add_argument("--model", required=not demo, help="model for every role unless overridden below")
        q.add_argument("--proposer-model", help="override --model for the proposer")
        q.add_argument("--implementer-model", help="override --model for the implementer")
        q.add_argument("--test-model", help="override --model for the test writer")
        q.add_argument("--wrong-model", help="model that writes wrong versions and judges survivors")
        q.add_argument("--effort", default="low", help="reasoning effort passed to the model")
        q.add_argument("--budget", type=float, help="spending cap in US dollars over the whole ledger")
        q.add_argument("--ledger", default="ledger/ledger.jsonl", help="cost ledger (every model call is priced and logged here)")
        q.add_argument("--repairs", type=int, default=1, help="repair rounds per side")
        q.add_argument("--runs", type=int, default=2, help="baseline runs")
        q.add_argument("--keep", action="store_true", help="keep working copies")
        q.add_argument("--no-grid", action="store_true", help="skip the wrong-version grid")
        q.add_argument("--grid-limit", type=int, default=24, help="mechanical wrong versions per task")
        q.add_argument("--wrong-versions", type=int, default=10, help="model-written wrong versions per task")
        q.add_argument("--targeted-versions", type=int, default=10,
                       help="wrong versions written with sight of the tests, aimed at their gaps")
        q.add_argument("--min-caught-rate", type=float, default=0.8, help="share of wrong versions the tests must catch")

    g = sub.add_parser("generate", help="generate candidate tasks for a repository and check each one")
    model_options(g)
    g.add_argument("-n", type=int, default=1, help="number of candidates to try")

    h = sub.add_parser("harden", help="run the wrong-version grid on existing packages and strengthen their tests")
    h.add_argument("packages", nargs="+", help="task package folders, e.g. output/tasks/click-*")
    model_options(h)

    m = sub.add_parser("demo", help="generate and check one task end to end, live or from a recording")
    model_options(m, demo=True)
    m.add_argument("--record", action="store_true", help="also save every role's replies, for --replay")
    m.add_argument("--replay", action="store_true", help="play a recording back: no key, no network, no cost")
    m.add_argument("--recording", help="recording folder (default: demo/<recipe name>)")

    v = sub.add_parser("validate", help="run the three-state check on packages, in containers, graded per test")
    v.add_argument("packages", nargs="+", help="task package folders, e.g. output/tasks/click-*")
    v.add_argument("--recipe", required=True, help="the target repository's recipe, e.g. recipes/click.toml")
    v.add_argument("--source", help="clone from here instead of the recipe's URL")
    v.add_argument("--runs", type=int, default=2, help="baseline runs")
    v.add_argument("--keep", action="store_true", help="keep per-state working dirs")

    e = sub.add_parser("env", help="build a repository's environment image and record its baseline")
    e.add_argument("recipe", help="recipe file, e.g. recipes/click.toml")
    e.add_argument("--source", help="clone from here instead of the recipe's URL")
    e.add_argument("--runs", type=int, default=2, help="baseline suite runs; unstable tests leave the regression set (default: 2)")
    e.add_argument("--rebuild", action="store_true", help="build the image again")
    e.add_argument("--refresh", action="store_true", help="run the baseline again")

    d = sub.add_parser("dashboard", help="rebuild DASHBOARD.md, GALLERY.md and the evidence cards")
    d.add_argument("--out", default="DASHBOARD.md", help="where to write the dashboard (GALLERY.md and the cards are rebuilt too)")

    hb = sub.add_parser("harbor", help="add the Harbor 0.25 files to checked packages (no container, no model)")
    hb.add_argument("packages", nargs="+", help="task package folders, e.g. output/tasks/click-*")
    hb.add_argument("--recipe", required=True, help="the target repository's recipe, e.g. recipes/click.toml")

    hc = sub.add_parser("harbor-check", help="run `harbor run` with the nop and oracle agents on packages")
    hc.add_argument("packages", nargs="+", help="task package folders, e.g. output/tasks/click-*")
    hc.add_argument("--out", default="workspace/harbor-runs", help="where Harbor writes its trial folders")
    hc.add_argument("--timeout", type=int, default=3600, help="seconds per harbor run")

    rv = sub.add_parser("review", help="the reviewer panel on accepted packages (advisory; another model family)")
    rv.add_argument("packages", nargs="+", help="task package folders, e.g. output/tasks/click-*")
    rv.add_argument("--recipe", help="give the reviewers the repository files at the base commit")
    rv.add_argument("--provider", default="gemini", help="model vendor for the panel (default: gemini)")
    rv.add_argument("--model", default="gemini-3.8-flash", help="panel model (default: gemini-3.8-flash)")
    rv.add_argument("--budget", type=float, help="spending cap in US dollars over the whole ledger")
    rv.add_argument("--ledger", default="ledger/ledger.jsonl", help="cost ledger (every model call is priced and logged here)")
    rv.add_argument("--agents", default=".claude/agents", help="folder of the persona files")
    rv.add_argument("--set-out", help="also review the set for variation and write the brief here")
    rv.add_argument("--redo", action="store_true", help="review packages that already have a brief again")

    args = p.parse_args(argv)
    cfg = FactoryConfig.load(args.config)
    handlers = {"analyze": cmd_analyze, "generate": cmd_generate, "harden": cmd_harden, "validate": cmd_validate,
                "env": cmd_env, "dashboard": cmd_dashboard, "demo": cmd_demo, "harbor": cmd_harbor,
                "harbor-check": cmd_harbor_check, "review": cmd_review}
    # A missing recipe or package is named before anything slower (docker, a model) is tried.
    for label, value in (("recipe", getattr(args, "recipe", None)), *(("package", v) for v in getattr(args, "packages", None) or [])):
        if isinstance(value, str) and value and not Path(value).exists():
            print(f"task-factory: error: {label} not found: {value}", file=sys.stderr)
            return 2
    try:
        return handlers[args.command](args, cfg)
    except (SandboxError, ModelError, BudgetExceeded, FileNotFoundError) as e:
        # One line for a known failure (docker not running, a model refusing, the cap reached, a missing file);
        # TASK_FACTORY_DEBUG=1 shows the whole traceback.
        if os.environ.get("TASK_FACTORY_DEBUG"):
            raise
        print(f"task-factory: error: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
