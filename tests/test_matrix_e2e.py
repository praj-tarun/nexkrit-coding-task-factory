"""End-to-end check of the 3-state validation matrix on a tiny throwaway repo.

Builds a git repo with a `cart.py` module, then validates two packages:
  - a good one (solution adds discount support, tests check it) -> VALID
  - a bad one  (tests that pass even without the solution)      -> INVALID
"""

from __future__ import annotations

import shlex
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

from task_factory.models import RepoProfile, TaskPackage, TaskSpec, TaskType
from task_factory.packaging.writer import read_package, write_evidence, write_package
from task_factory.repo.git import diff_working_tree, git
from task_factory.repo.loader import fetch_repo
from task_factory.validation.matrix import validate_package

CART = textwrap.dedent('''
    def total(prices):
        return sum(prices)
''')

CART_WITH_DISCOUNT = textwrap.dedent('''
    def total(prices, discount_pct=0):
        subtotal = sum(prices)
        return round(subtotal * (100 - discount_pct) / 100, 2)
''')

EXISTING_TEST = textwrap.dedent('''
    import unittest
    from cart import total

    class TestTotal(unittest.TestCase):
        def test_sum(self):
            self.assertEqual(total([1, 2, 3]), 6)
''')

FEATURE_TEST = textwrap.dedent('''
    import unittest
    from cart import total

    class TestDiscount(unittest.TestCase):
        def test_discount(self):
            self.assertEqual(total([50, 50], discount_pct=10), 90)
''')

WEAK_TEST = textwrap.dedent('''
    import unittest
    from cart import total

    class TestDiscount(unittest.TestCase):
        def test_discount(self):
            self.assertEqual(total([50, 50]), 100)  # never exercises the feature
''')


PY = shlex.quote(sys.executable)


def sh(*cmd, cwd):
    subprocess.run(cmd, cwd=cwd, check=True, capture_output=True)


class MatrixE2E(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.origin = self.tmp / "toy-shop"
        self.origin.mkdir()
        (self.origin / "cart.py").write_text(CART)
        (self.origin / "test_cart.py").write_text(EXISTING_TEST)
        sh("git", "init", "-q", cwd=self.origin)
        sh("git", "add", ".", cwd=self.origin)
        sh("git", "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "init", cwd=self.origin)
        self.workspace = self.tmp / "workspace"
        self.base, self.commit = fetch_repo(str(self.origin), self.workspace)

    def _diff(self, path: str, content: str) -> str:
        """Produce a unified diff for writing `content` to `path`, then restore the base."""
        target = self.base / path
        existed = target.exists()
        target.write_text(content)
        d = diff_working_tree(self.base, [path])
        git("reset", "-q", cwd=self.base)
        if existed:
            git("checkout", "--", path, cwd=self.base)
        else:
            target.unlink()
        return d

    def _package(self, task_id: str, test_body: str) -> TaskPackage:
        repo = RepoProfile(self.base, str(self.origin), self.commit, "python",
                           "unittest", f"{PY} -m unittest discover -q")
        return TaskPackage(
            spec=TaskSpec(task_id, TaskType.FEATURE_MODIFICATION, "Add discount support",
                          "# Add discount support\n\n`total(prices, discount_pct=0)` ..."),
            repo=repo,
            solution_diff=self._diff("cart.py", CART_WITH_DISCOUNT),
            tests_diff=self._diff("test_discount.py", test_body),
            test_command=f"{PY} -m unittest -q test_discount",
            regression_command=f"{PY} -m unittest discover -q",
        )

    def test_good_package_is_valid_and_roundtrips(self):
        pkg = self._package("toy-discount-001", FEATURE_TEST)
        out = write_package(pkg, self.tmp / "output")
        loaded = read_package(out, self.base)
        report = validate_package(loaded, self.base, self.workspace, timeout=60)
        write_evidence(report, out)
        self.assertTrue(report.valid, [ (s.name, s.actual, s.log_tail) for s in report.states])
        self.assertTrue((out / "validation" / "evidence.json").exists())

    def test_weak_tests_are_rejected(self):
        pkg = self._package("toy-discount-weak", WEAK_TEST)
        report = validate_package(pkg, self.base, self.workspace, timeout=60)
        self.assertFalse(report.valid)
        removed = next(s for s in report.states if s.name == "feature_removed")
        self.assertFalse(removed.ok)  # tests passed without the feature -> caught


if __name__ == "__main__":
    unittest.main()
