import unittest
from decimal import Decimal

from invoicegen.models import (
    Client, Invoice, InvoiceError, LineItem, format_money,
    invoice_from_dict, money,
)


def sample_invoice(**overrides):
    kwargs = dict(
        number="INV-001",
        client=Client(name="Acme Pvt Ltd", email="ap@acme.example"),
        items=[
            LineItem("Consulting", Decimal("10"), Decimal("1500")),
            LineItem("Hosting", Decimal("1"), Decimal("499.50")),
        ],
        issue_date="2026-12-01",
        due_date="2026-12-15",
        currency="INR",
    )
    kwargs.update(overrides)
    return Invoice(**kwargs)


class MoneyTests(unittest.TestCase):
    def test_money_rounds_half_up(self):
        self.assertEqual(money(Decimal("1.005")), Decimal("1.01"))
        self.assertEqual(money(Decimal("1.004")), Decimal("1.00"))

    def test_format_inr(self):
        self.assertEqual(format_money(Decimal("15499.50"), "INR"),
                         "Rs.15,499.50")

    def test_format_usd(self):
        self.assertEqual(format_money(Decimal("1234567"), "USD"),
                         "$1,234,567.00")

    def test_format_unknown_currency_falls_back_to_code(self):
        self.assertEqual(format_money(Decimal("10"), "CHF"), "CHF 10.00")


class LineItemTests(unittest.TestCase):
    def test_amount(self):
        item = LineItem("Dev work", Decimal("2.5"), Decimal("800"))
        self.assertEqual(item.amount, Decimal("2000.00"))

    def test_bad_quantity(self):
        with self.assertRaises(InvoiceError):
            LineItem("X", Decimal("0"), Decimal("10"))

    def test_negative_rate(self):
        with self.assertRaises(InvoiceError):
            LineItem("X", Decimal("1"), Decimal("-5"))


class InvoiceTotalsTests(unittest.TestCase):
    def test_subtotal_and_total_no_adjustments(self):
        inv = sample_invoice()
        self.assertEqual(inv.subtotal, Decimal("15499.50"))
        self.assertEqual(inv.discount, Decimal("0.00"))
        self.assertEqual(inv.tax, Decimal("0.00"))
        self.assertEqual(inv.total, Decimal("15499.50"))

    def test_discount_then_tax(self):
        inv = sample_invoice(discount_percent=Decimal("10"),
                             tax_percent=Decimal("18"))
        self.assertEqual(inv.subtotal, Decimal("15499.50"))
        self.assertEqual(inv.discount, Decimal("1549.95"))
        self.assertEqual(inv.taxable, Decimal("13949.55"))
        self.assertEqual(inv.tax, Decimal("2510.92"))
        self.assertEqual(inv.total, Decimal("16460.47"))

    def test_bad_percent(self):
        with self.assertRaises(InvoiceError):
            sample_invoice(tax_percent=Decimal("120"))

    def test_bad_status(self):
        with self.assertRaises(InvoiceError):
            sample_invoice(status="lost")

    def test_no_items(self):
        with self.assertRaises(InvoiceError):
            sample_invoice(items=[])


class FromDictTests(unittest.TestCase):
    def test_round_trip(self):
        data = {
            "number": "INV-100",
            "issue_date": "2026-12-09",
            "currency": "USD",
            "client": {"name": "Globex"},
            "items": [{"description": "Design", "quantity": 3, "rate": 200}],
            "tax_percent": 5,
        }
        inv = invoice_from_dict(data)
        self.assertEqual(inv.number, "INV-100")
        self.assertEqual(inv.subtotal, Decimal("600.00"))
        self.assertEqual(inv.tax, Decimal("30.00"))
        self.assertEqual(inv.total, Decimal("630.00"))

    def test_missing_field(self):
        with self.assertRaises(InvoiceError):
            invoice_from_dict({"number": "X"})


if __name__ == "__main__":
    unittest.main()
