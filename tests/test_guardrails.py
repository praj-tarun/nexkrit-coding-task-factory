"""Cheap guardrails: instruction leakage, trivial references, and copies without the git history. No docker."""

from __future__ import annotations

import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from task_factory.repo.loader import fresh_copy
from task_factory.validation.guardrails import leaked_lines, package_problems, trivial_change


def diff(path: str, removed: list[str], added: list[str]) -> str:
    body = "\n".join([f"-{line}" for line in removed] + [f"+{line}" for line in added])
    return (f"diff --git a/{path} b/{path}\n--- a/{path}\n+++ b/{path}\n"
            f"@@ -1,{len(removed)} +1,{len(added)} @@\n{body}\n")


SOLUTION = diff("flaskr/blog.py", ["    return render(posts)"], [
    "def body_ok(body):",
    '    """Is the body short enough."""',
    "    if len(body) > BODY_LIMIT:",
    '        flash("Body must be 5000 characters or fewer.")',
    "        return False",
    "    posts = [p for p in posts if term.lower() in p.title.lower()]",
    "    return render(posts)",
])

TICKET = """# Body limit

## Requirements
1. Reject a body over 5000 characters with `Body must be 5000 characters or fewer.`
2. Keep it fast.
3. Keep it simple.

## Interface
- `def body_ok(body):` returns whether the body is short enough.
"""


class LeakageTests(unittest.TestCase):
    def test_a_clean_ticket_leaks_nothing(self):
        # The signature and the exact message are what an Interface section is for.
        self.assertEqual(leaked_lines(TICKET, SOLUTION), [])
        self.assertEqual(package_problems(TICKET, SOLUTION), [])

    def test_lines_of_logic_copied_into_the_ticket_are_found(self):
        leaky = TICKET + "\nDo it like this:\n\n    if len(body) > BODY_LIMIT:\n" \
                         "    posts = [p for p in posts if term.lower()   in p.title.lower()]\n"
        self.assertEqual(leaked_lines(leaky, SOLUTION), [
            "if len(body) > BODY_LIMIT:", "posts = [p for p in posts if term.lower() in p.title.lower()]"])
        self.assertIn("the ticket contains 2 line(s) of the reference word for word", package_problems(leaky, SOLUTION)[0])

    def test_one_shared_line_is_not_enough_to_reject(self):
        one = TICKET + "\n    if len(body) > BODY_LIMIT:\n"
        self.assertEqual(len(leaked_lines(one, SOLUTION)), 1)
        self.assertEqual(package_problems(one, SOLUTION), [])


class TrivialChangeTests(unittest.TestCase):
    def test_a_real_change_is_not_trivial(self):
        self.assertIsNone(trivial_change(SOLUTION))

    def test_comments_and_indentation_only_are_trivial(self):
        only = diff("a.py", ["    x = 1", "# old note"], ["        x = 1", "# new note", ""])
        self.assertEqual(trivial_change(only), "the reference changes only comments, blank lines or indentation")

    def test_lines_that_are_only_strings_count_as_code(self):
        # A query written as string lines: changing it changes the rule.
        sql = diff("a.py", ['    " ORDER BY created DESC"'],
                   ['    " WHERE title LIKE ?"', '    " OR body LIKE ?"', '    " ORDER BY created DESC"', '    " LIMIT 10"'])
        self.assertIsNone(trivial_change(sql))

    def test_too_few_lines_of_code_are_trivial(self):
        small = diff("a.py", ["LIMIT = 10"], ["LIMIT = 20"])
        self.assertEqual(trivial_change(small), "the reference changes only 2 line(s) of code (at least 3 required)")
        self.assertIn("2 line(s) of code", package_problems(TICKET, small)[0])


class HistoryTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        self.base = self.root / "base"
        self.base.mkdir()
        g = lambda *a: subprocess.run(["git", *a], cwd=self.base, check=True, capture_output=True, text=True).stdout.strip()
        g("init", "-q")
        g("config", "user.email", "t@example.com")
        g("config", "user.name", "t")
        self.commits = []
        for n in range(3):
            (self.base / "app.py").write_text(f"VERSION = {n}\n")
            g("add", "-A")
            g("commit", "-qm", f"commit {n}")
            self.commits.append(g("rev-parse", "HEAD"))

    def git(self, work: Path, *args: str) -> str:
        return subprocess.run(["git", *args], cwd=work, capture_output=True, text=True).stdout.strip()

    def test_a_copy_holds_only_its_commit_and_none_after_it(self):
        work = fresh_copy(self.base, self.commits[1], self.root, "copy")
        self.assertEqual(self.git(work, "rev-parse", "HEAD"), self.commits[1])
        self.assertEqual(self.git(work, "rev-list", "--count", "--all"), "1")
        self.assertEqual((work / "app.py").read_text(), "VERSION = 1\n")
        self.assertNotIn("VERSION = 2", self.git(work, "log", "--all", "-p"))
        self.assertEqual(self.git(work, "cat-file", "-t", self.commits[2]), "")  # the later commit is not there
        self.assertEqual(self.git(work, "status", "--short"), "")

    def test_the_full_history_is_still_there_when_asked_for(self):
        work = fresh_copy(self.base, self.commits[1], self.root, "copy", history=True)
        self.assertEqual(self.git(work, "cat-file", "-t", self.commits[2]), "commit")


if __name__ == "__main__":
    unittest.main()
