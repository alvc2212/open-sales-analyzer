"""Unit tests. Run with: python -m unittest discover -s tests -v"""

import tempfile
import unittest
from decimal import Decimal
from pathlib import Path
from analyze_sales import analyze, load_sales, summarize


class SalesAnalyzerTests(unittest.TestCase):
    def test_example_data_has_expected_revenue_and_profit(self):
        sales = load_sales("data/example_sales.csv")
        totals = summarize(sales, lambda _: "all")["all"]
        self.assertEqual(len(sales), 15)
        self.assertEqual(totals["revenue"], Decimal("1086.80"))
        self.assertEqual(totals["profit"], Decimal("650.70"))

    def test_missing_columns(self):
        with tempfile.TemporaryDirectory() as tmp:
            file = Path(tmp) / "bad.csv"
            file.write_text("date,product\n2026-01-01,Notebook\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Missing required columns"):
                load_sales(file)

    def test_decimal_comma_and_semicolon_delimiter(self):
        with tempfile.TemporaryDirectory() as tmp:
            file = Path(tmp) / "sales.csv"
            file.write_text("date;product;units;unit_price;unit_cost\n2026-01-01;Item;2;1,50;0,50\n", encoding="utf-8")
            rows = load_sales(file)
            self.assertEqual(rows[0]["revenue"], Decimal("3.00"))
            self.assertEqual(rows[0]["cost"], Decimal("1.00"))

    def test_report_files_generated(self):
        with tempfile.TemporaryDirectory() as tmp:
            totals = analyze("data/example_sales.csv", tmp)
            self.assertGreater(totals["revenue"], 0)
            for name in ("monthly_summary.csv", "product_summary.csv", "report.md"):
                self.assertTrue((Path(tmp) / name).is_file())

    def test_zero_revenue_margin(self):
        totals = summarize([{"units": 1, "revenue": Decimal("0"), "cost": Decimal("1")}], lambda _: "all")["all"]
        self.assertEqual(totals["margin_pct"], Decimal("0.00"))


if __name__ == "__main__":
    unittest.main()
