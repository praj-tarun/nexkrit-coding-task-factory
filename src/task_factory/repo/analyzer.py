"""Detect the repository's language, framework and test command.

Heuristic and intentionally simple for now; extend once we know the 3 target repos.
"""

from __future__ import annotations

import json
from pathlib import Path

from ..models import RepoProfile
from .git import git

SOURCE_EXT = {
    ".py": "python",
    ".js": "javascript",
    ".jsx": "javascript",
    ".ts": "typescript",
    ".tsx": "typescript",
    ".java": "java",
    ".go": "go",
    ".rb": "ruby",
    ".php": "php",
    ".cs": "csharp",
}

TEST_MARKERS = ("test_", "_test.", ".test.", ".spec.", "/tests/", "/test/", "/__tests__/")


def _detect_test_command(repo: Path, language: str) -> tuple[str | None, str | None]:
    """Return (framework, test_command)."""
    pkg = repo / "package.json"
    if pkg.exists():
        scripts = json.loads(pkg.read_text()).get("scripts", {})
        if "test" in scripts:
            return "node", "npm test --silent"
    if (repo / "pom.xml").exists():
        return "maven", "mvn -q test"
    if (repo / "build.gradle").exists() or (repo / "build.gradle.kts").exists():
        return "gradle", "./gradlew test"
    if (repo / "go.mod").exists():
        return "go", "go test ./..."
    if language == "python":
        if any((repo / f).exists() for f in ("pytest.ini", "conftest.py", "pyproject.toml", "setup.cfg", "tox.ini")):
            return "pytest", "python3 -m pytest -q"
        return "unittest", "python3 -m unittest discover -q"
    return None, None


def analyze_repo(path: Path, source: str, commit: str, test_command: str | None = None) -> RepoProfile:
    files = git("ls-files", cwd=path).splitlines()
    counts: dict[str, int] = {}
    source_files, test_files = [], []
    for f in files:
        lang = SOURCE_EXT.get(Path(f).suffix)
        if not lang:
            continue
        is_test = any(m in f"/{f}" for m in TEST_MARKERS)
        (test_files if is_test else source_files).append(f)
        counts[lang] = counts.get(lang, 0) + 1
    language = max(counts, key=counts.get) if counts else "unknown"
    framework, detected_cmd = _detect_test_command(path, language)
    return RepoProfile(
        path=path,
        source=source,
        commit=commit,
        language=language,
        framework=framework,
        test_command=test_command or detected_cmd,
        source_files=source_files,
        test_files=test_files,
    )
