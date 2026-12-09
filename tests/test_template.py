import unittest
from decimal import Decimal

from invoicegen.models import Client, Invoice, LineItem
from invoicegen.template import render_invoice_html
from invoicegen.dashboard import render_dashboard_html


def inv(status="sent", number="INV-7"):
    return Invoice(
        number=number,
        client=Client(name="Initech", email="bill@initech.example"),
        items=[LineItem("Support", Decimal("1"), Decimal("999"))],
        issue_date="2026-12-05",
        currency="USD",
        tax_percent=Decimal("10"),
        status=status,
        notes="Net 15.",
    )


class InvoiceHtmlTests(unittest.TestCase):
    def test_contains_key_content(self):
        page = render_invoice_html(inv())
        self.assertIn("INVOICE", page)
        self.assertIn("INV-7", page)
        self.assertIn("Initech", page)
        self.assertIn("Support", page)
        self.assertIn("$1,098.90", page)  # 999 + 10% tax
        self.assertIn("Net 15.", page)
        self.assertIn("class=\"status sent\"", page)

    def test_escapes_html(self):
        evil = inv()
        evil.client.name = "<script>alert(1)</script>"
        page = render_invoice_html(evil)
        self.assertNotIn("<script>alert", page)
        self.assertIn("&lt;script&gt;", page)


class DashboardHtmlTests(unittest.TestCase):
    def test_summary_numbers(self):
        invoices = [inv("paid", "INV-1"), inv("sent", "INV-2")]
        page = render_dashboard_html(invoices)
        self.assertIn("INV-1", page)
        self.assertIn("INV-2", page)
        self.assertIn("$2,197.80", page)  # billed
        self.assertIn("$1,098.90", page)  # collected and outstanding
        self.assertIn("Switch to light", page)
        self.assertIn("invoicegen-theme", page)


if __name__ == "__main__":
    unittest.main()
