"""Invoice data model with Decimal-accurate money math."""

import json
from dataclasses import dataclass, field
from decimal import Decimal, ROUND_HALF_UP

CURRENCIES = {
    "INR": "Rs.", "USD": "$", "EUR": "EUR ", "GBP": "GBP ",
    "JPY": "JPY ", "AUD": "A$", "CAD": "C$", "SGD": "S$",
}

CENT = Decimal("0.01")


class InvoiceError(ValueError):
    """Raised when an invoice definition is invalid."""


def money(value):
    """Round a Decimal to 2dp with half-up rounding."""
    return Decimal(value).quantize(CENT, rounding=ROUND_HALF_UP)


def format_money(amount, currency="USD"):
    """Format a Decimal amount with a currency symbol and grouping."""
    symbol = CURRENCIES.get(currency.upper(), currency.upper() + " ")
    amount = money(amount)
    neg = amount < 0
    int_part, _, frac = f"{abs(amount):.2f}".partition(".")
    groups = []
    while len(int_part) > 3:
        groups.insert(0, int_part[-3:])
        int_part = int_part[:-3]
    groups.insert(0, int_part)
    sign = "-" if neg else ""
    return f"{sign}{symbol}{','.join(groups)}.{frac}"


@dataclass
class LineItem:
    description: str
    quantity: Decimal
    rate: Decimal

    def __post_init__(self):
        self.quantity = Decimal(str(self.quantity))
        self.rate = Decimal(str(self.rate))
        if not self.description.strip():
            raise InvoiceError("line item needs a description")
        if self.quantity <= 0:
            raise InvoiceError("line item quantity must be > 0")
        if self.rate < 0:
            raise InvoiceError("line item rate must be >= 0")

    @property
    def amount(self):
        return money(self.quantity * self.rate)


@dataclass
class Client:
    name: str
    email: str = ""
    address: str = ""

    def __post_init__(self):
        if not self.name.strip():
            raise InvoiceError("client needs a name")


@dataclass
class Invoice:
    number: str
    client: Client
    items: list
    issue_date: str
    due_date: str = ""
    currency: str = "USD"
    discount_percent: Decimal = Decimal("0")
    tax_percent: Decimal = Decimal("0")
    notes: str = ""
    status: str = "draft"
    issuer_name: str = ""
    issuer_email: str = ""

    def __post_init__(self):
        if not self.number.strip():
            raise InvoiceError("invoice needs a number")
        if not self.items:
            raise InvoiceError("invoice needs at least one line item")
        self.discount_percent = Decimal(str(self.discount_percent))
        self.tax_percent = Decimal(str(self.tax_percent))
        for label, pct in (("discount", self.discount_percent),
                           ("tax", self.tax_percent)):
            if pct < 0 or pct > 100:
                raise InvoiceError(f"{label} percent must be 0-100")
        if self.status not in ("draft", "sent", "paid"):
            raise InvoiceError("status must be draft, sent or paid")
        if not self.issue_date:
            raise InvoiceError("invoice needs an issue_date")

    @property
    def subtotal(self):
        return money(sum((it.amount for it in self.items), Decimal("0")))

    @property
    def discount(self):
        return money(self.subtotal * self.discount_percent / 100)

    @property
    def taxable(self):
        return money(self.subtotal - self.discount)

    @property
    def tax(self):
        return money(self.taxable * self.tax_percent / 100)

    @property
    def total(self):
        return money(self.taxable + self.tax)

    def fmt(self, amount):
        return format_money(amount, self.currency)


def invoice_from_dict(data):
    """Build an Invoice from a plain dict (parsed JSON)."""
    if not isinstance(data, dict):
        raise InvoiceError("invoice JSON must be an object")
    try:
        client_data = data["client"]
        client = Client(
            name=client_data["name"],
            email=client_data.get("email", ""),
            address=client_data.get("address", ""),
        )
        items = [
            LineItem(
                description=entry["description"],
                quantity=entry.get("quantity", 1),
                rate=entry["rate"],
            )
            for entry in data["items"]
        ]
        return Invoice(
            number=data["number"],
            client=client,
            items=items,
            issue_date=data["issue_date"],
            due_date=data.get("due_date", ""),
            currency=data.get("currency", "USD"),
            discount_percent=data.get("discount_percent", 0),
            tax_percent=data.get("tax_percent", 0),
            notes=data.get("notes", ""),
            status=data.get("status", "draft"),
            issuer_name=data.get("issuer_name", ""),
            issuer_email=data.get("issuer_email", ""),
        )
    except KeyError as exc:
        raise InvoiceError(f"missing required field: {exc}")
    except (TypeError, ArithmeticError) as exc:
        raise InvoiceError(f"bad value in invoice: {exc}")


def load_invoice(path):
    """Load an Invoice from a JSON file."""
    with open(path, encoding="utf-8") as fh:
        try:
            data = json.load(fh)
        except json.JSONDecodeError as exc:
            raise InvoiceError(f"{path}: invalid JSON: {exc}")
    return invoice_from_dict(data)
