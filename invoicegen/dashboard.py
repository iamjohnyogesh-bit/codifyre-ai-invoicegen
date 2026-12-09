"""Render a dark/light dashboard summarising many invoices."""

import html as _html
from datetime import datetime

_CSS = """
:root { color-scheme: dark; }
* { box-sizing: border-box; }
body {
  margin: 0; font-family: -apple-system, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
  background: #0f1420; color: #e6e9f0; min-height: 100vh;
}
body.light { background: #f4f6fb; color: #1c2333; }
.wrap { max-width: 880px; margin: 0 auto; padding: 32px 20px 64px; }
header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px; }
h1 { font-size: 1.5rem; margin: 0; }
.brand { font-size: .8rem; opacity: .65; margin-top: 4px; }
.toggle {
  border: 1px solid #3a4358; background: #1a2130; color: #e6e9f0;
  border-radius: 999px; padding: 8px 16px; cursor: pointer; font-size: .85rem;
}
body.light .toggle { background: #ffffff; border-color: #c9d2e3; color: #1c2333; }
.cards { display: flex; gap: 14px; margin-bottom: 20px; flex-wrap: wrap; }
.stat {
  flex: 1; min-width: 150px; background: #1a2130; border: 1px solid #2a3347;
  border-radius: 12px; padding: 16px 18px;
}
body.light .stat { background: #ffffff; border-color: #dfe5f0; }
.stat .label { font-size: .72rem; text-transform: uppercase; letter-spacing: .08em; opacity: .6; }
.stat .value { font-size: 1.3rem; font-weight: 700; margin-top: 6px; font-variant-numeric: tabular-nums; }
table { width: 100%; border-collapse: collapse; background: #1a2130; border: 1px solid #2a3347; border-radius: 12px; overflow: hidden; }
body.light table { background: #ffffff; border-color: #dfe5f0; }
th, td { text-align: left; padding: 11px 14px; font-size: .92rem; }
th { text-transform: uppercase; font-size: .7rem; letter-spacing: .08em; opacity: .6; border-bottom: 1px solid #2a3347; }
body.light th { border-bottom-color: #e3e9f4; }
td { border-bottom: 1px solid #232b3d; }
body.light td { border-bottom-color: #eef1f7; }
tr:last-child td { border-bottom: none; }
td.num, th.num { text-align: right; font-variant-numeric: tabular-nums; }
.chip {
  display: inline-block; padding: 3px 12px; border-radius: 999px;
  font-size: .72rem; font-weight: 600; text-transform: uppercase; letter-spacing: .05em;
}
.chip.draft { background: #2a3347; color: #9aa5bc; }
.chip.sent { background: #4a3d12; color: #f0c94a; }
.chip.paid { background: #143a22; color: #4ade80; }
body.light .chip.draft { background: #eef1f7; color: #5a6478; }
body.light .chip.sent { background: #fff3d6; color: #8a6d00; }
body.light .chip.paid { background: #dff5e3; color: #1c7a34; }
footer { text-align: center; opacity: .5; font-size: .78rem; margin-top: 28px; }
"""

_JS = """
function applyTheme(t) {
  document.body.classList.toggle('light', t === 'light');
  document.getElementById('toggle').textContent = t === 'light' ? 'Switch to dark' : 'Switch to light';
}
document.getElementById('toggle').addEventListener('click', function () {
  var next = document.body.classList.contains('light') ? 'dark' : 'light';
  try { localStorage.setItem('invoicegen-theme', next); } catch (e) {}
  applyTheme(next);
});
var saved = 'dark';
try { saved = localStorage.getItem('invoicegen-theme') || 'dark'; } catch (e) {}
applyTheme(saved);
"""


def _e(text):
    return _html.escape(str(text))


def render_dashboard_html(invoices):
    """Return a standalone HTML dashboard for a list of Invoice objects."""
    from decimal import Decimal
    total_billed = sum((inv.total for inv in invoices), Decimal("0"))
    total_paid = sum(
        (inv.total for inv in invoices if inv.status == "paid"), Decimal("0"))
    outstanding = total_billed - total_paid
    currency = invoices[0].currency if invoices else "USD"
    from .models import format_money

    rows = []
    for inv in invoices:
        rows.append(
            f"<tr><td>{_e(inv.number)}</td><td>{_e(inv.client.name)}</td>"
            f"<td>{_e(inv.issue_date)}</td>"
            f"<td><span class='chip {_e(inv.status)}'>{_e(inv.status)}</span></td>"
            f"<td class='num'>{_e(inv.fmt(inv.total))}</td></tr>")

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>invoicegen dashboard</title>
<style>{_CSS}</style>
</head>
<body>
<div class="wrap">
  <header>
    <div>
      <h1>invoicegen</h1>
      <div class="brand">Codifyre AI - invoice dashboard</div>
    </div>
    <button class="toggle" id="toggle">Switch to light</button>
  </header>
  <div class="cards">
    <div class="stat"><div class="label">Invoices</div>
      <div class="value">{len(invoices)}</div></div>
    <div class="stat"><div class="label">Billed</div>
      <div class="value">{_e(format_money(total_billed, currency))}</div></div>
    <div class="stat"><div class="label">Collected</div>
      <div class="value">{_e(format_money(total_paid, currency))}</div></div>
    <div class="stat"><div class="label">Outstanding</div>
      <div class="value">{_e(format_money(outstanding, currency))}</div></div>
  </div>
  <table>
    <thead><tr><th>Invoice</th><th>Client</th><th>Issued</th>
      <th>Status</th><th class="num">Total</th></tr></thead>
    <tbody>{''.join(rows)}</tbody>
  </table>
  <footer>Generated by invoicegen on {datetime.now().strftime('%Y-%m-%d %H:%M')} - Codifyre AI</footer>
</div>
<script>{_JS}</script>
</body>
</html>
"""
