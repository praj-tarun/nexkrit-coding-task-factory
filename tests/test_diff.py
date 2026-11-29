"""The one diff reader (repo/diff.py): files on both sides, hunks read by their counts. No docker."""

from __future__ import annotations

import unittest

from task_factory.repo import diff
from task_factory.validation.guardrails import trivial_change

# A diff without `diff --git` headers whose changed lines look like headers.
TRICKY = """\
--- a/counter.js
+++ b/counter.js
@@ -1,2 +1,3 @@
 let i = 0;
--- a/old.js
+++i;
+++b;
--- a/other.js
+++ b/other.js
@@ -1 +1 @@
-x
+y
"""


class DiffReaderTests(unittest.TestCase):
    def test_lines_that_look_like_headers_are_changed_lines(self):
        self.assertEqual(diff.files(TRICKY), ["counter.js", "other.js"])
        self.assertEqual(diff.changed_lines(TRICKY, "+"), ["++i;", "++b;", "y"])
        self.assertEqual(diff.changed_lines(TRICKY, "-"), ["-- a/old.js", "x"])
        self.assertEqual(diff.size(TRICKY), (["counter.js", "other.js"], 3, 2))
        self.assertEqual([len(h) for h in diff.hunks(TRICKY).values()], [1, 1])

    def test_deleted_file_is_touched_but_not_a_target(self):
        deleted = "diff --git a/a.py b/a.py\ndeleted file mode 100644\n--- a/a.py\n+++ /dev/null\n@@ -1 +0,0 @@\n-x = 1\n"
        self.assertEqual(diff.files(deleted), ["a.py"])
        self.assertEqual(diff.targets(deleted), [])
        self.assertEqual(list(diff.hunks(deleted)), ["a.py"])

    def test_size_label(self):
        small = "--- a/a.py\n+++ b/a.py\n@@ -1 +1 @@\n-a = 1\n+a = 2\n"
        self.assertEqual(diff.size_label(small), "easy")
        self.assertEqual(diff.size_label(small + small.replace("a.py", "b.py")), "medium")

    def test_a_trivial_change_is_measured_on_the_real_changed_lines(self):
        # The old reader dropped "+++i;" as a header and called this a comment-only change.
        self.assertIn("only 1 line(s) of code", trivial_change("--- a/a.js\n+++ b/a.js\n@@ -1 +1,2 @@\n-x;\n+++i;\n+x;\n") or "")


if __name__ == "__main__":
    unittest.main()
