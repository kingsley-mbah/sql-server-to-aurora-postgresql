import csv
import json
import tempfile
import unittest
from pathlib import Path
from scripts.estimate import estimate
from scripts.reconcile import compare, SCHEMAS

ROOT = Path(__file__).resolve().parents[1]


class ReconcileTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.fields = SCHEMAS["orders"]

    def write_csv(self, name, rows):
        path = self.root / name
        with path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(self.fields)
            writer.writerows(rows)
        return path

    def row(self, key, amount="10.00", status="OPEN"):
        return [key, 1, amount, status, "2025-01-01 00:00:00"]

    def test_equal_numeric_scale(self):
        a = self.write_csv("a.csv", [self.row(1, "10.0")])
        b = self.write_csv("b.csv", [self.row(1)])
        self.assertEqual(compare(a, b, self.fields),
                         dict(matched=1, changed=0, missing=0, extra=0))

    def test_changed_missing_extra(self):
        a = self.write_csv("a.csv", [self.row(1), self.row(2), self.row(4)])
        b = self.write_csv("b.csv", [self.row(1, status="PAID"), self.row(3), self.row(4)])
        self.assertEqual(compare(a, b, self.fields),
                         dict(matched=1, changed=1, missing=1, extra=1))

    def test_duplicate_key(self):
        a = self.write_csv("a.csv", [self.row(1), self.row(1)])
        b = self.write_csv("b.csv", [self.row(1)])
        with self.assertRaises(ValueError):
            compare(a, b, self.fields)

    def test_nullable_notes_and_empty_are_distinct(self):
        fields = SCHEMAS["customers"]
        a = self.root / "source.csv"
        b = self.root / "target.csv"
        for path, flag in ((a, 1), (b, 0)):
            with path.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.writer(handle)
                writer.writerow(fields)
                writer.writerow([1, "Synthetic", flag, "", "2025-01-01 00:00:00"])
        self.assertEqual(compare(a, b, fields)["changed"], 1)

    def test_empty_tables(self):
        a = self.write_csv("a.csv", [])
        b = self.write_csv("b.csv", [])
        self.assertEqual(compare(a, b, self.fields),
                         dict(matched=0, changed=0, missing=0, extra=0))


class ConfigTests(unittest.TestCase):
    def test_mapping_scope(self):
        rules = json.loads((ROOT / "dms/table-mappings.json").read_text())["rules"]
        includes = {r["object-locator"]["table-name"] for r in rules if r["rule-type"] == "selection"}
        self.assertEqual(includes, {"customers", "orders", "migration_marker"})
        self.assertEqual(len({r["rule-id"] for r in rules}), len(rules))

    def test_task_safety(self):
        settings = json.loads((ROOT / "dms/task-settings.json").read_text())
        self.assertEqual(settings["FullLoadSettings"]["TargetTablePrepMode"], "DO_NOTHING")
        self.assertTrue(settings["ValidationSettings"]["EnableValidation"])
        self.assertTrue(settings["Logging"]["EnableLogging"])

    def test_estimate(self):
        hours, planned = estimate(10, 100, 25)
        self.assertAlmostEqual(hours, 27.7777778)
        self.assertAlmostEqual(planned, 34.7222222)
        with self.assertRaises(ValueError):
            estimate(10, 0)


if __name__ == "__main__":
    unittest.main()
