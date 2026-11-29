"""The stub control: a version of the reference that defines every new name and does nothing. No docker."""

from __future__ import annotations

import ast
import unittest

from task_factory.results.junit import TestOutcome as O
from task_factory.validation.pertest import grade
from task_factory.validation.stub import python_stub, stub_files

BEFORE = '''import re


class Post:
    def title(self):
        return self._t

    def body(self):
        return self._b


def search(q):
    rows = db()
    return rows
'''

AFTER = '''import re
LIMIT = 5000


class Post:
    def title(self):
        return self._t.strip()

    def body(self):
        return self._b

    def body_ok(self, body):
        """Is it short enough."""
        if len(body) > LIMIT:
            return False
        return True

    @property
    def short(self):
        return len(self._b) < 10


def search(q, limit=10):
    rows = db()
    if q:
        rows = [r for r in rows if q in r]
    return rows[:limit]


def double(x): return x * 2


async def fetch(url):
    return await get(url)


class Search:
    """A new class: its statements stay, its methods are emptied."""
    fields = ("title", "body")

    def run(self, q):
        return [f for f in self.fields if q in f]

    class Meta:
        def label(self):
            return "search"
'''


def function_bodies(text: str) -> dict[str, str]:
    out = {}

    def walk(nodes, prefix):
        for n in nodes:
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                out[prefix + n.name] = "\n".join(ast.unparse(s) for s in n.body)
            elif isinstance(n, ast.ClassDef):
                walk(n.body, prefix + n.name + ".")

    walk(ast.parse(text).body, "")
    return out


class PythonStubTests(unittest.TestCase):
    def setUp(self):
        self.stub = python_stub(BEFORE, AFTER)
        self.bodies = function_bodies(self.stub)

    def test_new_functions_and_methods_are_emptied(self):
        for name in ("Post.body_ok", "Post.short", "double", "fetch", "Search.run", "Search.Meta.label"):
            self.assertEqual(self.bodies[name], "return None", name)

    def test_changed_functions_get_their_base_body_back_and_keep_the_new_signature(self):
        self.assertEqual(self.bodies["Post.title"], "return self._t")
        self.assertEqual(self.bodies["search"], "rows = db()\nreturn rows")
        self.assertIn("def search(q, limit=10):", self.stub)

    def test_everything_else_stays_as_the_reference_wrote_it(self):
        self.assertEqual(self.bodies["Post.body"], "return self._b")
        for kept in ("LIMIT = 5000", "@property", 'fields = ("title", "body")', "class Meta:"):
            self.assertIn(kept, self.stub)

    def test_a_new_file_is_all_stubs(self):
        bodies = function_bodies(python_stub(None, AFTER))
        self.assertEqual(set(bodies.values()), {"return None"})

    def test_text_that_does_not_parse_gives_no_stub(self):
        self.assertIsNone(python_stub(BEFORE, "def broken(:\n"))

    def test_non_ascii_text_before_a_body_does_not_shift_it(self):
        stub = python_stub("", 'def greet():\n    s = "héllo wörld"; return s\n')
        self.assertEqual(function_bodies(stub)["greet"], "return None")

    def test_an_unchanged_file_comes_back_unchanged(self):
        self.assertEqual(python_stub(BEFORE, BEFORE), BEFORE)


class StubFilesTests(unittest.TestCase):
    def test_python_files_are_stubbed_and_others_keep_the_reference(self):
        files, why = stub_files({"app.py": BEFORE, "t.html": "<p>"}, {"app.py": AFTER, "t.html": "<p>{{ n }}"})
        self.assertEqual(why, "")
        self.assertEqual(files["t.html"], "<p>{{ n }}")
        self.assertEqual(function_bodies(files["app.py"])["double"], "return None")

    def test_no_python_file_means_no_stub(self):
        files, why = stub_files({"A.java": "x"}, {"A.java": "y"})
        self.assertEqual(files, {})
        self.assertIn("only built for Python", why)


BASE = {"old::a": O.PASSED}


class StubAndRerunGradingTests(unittest.TestCase):
    def test_a_test_that_passes_against_the_stub_is_not_fail_to_pass(self):
        ref_new = {"new::exists": O.PASSED, "new::behaves": O.PASSED}
        removed = {"new::exists": O.FAILED, "new::behaves": O.FAILED}
        g = grade([BASE], {**BASE, **ref_new}, ref_new, removed,
                  stub_new={"new::exists": O.PASSED, "new::behaves": O.FAILED})
        self.assertEqual(g.fail_to_pass, ["new::behaves"])
        self.assertEqual(g.passes_against_stub, ["new::exists"])
        self.assertEqual(g.fail_kinds, {"failed": 1})
        self.assertTrue(g.ok)
        self.assertIn("1 new test(s) pass against a stub", g.warnings[0])

    def test_tests_that_only_check_the_names_exist_reject_the_task(self):
        ref_new = {"new::exists": O.PASSED}
        g = grade([BASE], {**BASE, **ref_new}, ref_new, {"new::exists": O.ERROR}, stub_new={"new::exists": O.PASSED})
        self.assertFalse(g.ok)
        self.assertIn("passes against a stub", g.problems[0])

    def test_the_stub_check_replaces_the_old_warning(self):
        ref_new = {"new::x": O.PASSED}
        without_stub = grade([BASE], {**BASE, **ref_new}, ref_new, {"new::x": O.ERROR})
        with_stub = grade([BASE], {**BASE, **ref_new}, ref_new, {"new::x": O.ERROR}, stub_new={"new::x": O.ERROR})
        self.assertIn("needs the stub check", without_stub.warnings[0])
        self.assertIsNone(without_stub.passes_against_stub)
        self.assertEqual(with_stub.warnings, [])

    def test_a_test_must_fail_in_every_run_without_the_feature(self):
        ref_new = {"new::steady": O.PASSED, "new::unstable": O.PASSED}
        first = {"new::steady": O.FAILED, "new::unstable": O.FAILED}
        later = [{"new::steady": O.FAILED, "new::unstable": O.PASSED}, dict(first)]
        g = grade([BASE], {**BASE, **ref_new}, ref_new, first, removed_reruns=later)
        self.assertEqual(g.fail_to_pass, ["new::steady"])
        self.assertEqual(g.new_flaky_without_feature, ["new::unstable"])
        self.assertEqual(g.removed_runs, 3)
        self.assertTrue(g.ok)
        self.assertIn("passed in some runs without the feature", g.warnings[0])

    def test_a_test_that_passes_every_time_without_the_feature_is_still_a_guard_test(self):
        ref_new = {"new::x": O.PASSED, "new::guard": O.PASSED}
        first = {"new::x": O.FAILED, "new::guard": O.PASSED}
        g = grade([BASE], {**BASE, **ref_new}, ref_new, first, removed_reruns=[dict(first)])
        self.assertEqual(g.new_passing_without_feature, ["new::guard"])
        self.assertEqual(g.new_flaky_without_feature, [])


if __name__ == "__main__":
    unittest.main()
