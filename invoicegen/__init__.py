"""invoicegen: turn JSON invoice definitions into polished HTML invoices."""

from .models import Client, Invoice, LineItem, InvoiceError
from .template import render_invoice_html
from .dashboard import render_dashboard_html

__version__ = "1.0.0"
__all__ = [
    "Client", "Invoice", "LineItem", "InvoiceError",
    "render_invoice_html", "render_dashboard_html", "__version__",
]
