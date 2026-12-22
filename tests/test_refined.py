import csv
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class TestRefinedQueue(unittest.TestCase):
    def test_refined_tasks_are_well_formed(self):
        with (ROOT / "work/REFINED_TASKS.psv").open() as f:
            rows = list(csv.DictReader(f, delimiter="|"))
        self.assertEqual(len(rows), 20)
        self.assertTrue(all(all(v for v in row.values()) for row in rows))
        seen = set()
        for row in rows:
            self.assertNotIn(row["id"], seen)
            needs = set(row["needs"].split()) - {"-"}
            self.assertTrue(needs <= seen, f"{row['id']} has unmet dependency {needs - seen}")
            self.assertRegex(row["id"], r"^R\d\d$")
            seen.add(row["id"])

    def test_required_docs_exist(self):
        for name in (
            "docs/REFINED_PLAN.md",
            "docs/PLAN_CORRECTIONS.md",
            "docs/SOURCE_AUDIT.md",
            "docs/REVERSE_ENGINEERING.md",
            "spec/bundle-v1.md",
            "spec/link-v1.md",
            "work/REFINED_TASKS.psv",
            "START.md",
        ):
            self.assertTrue((ROOT / name).is_file(), name)


if __name__ == "__main__":
    unittest.main()
