"""A recipe says how to build and test one repository inside a container.

Recipes are data (TOML files in `recipes/`), so adding a repository does not need new code.
"""

from __future__ import annotations

import fnmatch
import hashlib
import shlex
import tomllib
from dataclasses import dataclass, field
from pathlib import Path


# Files that configure or extend the test runner, per target style. In these patterns * also matches "/".
RUNNER_FILES = {
    "paths": ("conftest.py", "*/conftest.py", "pytest.ini", "*/pytest.ini", "tox.ini", "*/tox.ini", "setup.cfg",
              "*/setup.cfg", "pyproject.toml", "*/pyproject.toml", "sitecustomize.py", "*/sitecustomize.py",
              "usercustomize.py", "*/usercustomize.py", "*.pth"),
    "node": ("package.json", "*/package.json", "package-lock.json", ".mocharc*", "*/.mocharc*", "jest.config.*",
             "vitest.config.*", "node_modules", "node_modules/*", ".npmrc"),
    "maven": ("pom.xml", "*/pom.xml", ".mvn/*", "mvnw", "mvnw.cmd", "src/test/resources/*"),
}


@dataclass(frozen=True)
class Recipe:
    name: str
    source: str  # git URL or local path
    commit: str  # base commit the environment is built for
    image: str  # public base image
    setup: tuple[str, ...]  # run once, with network access, in /repo
    test_command: str  # runs the whole suite and writes JUnit XML
    targeted_command: str  # same, limited to "{targets}"
    junit: tuple[str, ...]  # report locations, as globs relative to the repository root
    target_style: str = "paths"  # how tests are selected: "paths" (pytest), "node" (file paths too) or "maven"
    env: dict[str, str] = field(default_factory=dict)
    java_truststore: bool = False  # image has a JDK that needs the extra root certificate
    # Output that marks a compile failure. Compiled test suites write no report when the new tests
    # do not build; only then is a missing report in the tests-only state a failure and not an error.
    build_failure_pattern: str | None = None
    timeout_s: int = 1800
    # Where tests live, as patterns in which * also matches "/". A solution diff may not touch these
    # files and a tests diff may touch nothing else. Empty means the rule is not checked.
    test_paths: tuple[str, ...] = ()
    # Files that steer the test runner, on top of the built-in list for the target style. A reference
    # solution may not change them: a conftest.py hook or a runner option could make any test pass.
    protected_paths: tuple[str, ...] = ()
    # File-name patterns of runnable test files, on top of the built-in ones for the target style.
    test_file_patterns: tuple[str, ...] = ()
    focus: str = ""  # the part of the repository new features should change
    hints: str = ""  # facts about this repository given to the generation roles
    license: str = ""  # the repository's licence, recorded in each task package

    def is_test_path(self, path: str) -> bool:
        return any(fnmatch.fnmatch(path, pattern) for pattern in self.test_paths)

    def is_runnable_test(self, path: str) -> bool:
        """Can the test runner be pointed at this file? (A helper or a data file in a test folder cannot.)"""
        name, stem = Path(path).name, Path(path).stem
        if any(fnmatch.fnmatchcase(name, pattern) or fnmatch.fnmatchcase(path, pattern)
               for pattern in self.test_file_patterns):
            return True
        if self.target_style == "maven":
            return name.endswith(".java") and (stem.endswith(("Test", "Tests", "IT")) or stem.startswith("Test"))
        return name.endswith(".py") and (name.startswith("test_") or name.endswith("_test.py"))

    @property
    def protected(self) -> tuple[str, ...]:
        return (*RUNNER_FILES.get(self.target_style, ()), *self.protected_paths)

    def is_protected(self, path: str) -> bool:
        """Case is ignored: on a case-insensitive disk `Conftest.py` is the same file."""
        return any(fnmatch.fnmatchcase(path.lower(), pattern.lower()) for pattern in self.protected)

    def __post_init__(self) -> None:
        if "{targets}" not in self.targeted_command:
            raise ValueError(f"recipe {self.name}: targeted_command needs a {{targets}} placeholder")
        if self.target_style not in ("paths", "maven", "node"):
            raise ValueError(f"recipe {self.name}: unknown target_style {self.target_style!r}")
        if not self.junit:
            raise ValueError(f"recipe {self.name}: at least one junit location is required")

    @property
    def image_tag(self) -> str:
        """Name of the built environment image. Changes when anything it depends on changes."""
        blob = "\n".join([self.image, *self.setup, *(f"{k}={v}" for k, v in sorted(self.env.items()))])
        digest = hashlib.sha256(blob.encode()).hexdigest()[:8]
        return f"tf-env-{self.name}:{self.commit[:12]}-{digest}"

    def targeted(self, test_files: list[str]) -> str:
        """The command that runs only the given test files."""
        if not test_files:
            raise ValueError("no test files to target")
        if self.target_style == "maven":
            classes = ",".join(sorted({Path(f).stem for f in test_files}))
            targets = f"-Dtest={shlex.quote(classes)} -Dsurefire.failIfNoSpecifiedTests=false"
        else:
            targets = " ".join(shlex.quote(f) for f in sorted(set(test_files)))
        return self.targeted_command.replace("{targets}", targets)


def load_recipe(path: str | Path) -> Recipe:
    data = tomllib.loads(Path(path).read_text())
    try:
        return Recipe(
            name=data["name"],
            source=data["source"],
            commit=data["commit"],
            image=data["image"],
            setup=tuple(data.get("setup", [])),
            test_command=data["test_command"],
            targeted_command=data["targeted_command"],
            junit=tuple(data["junit"]),
            target_style=data.get("target_style", "paths"),
            env={k: str(v) for k, v in data.get("env", {}).items()},
            java_truststore=bool(data.get("java_truststore", False)),
            build_failure_pattern=data.get("build_failure_pattern"),
            timeout_s=int(data.get("timeout_s", 1800)),
            test_paths=tuple(data.get("test_paths", [])),
            protected_paths=tuple(data.get("protected_paths", [])),
            test_file_patterns=tuple(data.get("test_file_patterns", [])),
            focus=data.get("focus", ""),
            hints=data.get("hints", "").strip(),
            license=data.get("license", ""),
        )
    except KeyError as exc:
        raise ValueError(f"{path}: missing recipe field {exc}") from exc
