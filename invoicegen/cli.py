"""Command-line interface for invoicegen."""

import argparse
import sys

from .dashboard import render_dashboard_html
from .models import InvoiceError, load_invoice
from .template import render_invoice_html


def build_arg_parser():
    p = argparse.ArgumentParser(
        prog="invoicegen",
        description="Generate polished HTML invoices from JSON definitions.")
    p.add_argument("json_files", nargs="+",
                   help="one or more invoice JSON files")
    p.add_argument("--out", metavar="PATH",
                   help="write the invoice HTML to PATH (single invoice only); "
                        "default: <name>.html next to the JSON file")
    p.add_argument("--dashboard", metavar="PATH",
                   help="also write a summary dashboard HTML to PATH")
    return p


def main(argv=None):
    args = build_arg_parser().parse_args(argv)
    invoices = []
    for path in args.json_files:
        try:
            invoices.append(load_invoice(path))
        except InvoiceError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2

    if args.out and len(invoices) > 1:
        print("error: --out works with exactly one invoice JSON", file=sys.stderr)
        return 2

    for path, inv in zip(args.json_files, invoices):
        out_path = args.out or path.rsplit(".", 1)[0] + ".html"
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write(render_invoice_html(inv))
        print(f"{inv.number}: {out_path} (total {inv.fmt(inv.total)})")

    if args.dashboard:
        with open(args.dashboard, "w", encoding="utf-8") as fh:
            fh.write(render_dashboard_html(invoices))
        print(f"dashboard: {args.dashboard} ({len(invoices)} invoices)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
