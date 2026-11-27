import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import Mock, patch

from requests.exceptions import RequestException

from catalogue import get_catalogue_products
from inventory import import_products_csv
from reports import daily_sales_total, get_sales_summary


class TestImportsAndReports(unittest.TestCase):
    def import_csv(self, text):
        with tempfile.TemporaryDirectory() as folder:
            filename = Path(folder) / "products.csv"
            filename.write_text(text, encoding="utf-8-sig")
            inventory = {}
            output = io.StringIO()
            with redirect_stdout(output):
                import_products_csv(inventory, filename)
            return inventory, output.getvalue()

    def test_missing_csv_columns_are_reported(self):
        inventory, output = self.import_csv("product_id,name\nP001,Notebook\n")
        self.assertEqual(inventory, {})
        self.assertIn("CSV must contain", output)

    def test_invalid_csv_row_does_not_block_valid_row(self):
        inventory, output = self.import_csv(
            "product_id,name,price,stock\nP001,Notebook,abc,5\np002,Pen,10,20\n"
        )
        self.assertEqual(list(inventory), ["P002"])
        self.assertIn("whole numbers", output)

    def test_incomplete_csv_row_is_skipped(self):
        inventory, output = self.import_csv("product_id,name,price,stock\nP001,Notebook,50\n")
        self.assertEqual(inventory, {})
        self.assertIn("whole numbers", output)

    def test_mixed_iso_timestamps_group_by_date(self):
        sales = [
            {"sold_at": "2026-11-26T10:00:00", "total": 20},
            {"sold_at": "2026-11-26T10:00:00.123456", "total": 30},
            {"sold_at": "2026-11-27T10:00:00.123456", "total": 10},
        ]
        self.assertEqual(list(daily_sales_total(sales)), [50, 10])

    def test_summary_and_empty_sales(self):
        self.assertEqual(get_sales_summary([]), "No sales recorded yet")
        self.assertEqual(get_sales_summary([{"total": 20}, {"total": 30}]), {
            "total_revenue": 50, "average_sale_value": 25.0,
        })

    def test_catalogue_markup_change_raises_handled_error(self):
        response = Mock(content=b'<article class="product_pod"></article>')
        with patch("catalogue.requests.get", return_value=response):
            with self.assertRaises(RequestException):
                get_catalogue_products()
