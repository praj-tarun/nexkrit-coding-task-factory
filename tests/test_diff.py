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

    def test_sections_without_minus_plus_lines_take_their_paths_from_the_header(self):
        added = "diff --git a/empty.py b/empty.py\nnew file mode 100644\nindex 0000000..e69de29\n"
        deleted = "diff --git a/conftest.py b/conftest.py\ndeleted file mode 100644\nindex e69de29..0000000\n"
        mode = "diff --git a/run.sh b/run.sh\nold mode 100644\nnew mode 100755\n"
        binary = "diff --git a/logo.png b/logo.png\nindex 1111111..2222222 100644\nBinary files a/logo.png and b/logo.png differ\n"
        self.assertEqual((diff.files(added), diff.targets(added)), (["empty.py"], ["empty.py"]))
        self.assertEqual((diff.files(deleted), diff.targets(deleted)), (["conftest.py"], []))
        self.assertEqual((diff.files(mode), diff.targets(mode)), (["run.sh"], ["run.sh"]))
        self.assertEqual(diff.files(binary), ["logo.png"])
        both = added + deleted + mode + binary
        self.assertEqual(diff.files(both), ["conftest.py", "empty.py", "logo.png", "run.sh"])
        spaced = "diff --git a/my file.py b/my file.py\nnew file mode 100644\nindex 0000000..e69de29\n"
        self.assertEqual(diff.files(spaced), ["my file.py"])

    def test_quoted_paths_are_unquoted(self):
        quoted = ('diff --git "a/t\\303\\251st.py" "b/t\\303\\251st.py"\nindex 1..2 100644\n'
                  '--- "a/t\\303\\251st.py"\n+++ "b/t\\303\\251st.py"\n@@ -1 +1 @@\n-a\n+b\n')
        self.assertEqual(diff.files(quoted), ["tést.py"])
        empty = 'diff --git "a/t\\303\\251st.py" "b/t\\303\\251st.py"\nnew file mode 100644\nindex 0..e69de29\n'
        self.assertEqual(diff.targets(empty), ["tést.py"])
        tab = 'diff --git "a/x\\ty.py" "b/x\\ty.py"\ndeleted file mode 100644\nindex e69de29..0\n'
        self.assertEqual((diff.files(tab), diff.targets(tab)), (["x\ty.py"], []))

    def test_a_form_feed_inside_a_changed_line_does_not_split_it(self):
        text = "--- a/a.py\n+++ b/a.py\n@@ -1 +1,2 @@\n-x = 1\n+x = 2\f# page\n+y z\n"
        self.assertEqual(diff.changed_lines(text, "+"), ["x = 2\f# page", "y z"])
        self.assertEqual(diff.changed_lines(text, "-"), ["x = 1"])

    def test_size_label(self):
        small = "--- a/a.py\n+++ b/a.py\n@@ -1 +1 @@\n-a = 1\n+a = 2\n"
        self.assertEqual(diff.size_label(small), "easy")
        self.assertEqual(diff.size_label(small + small.replace("a.py", "b.py")), "medium")

    def test_a_trivial_change_is_measured_on_the_real_changed_lines(self):
        # The old reader dropped "+++i;" as a header and called this a comment-only change.
        self.assertIn("only 1 line(s) of code", trivial_change("--- a/a.js\n+++ b/a.js\n@@ -1 +1,2 @@\n-x;\n+++i;\n+x;\n") or "")


if __name__ == "__main__":
    unittest.main()
