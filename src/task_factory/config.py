"""Factory configuration loaded from a TOML file (see config/factory.example.toml)."""

from __future__ import annotations

import tomllib
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class FactoryConfig:
    workspace_dir: Path = Path("workspace")
    output_dir: Path = Path("output")
    num_tasks: int = 5
    task_types: list[str] = field(
        default_factory=lambda: ["new_feature", "feature_modification", "bug_fix"]
    )
    test_timeout_s: int = 600
    # Repo overrides: leave empty to let the analyzer auto-detect
    test_command: str | None = None
    # LLM settings (provider-agnostic; wired up in llm/client.py)
    llm_provider: str = "none"
    llm_model: str | None = None

    @classmethod
    def load(cls, path: str | Path | None) -> "FactoryConfig":
        if path is None:
            return cls()
        data = tomllib.loads(Path(path).read_text())
        factory = data.get("factory", {})
        repo = data.get("repo", {})
        llm = data.get("llm", {})
        cfg = cls()
        for key, value in factory.items():
            if hasattr(cfg, key):
                setattr(cfg, key, Path(value) if key.endswith("_dir") else value)
        cfg.test_command = repo.get("test_command") or None
        cfg.llm_provider = llm.get("provider", cfg.llm_provider)
        cfg.llm_model = llm.get("model") or None
        return cfg


def load_env_file(path: str | Path = ".env") -> None:
    """Read KEY=value lines into the environment, without overriding what is already set.

    The file holds secrets (model keys) and machine settings. It is listed in .gitignore.
    """
    import os

    p = Path(path)
    if not p.is_file():
        return
    for line in p.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))
