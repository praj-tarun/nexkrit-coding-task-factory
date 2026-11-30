"""Factory configuration loaded from a TOML file (see config/factory.example.toml).

Repository facts (test commands, time-outs) live in the recipes (recipes/*.toml); models are chosen on the
command line.
"""

from __future__ import annotations

import tomllib
from dataclasses import dataclass
from pathlib import Path


@dataclass
class FactoryConfig:
    workspace_dir: Path = Path("workspace")
    output_dir: Path = Path("output")

    @classmethod
    def load(cls, path: str | Path | None) -> "FactoryConfig":
        cfg = cls()
        if path is None:
            return cfg
        for key, value in tomllib.loads(Path(path).read_text()).get("factory", {}).items():
            if hasattr(cfg, key):
                setattr(cfg, key, Path(value) if key.endswith("_dir") else value)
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
