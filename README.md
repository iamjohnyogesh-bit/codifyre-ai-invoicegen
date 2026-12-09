# invoicegen

**Codifyre AI** project. Turn simple JSON invoice definitions into polished,
print-ready HTML invoices, plus a dark/light dashboard that summarises billed,
collected and outstanding amounts across clients. Pure Python 3.8+ standard
library, Decimal-accurate money math, zero dependencies.

## Features

- JSON in, beautiful HTML out: line items, quantity x rate, discount, tax,
  notes, due date, issuer and client blocks, status badge (draft / sent / paid)
- Money handled with `Decimal` and half-up rounding, never floats
- Currency-aware formatting (INR, USD, EUR, GBP, JPY, AUD, CAD, SGD; unknown
  codes fall back to the code itself)
- Print-ready invoice stylesheet (prints clean on A4/Letter)
- Summary dashboard across any number of invoices: billed / collected /
  outstanding, per-invoice status chips, dark/light toggle persisted in
  localStorage
- HTML-escaped everywhere, so client data can't break the page
- Friendly errors for malformed JSON and missing fields

## Quickstart

```bash
git clone https://github.com/iamjohnyogesh-bit/codifyre-ai-invoicegen.git
cd codifyre-ai-invoicegen

# Render one invoice (writes examples/sample-invoice.html)
python -m invoicegen examples/sample-invoice.json

# Render several invoices + a summary dashboard
python -m invoicegen examples/sample-invoice.json examples/sample-invoice-2.json \
  --dashboard dashboard.html

# Custom output path
python -m invoicegen examples/sample-invoice.json --out my-invoice.html
```

## Invoice JSON format

```json
{
  "number": "INV-2026-014",
  "issue_date": "2026-12-09",
  "due_date": "2026-12-24",
  "currency": "INR",
  "status": "sent",
  "issuer_name": "Codifyre AI",
  "issuer_email": "billing@codifyre.ai",
  "client": {"name": "Acme Health Pvt Ltd", "email": "accounts@acme.example"},
  "items": [
    {"description": "Consulting", "quantity": 6, "rate": 1800}
  ],
  "discount_percent": 5,
  "tax_percent": 18,
  "notes": "Payment by bank transfer within 15 days."
}
```

Required: `number`, `issue_date`, `client.name`, and at least one item with
`description` and `rate`. `quantity` defaults to 1, `currency` to USD,
`status` to draft, percents to 0.

Totals are computed as: subtotal = sum(qty x rate), then discount, then tax
on the discounted amount. All amounts are rounded to 2dp with half-up
rounding.

## Use as a library

```python
from invoicegen import load_invoice, render_invoice_html, render_dashboard_html

inv = load_invoice("examples/sample-invoice.json")
print(inv.total)            # Decimal('60826.41')
open("invoice.html", "w").write(render_invoice_html(inv))
```

## Run the tests

```bash
python -m unittest discover -s tests -v
```

## Project layout

```
invoicegen/
  invoicegen/
    models.py     # dataclasses + Decimal money math + JSON loading
    template.py   # single-invoice HTML rendering
    dashboard.py  # multi-invoice dark/light dashboard
    cli.py        # argparse CLI
  examples/       # two sample invoice JSON files + generated output
  tests/          # unittest suite (models, template, dashboard, cli)
```

## License

MIT - Copyright (c) 2026 Yogesh Ramasubbu. See [LICENSE](LICENSE).
