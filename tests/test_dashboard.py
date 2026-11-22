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
            "| Days to the deadline (6 Dec) | **14** |",
            "| Accepted tasks | **1** of 8 wanted |",
            "1 of 2: blog. **None yet on the main repository (shop)**",
            "| Candidates so far | 2: 1 accepted, 1 rejected |",
            "| Model spend | **$0.50** of $2.00 (25%) |",
            "| Container time | 0.5 hours |",
            "| [Search \\| posts](output/tasks/blog-search/instruction.md) | blog | 2 | 40 | 22 of 23 | 0 → 10 of 10 | $0.13 |",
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

    def test_an_empty_project_still_gives_a_page(self):
        empty = Path(tempfile.mkdtemp())
        page = build(empty, today=date(2026, 11, 22), stamp="now")
        self.assertIn("| Accepted tasks | **0** |", page)
        self.assertIn("None yet.", page)
        self.assertEqual(write(empty).name, "DASHBOARD.md")

    def test_the_real_roadmap_file_is_well_formed(self):
        import tomllib

        plan = tomllib.loads((ROOT / "docs" / "roadmap.toml").read_text())
        self.assertTrue(all(m["state"] in ("done", "in_progress", "todo", "blocked") for m in plan["milestone"]))
        self.assertTrue(all(i["state"] in ("open", "done") for i in plan["owner_item"]))


if __name__ == "__main__":
    unittest.main()
