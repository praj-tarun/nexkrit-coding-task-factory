"""The progress page is built only from files: task folders, the ledger and the roadmap."""

from __future__ import annotations

import json
import tempfile
import unittest
from datetime import date
from pathlib import Path

from task_factory.dashboard import build, write

ROOT = Path(__file__).resolve().parent.parent


class DashboardTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        for path, text in {
            "recipes/shop.toml": 'name = "shop"\nstack = "Python, pytest"\nrole = "main"\n',
            "recipes/blog.toml": 'name = "blog"\nstack = "JavaScript, mocha"\nrole = "second stack"\n',
            "docs/roadmap.toml": '[project]\nname = "Factory"\ndeadline = "2026-12-06"\nbudget_usd = 2.0\ntarget_tasks = 8\n'
                                 '[[milestone]]\ndue = "21 Nov"\nname = "Checker"\nstate = "done"\n'
                                 '[[milestone]]\ndue = "28 Nov"\nname = "Eight tasks"\nstate = "in_progress"\nnote = "three so far"\n'
                                 '[[owner_item]]\nitem = "Team leader name"\ndue = "4 Dec"\nstate = "open"\n'
                                 '[[owner_item]]\nitem = "Model key"\nstate = "done"\n'
                                 '[[problem]]\ntext = "The suite sometimes hangs."\n',
            "output/tasks/blog-search/task.toml": '[task]\nid = "blog-search"\ntitle = "Search | posts"\n',
            "output/tasks/blog-search/generation.json": json.dumps({"cost_usd": 0.08, "models": {"proposer": "m1"}}),
            "output/tasks/blog-search/hardening.json": json.dumps({"cost_usd": 0.05}),
            "output/tasks/blog-search/validation/evidence.json": json.dumps({
                "valid": True, "grading": {"fail_to_pass": ["a", "b"], "pass_to_pass": 40},
                "wrong_versions": {"caught": 22, "survived": 1, "discarded": 2, "survivors_judged_unobservable": 0,
                                   "strengthening_rounds": 1, "by_kind": {"targeted": {"caught": 10, "survived": 0}},
                                   "before_strengthening": {"by_kind": {"targeted": {"caught": 0, "survived": 10}}}}}),
            "output/rejected/shop-vouchers/rejection.json": json.dumps({
                "title": "Voucher limits", "stage": "wrong_versions", "cost_usd": 0.1,
                "reason": "the tests let 10 of 37 wrong versions through"}),
            "ledger/ledger.jsonl": "\n".join(json.dumps(e) for e in [
                {"kind": "model_call", "task_id": "a", "model": "m1", "cost_usd": 0.4},
                {"kind": "model_failure", "task_id": "a", "model": "m2", "cost_usd": 0.1},
                {"kind": "container_run", "task_id": "a", "seconds": 1800}]) + "\n",
        }.items():
            (self.root / path).parent.mkdir(parents=True, exist_ok=True)
            (self.root / path).write_text(text)

    def test_page_shows_counts_tasks_rejections_roadmap_and_open_items(self):
        page = build(self.root, today=date(2026, 11, 22), stamp="2026-11-22 14:00 UTC")
        for expected in [
            "# Factory: progress",
            "| Shipped tasks (`output/tasks/`) | **1** of 8 wanted on blog |",
            "| Candidates | 2: 1 accepted, 1 rejected |",
            "| Model spend on these candidates | $0.23, or $0.12 a candidate |",
            "| All model spend in the ledger | **$0.50** of the $2.00 cap |",
            "| Container time | 0.5 hours |",
            "| [Search \\| posts](output/tasks/blog-search/CARD.md) | blog | 2 | 40 | 22 of 23 | 0 → 10 of 10 | $0.13 |",
            "| Voucher limits | shop | wrong versions | the tests let 10 of 37 wrong versions through |",
            "| shop | Python, pytest | main | 1 | 0 | $0.10 |",
            "Spend by model: `m1` $0.40; `m2` $0.10.",
            "1 of 2 milestones done.",
            "| 21 Nov | Checker | ✅ done |  |",
            "| 28 Nov | Eight tasks | 🔄 in progress | three so far |",
            "- **Team leader name** (by 4 Dec)",
            "- The suite sometimes hangs.",
        ]:
            self.assertIn(expected, page)
        self.assertNotIn("Model key", page)  # an item that is done is no longer waiting

    def test_a_task_that_failed_its_recheck_is_not_counted_as_accepted(self):
        from task_factory.cards import write_all

        for path, text in {
            "output/tasks/shop-shipping/task.toml": '[task]\nid = "shop-shipping"\ntitle = "Preferred shipping"\n',
            "output/tasks/shop-shipping/generation.json": json.dumps({"cost_usd": 0.16, "stage": "accepted"}),
            "output/tasks/shop-shipping/validation/evidence.json": json.dumps({"valid": False, "wrong_versions": {
                "caught": 37, "survived": 0, "discarded": 0, "passed": True}}),
        }.items():
            (self.root / path).parent.mkdir(parents=True, exist_ok=True)
            (self.root / path).write_text(text)
        page = build(self.root, today=date(2026, 11, 30), stamp="x")
        for expected in ["| Shipped tasks (`output/tasks/`) | **1** of 8 wanted on blog |",
                         "| Candidates | 3: 1 accepted, 1 rejected, 1 failed a later re-check |",
                         "Not counted: [Preferred shipping](output/tasks/shop-shipping/CARD.md).",
                         "| shop | Python, pytest | main | 2 | 0 | $0.26 |"]:
            self.assertIn(expected, page)
        self.assertNotIn("| [Preferred shipping]", page)  # not in the accepted table
        write_all(self.root)
        self.assertIn("| Verdict | **Not accepted** |", (self.root / "output/tasks/shop-shipping/CARD.md").read_text())
        gallery = (self.root / "GALLERY.md").read_text()
        for expected in ["3 candidates generated, **1 accepted** (33%).", "| failed a later re-check | 1 |",
                         "| shop | 2 | 0 |"]:
            self.assertIn(expected, gallery)

    def test_tasks_kept_in_examples_are_counted_and_excused_survivors_shown(self):
        evidence = {"valid": True, "grading": {"fail_to_pass": ["a"], "pass_to_pass": 40},
                    "wrong_versions": {"caught": 27, "survived": 9, "judged": 27, "survivors_judged_unobservable": 9,
                                       "passed": True}}
        for path, text in {
            "examples/shop-not-shipped/tasks/shop-alike/task.toml": '[task]\nid = "shop-alike"\ntitle = "Alike"\n',
            "examples/shop-not-shipped/tasks/shop-alike/generation.json": json.dumps({"cost_usd": 0.2}),
            "examples/shop-not-shipped/tasks/shop-alike/validation/evidence.json": json.dumps(evidence),
            "examples/earlier-stacks/rejected/shop-old/rejection.json": json.dumps({"title": "Old", "cost_usd": 0.3}),
            "output/tasks/blog-search/validation/evidence.json": json.dumps(evidence),
        }.items():
            (self.root / path).parent.mkdir(parents=True, exist_ok=True)
            (self.root / path).write_text(text)
        page = build(self.root, today=date(2026, 12, 5), stamp="x")
        for expected in ["| Candidates | 3: 2 accepted, 1 rejected. 1 of the accepted are kept in `examples/`, not shipped |",
                         "27 of 27 (27 of 36 before 9 judged unobservable)",
                         "| Alike | shop | 27 of 27 (27 of 36 before 9 judged unobservable) | $0.20 |",
                         "| shop | Python, pytest | main | 3 | 1 | $0.60 |"]:
            self.assertIn(expected, page)

    def test_an_empty_project_still_gives_a_page(self):
        empty = Path(tempfile.mkdtemp())
        page = build(empty, today=date(2026, 11, 22), stamp="now")
        self.assertIn("| Shipped tasks (`output/tasks/`) | **0** on none |", page)
        self.assertIn("None yet.", page)
        self.assertEqual(write(empty).name, "DASHBOARD.md")

    def test_the_real_roadmap_file_is_well_formed(self):
        import tomllib

        plan = tomllib.loads((ROOT / "docs" / "roadmap.toml").read_text())
        self.assertTrue(all(m["state"] in ("done", "in_progress", "todo", "blocked") for m in plan["milestone"]))
        self.assertTrue(all(i["state"] in ("open", "done") for i in plan["owner_item"]))


