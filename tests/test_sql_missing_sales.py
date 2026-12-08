"""Exercise the exact report file on public synthetic data in a second SQL engine."""
import json
import sqlite3
import unittest

from src.sql_missing_sales_check import CASES, NOT_IN, PRODUCTS, REPORT


class MissingSalesTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.db.execute("ATTACH DATABASE ':memory:' AS dbo")
        self.db.execute("CREATE TABLE dbo.Products (Id INTEGER PRIMARY KEY, ProductNo TEXT)")
        self.db.execute("CREATE TABLE dbo.SalesDetail (Id INTEGER PRIMARY KEY, ProductNo TEXT)")
        self.db.executemany("INSERT INTO dbo.Products VALUES (?, ?)", PRODUCTS)
        self.report = REPORT.read_text(encoding="utf-8")
        self.codes = dict(PRODUCTS)

    def test_expected_rows_and_order_with_nullable_details(self):
        for name, details, report_ids, not_in_ids in CASES:
            with self.subTest(name=name):
                self.db.execute("DELETE FROM dbo.SalesDetail")
                self.db.executemany("INSERT INTO dbo.SalesDetail (ProductNo) VALUES (?)", [(v,) for v in details])
                for sql, expected in ((self.report, report_ids), (NOT_IN, not_in_ids)):
                    self.assertEqual(self.db.execute(sql).fetchall(), [(k, self.codes[k]) for k in expected])

    def test_no_products_produces_no_report_rows(self):
        self.db.execute("DELETE FROM dbo.Products")
        self.db.execute("INSERT INTO dbo.SalesDetail (ProductNo) VALUES (NULL)")
        self.assertEqual(self.db.execute(self.report).fetchall(), [])

    def test_independent_handoff_cases_use_the_published_report_unchanged(self):
        fixtures = json.loads(REPORT.with_name("missing-sales-qa-cases.json").read_bytes())
        for case in fixtures["cases"]:
            with self.subTest(case=case["case"]):
                self.db.execute("DELETE FROM dbo.Products")
                self.db.execute("DELETE FROM dbo.SalesDetail")
                self.db.executemany("INSERT INTO dbo.Products VALUES (?, ?)", case["products"])
                self.db.executemany("INSERT INTO dbo.SalesDetail VALUES (?, ?)", case["details"])
                for sql, field in ((self.report, "expected"), (NOT_IN, "not_in")):
                    actual = [list(row) for row in self.db.execute(sql)]
                    self.assertEqual(actual, case[field])
