"""Command-line entry point.

    task-factory analyze  <repo> [--ref REF]
    task-factory generate --recipe recipes/<name>.toml --model MODEL [-n N] [--budget USD]
    task-factory validate <package_dir>... --repo <repo>
    task-factory validate <package_dir>... --recipe recipes/<name>.toml   (in containers, per test)
    task-factory env      recipes/<name>.toml [--source PATH] [--runs N]
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from dataclasses import asdict
from pathlib import Path

from .config import FactoryConfig, load_env_file
from .generation.pipeline import Factory, Roles, existing_titles, funnel
from .ledger import Budget, Ledger
from .llm.client import get_client
from .packaging.writer import read_package, write_evidence, write_package
from .repo.analyzer import analyze_repo
from .repo.loader import fetch_repo, fresh_copy
from .sandbox.container import Sandbox, SandboxError
from .sandbox.recipe import load_recipe
from .validation.matrix import validate_package
from .validation.pertest import baseline, validate_in_container
from .validation.report import format_report, summarize


def _load_repo(source: str, ref: str | None, cfg: FactoryConfig):
    path, commit = fetch_repo(source, cfg.workspace_dir, ref)
    return analyze_repo(path, source, commit, cfg.test_command)


def cmd_analyze(args, cfg: FactoryConfig) -> int:
    profile = _load_repo(args.repo, args.ref, cfg)
    d = asdict(profile)
    d["path"] = str(profile.path)
    d["source_files"] = f"{len(profile.source_files)} files"
    d["test_files"] = f"{len(profile.test_files)} files"
    print(json.dumps(d, indent=2))
    return 0


def cmd_generate(args, cfg: FactoryConfig) -> int:
    """Generate candidates for one repository and check each. Needs a model key and a spending cap."""
    import os

    load_env_file()
    cap = args.budget if args.budget is not None else float(os.environ.get("TASK_FACTORY_BUDGET_USD", 0))
    if cap <= 0:
        raise SystemExit("no spending cap: pass --budget or set TASK_FACTORY_BUDGET_USD in .env")
    budget = Budget(cap, Ledger(Path(args.ledger)))
    recipe = load_recipe(args.recipe)
    sandbox, base, image, _ = _environment(recipe, args.source, cfg)

    def client(role_model: str | None, role: str):
        return get_client(args.provider, role_model or args.model, effort=args.effort,
                          cache_key=f"task-factory-{recipe.name}-{role}")

    roles = Roles(client(args.proposer_model, "proposer"), client(args.implementer_model, "implementer"),
                  client(args.test_model, "tests"))
    factory = Factory(recipe, sandbox, image, base, cfg.workspace_dir, cfg.output_dir, roles, budget=budget,
                      repairs=args.repairs, baseline_runs=args.runs, keep=args.keep)
    print(f"spending cap ${cap:.2f}; spent so far ${budget.ledger.spent():.4f}; models {roles.models()}")
    attempts = []
    for _ in range(args.n):
        avoid = existing_titles(recipe, cfg.output_dir, Path("examples")) + [a.title for a in attempts if a.title]
        attempt = factory.generate(list(dict.fromkeys(avoid)))
        attempts.append(attempt)
        if attempt.report is not None:
            print(format_report(attempt.report))
        print(f"{'ACCEPTED' if attempt.accepted else 'REJECTED'} {attempt.task_id}: {attempt.reason} -> {attempt.package_dir}")
        for note in attempt.notes:
            print(f"  note: {note}")
        if attempt.out_of_budget:
            break
    print(funnel(attempts))
    print(f"spent in total ${budget.ledger.spent():.4f} of ${cap:.2f}")
    return 0 if any(a.accepted for a in attempts) else 1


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
    passed = [{t for t, o in r["tests"].items() if o == "passed"} for r in stored["runs"]]
    stable, ever = set.intersection(*passed), set.union(*passed)
    print(f"stable passing tests: {len(stable)}; flaky: {len(ever - stable)}")
    for test in sorted(ever - stable):
        print(f"  flaky: {test}")
    return 0


def cmd_validate(args, cfg: FactoryConfig) -> int:
    if args.recipe:
        return _validate_in_containers(args, cfg)
    if not args.repo:
        raise SystemExit("validate needs --repo or --recipe")
    reports = []
    for pkg_dir in map(Path, args.packages):
        pkg = read_package(pkg_dir)
        base, commit = fetch_repo(args.repo, cfg.workspace_dir, pkg.repo.commit)
        profile = analyze_repo(base, args.repo, commit, cfg.test_command)
        pkg.repo.test_command = profile.test_command
        report = validate_package(pkg, base, cfg.workspace_dir, cfg.test_timeout_s, args.keep)
        write_evidence(report, pkg_dir)
        print(format_report(report))
        reports.append(report)
    print(summarize(reports))
    return 0 if all(r.valid for r in reports) else 1


def _validate_in_containers(args, cfg: FactoryConfig) -> int:
    recipe = load_recipe(args.recipe)
    sandbox, base, image, _ = _environment(recipe, args.source, cfg)
    reports = []
    for pkg_dir in map(Path, args.packages):
        pkg = read_package(pkg_dir)
        report = validate_in_container(pkg, recipe, sandbox, image, base, cfg.workspace_dir, args.runs, args.keep)
        write_evidence(report, pkg_dir)
        print(format_report(report))
        reports.append(report)
    print(summarize(reports))
    return 0 if all(r.valid for r in reports) else 1


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="task-factory", description="Coding Task Factory")
    p.add_argument("--config", help="path to factory TOML config")
    sub = p.add_subparsers(dest="command", required=True)

    a = sub.add_parser("analyze", help="inspect a repository")
    a.add_argument("repo")
    a.add_argument("--ref")

    g = sub.add_parser("generate", help="generate candidate tasks for a repository and check each one")
    g.add_argument("--recipe", required=True)
    g.add_argument("--source", help="clone from here instead of the recipe's URL")
    g.add_argument("--provider", default="openai")
    g.add_argument("--model", required=True, help="model for every role unless overridden below")
    g.add_argument("--proposer-model")
    g.add_argument("--implementer-model")
    g.add_argument("--test-model")
    g.add_argument("--effort", default="low", help="reasoning effort passed to the model")
    g.add_argument("-n", type=int, default=1, help="number of candidates to try")
    g.add_argument("--budget", type=float, help="spending cap in US dollars over the whole ledger")
    g.add_argument("--ledger", default="ledger/ledger.jsonl")
    g.add_argument("--repairs", type=int, default=1, help="repair rounds for the implementer")
    g.add_argument("--runs", type=int, default=2, help="baseline runs")
    g.add_argument("--keep", action="store_true", help="keep working copies")

    v = sub.add_parser("validate", help="run the 3-state validation matrix on packages")
    v.add_argument("packages", nargs="+")
    v.add_argument("--repo", help="run on this machine, graded by exit code")
    v.add_argument("--recipe", help="run in containers, graded per test")
    v.add_argument("--source", help="with --recipe: clone from here instead of the recipe's URL")
    v.add_argument("--runs", type=int, default=2, help="with --recipe: baseline runs")
    v.add_argument("--keep", action="store_true", help="keep per-state working dirs")

    e = sub.add_parser("env", help="build a repository's environment image and record its baseline")
    e.add_argument("recipe")
    e.add_argument("--source", help="clone from here instead of the recipe's URL")
    e.add_argument("--runs", type=int, default=2)
    e.add_argument("--rebuild", action="store_true", help="build the image again")
    e.add_argument("--refresh", action="store_true", help="run the baseline again")

    args = p.parse_args(argv)
    cfg = FactoryConfig.load(args.config)
    handlers = {"analyze": cmd_analyze, "generate": cmd_generate, "validate": cmd_validate, "env": cmd_env}
    return handlers[args.command](args, cfg)


if __name__ == "__main__":
    sys.exit(main())