class CardAndGalleryTests(unittest.TestCase):
    def setUp(self):
        DashboardTests.setUp(self)
        extra = {
            "output/tasks/blog-search/instruction.md": "# Search posts\n\nReaders want to find posts. Add a search box.\n\n"
                                                       "## Requirements\n1. One.\n2. Two.\n3. Three.\n\n## Interface\nGET /?q=\n",
            "output/tasks/blog-search/solution/solution.diff": "--- a/blog.js\n+++ b/blog.js\n@@ -1 +1,2 @@\n-a\n+b\n+c\n",
            "output/tasks/blog-search/tests/tests.diff": "--- /dev/null\n+++ b/test/search.js\n@@ -0,0 +1 @@\n+it()\n",
            "output/tasks/blog-search/task.toml": '[task]\nid = "blog-search"\ntitle = "Search posts"\n'
                                              '[repository]\nsource = "https://github.com/acme/blog"\nbase_commit = "0123456789abcdef"\n'
                                              '[generation]\nproposer_model = "m1"\nimplementer_model = "m1"\nmanual_edits = 0\n',
            "ledger/ledger.jsonl": "\n".join(json.dumps(e) for e in [
                {"kind": "model_call", "task_id": "a-1", "model": "m1", "cost_usd": 0.08, "seconds": 60},
                {"kind": "container_run", "task_id": "a-1", "seconds": 30},
                {"kind": "attempt", "task_id": "a-1", "generated_task": "blog-search", "seconds": 600},
                {"kind": "model_call", "task_id": "h-1", "model": "m1", "cost_usd": 0.05, "seconds": 20},
                {"kind": "harden", "task_id": "h-1", "generated_task": "blog-search", "seconds": 300},
                {"kind": "model_call", "task_id": "a-2", "model": "m1", "cost_usd": 0.10, "seconds": 50},
                {"kind": "attempt", "task_id": "a-2", "generated_task": "shop-vouchers", "seconds": 1200}]) + "\n",
        }
        for path, text in extra.items():
            (self.root / path).parent.mkdir(parents=True, exist_ok=True)
            (self.root / path).write_text(text)
        evidence = json.loads((self.root / "output/tasks/blog-search/validation/evidence.json").read_text())
        evidence["states"] = [{"name": "baseline", "expected": "pass", "actual": "pass", "duration_s": 2},
                              {"name": "reference_applied", "expected": "pass", "actual": "pass", "duration_s": 3},
                              {"name": "feature_removed", "expected": "fail", "actual": "fail", "duration_s": 1}]
        evidence["grading"].update({"fail_kinds": {"failed": 2}, "new_passing_without_feature": ["c"], "regressions": []})
        evidence["wrong_versions"].update({"required_caught_rate": 0.8, "passed": True, "versions": [
            {"kind": "targeted", "outcome": "caught", "description": "An empty search shows nothing.", "requirement": "2",
             "caught_by": ["test.search::shows all posts for an empty search"], "change": "x"},
            {"kind": "model", "outcome": "survived", "description": "A search ignores the body.", "requirement": "1",
             "caught_by": [], "change": "y"},
            {"kind": "operator", "outcome": "survived", "description": "", "change": "blog.js:2: `>` -> `>=`"}]})
        (self.root / "output/tasks/blog-search/validation/evidence.json").write_text(json.dumps(evidence))

    def test_card_and_gallery(self):
        from task_factory.cards import write_all

        written = write_all(self.root)
        card = (self.root / "output/tasks/blog-search/CARD.md").read_text()
        for expected in [
            "# Search posts",
            "| Repository | [acme/blog](https://github.com/acme/blog/tree/0123456789abcdef) at `0123456789ab` (JavaScript, mocha) |",
            "| Verdict | **Accepted** |",
            "manual edits: **0**",
            "| Model cost | **$0.130** over 2 run(s), 1.3 min of model time |",
            "> Readers want to find posts.",
            "3 numbered requirements.",
            "1 file(s), 2 lines added and 1 removed",
            "- `test/search.js`",
            "| Fail without the feature, pass with it | **2** (2 failed) |",
            "| feature removed | the new tests, without the reference | fail | ✅ fail | 1 s |",
            "The tests catch **22 of 23** wrong versions",
            "| Written by a model that had read the tests (gap hunter) | 10 (before strengthening: 0) | 0 | 0 |",
            "| An empty search shows nothing. | 2 | caught by `shows all posts for an empty search` |",
            "| A search ignores the body. | 1 | **got past the tests** |",
            "- `blog.js:2: `>` -> `>=``",
            "task-factory validate output/tasks/blog-search --recipe recipes/blog.toml",
        ]:
            self.assertIn(expected, card)
        page = (self.root / "GALLERY.md").read_text()
        for expected in [
            "| [Search posts](output/tasks/blog-search/CARD.md) | blog | Readers want to find posts. | 1 file(s), +2 −1 | 3 | 22 of 23 | 1 of 3 | $0.13 |",
            "2 candidates generated, **1 accepted** (50%).",
            "| wrong-version grid | 1 |",
            "| shop | 1 | 0 |",
            "**$0.23**, or **$0.23 per accepted task**.",  # 0.08 + 0.05 + 0.10 in this ledger
            "Median time to generate and check one candidate: 15 minutes (range 10 to 20)",
            "| [Voucher limits](output/rejected/shop-vouchers/) | shop | wrong-version grid |",
        ]:
            self.assertIn(expected, page)
        self.assertEqual(len(written), 2)
        self.assertFalse((self.root / "output/rejected/shop-vouchers/CARD.md").exists())


if __name__ == "__main__":
    unittest.main()
