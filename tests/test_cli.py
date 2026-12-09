import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr

from invoicegen.cli import main


SAMPLE = {
    "number": "INV-42",
    "issue_date": "2026-12-09",
    "currency": "INR",
    "client": {"name": "Acme"},
    "items": [{"description": "Work", "quantity": 2, "rate": 500}],
    "tax_percent": 18,
}


class CliTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.json_path = os.path.join(self.dir, "inv.json")
        with open(self.json_path, "w", encoding="utf-8") as fh:
            json.dump(SAMPLE, fh)

    def test_invoice_written(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = main([self.json_path])
        self.assertEqual(rc, 0)
        out_html = os.path.join(self.dir, "inv.html")
        with open(out_html, encoding="utf-8") as fh:
            page = fh.read()
        self.assertIn("INV-42", page)
        self.assertIn("Rs.1,180.00", page)

    def test_dashboard_written(self):
        dash = os.path.join(self.dir, "dash.html")
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = main([self.json_path, "--dashboard", dash])
        self.assertEqual(rc, 0)
        with open(dash, encoding="utf-8") as fh:
            self.assertIn("invoicegen", fh.read())

    def test_bad_json_returns_2(self):
        bad = os.path.join(self.dir, "bad.json")
        with open(bad, "w", encoding="utf-8") as fh:
            fh.write("{nope")
        err = io.StringIO()
        with redirect_stderr(err):
            rc = main([bad])
        self.assertEqual(rc, 2)
        self.assertIn("error", err.getvalue())

    def test_out_with_many_invoices_rejected(self):
        err = io.StringIO()
        with redirect_stderr(err):
            rc = main([self.json_path, self.json_path, "--out", "x.html"])
        self.assertEqual(rc, 2)


if __name__ == "__main__":
    unittest.main()
