from __future__ import annotations

from io import BytesIO
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font

from app.extraction import InvoiceData

TEMPLATE_PATH = Path("templates/payment_voucher_template.xlsx")


def ensure_template_exists() -> None:
    TEMPLATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    if TEMPLATE_PATH.exists():
        return

    wb = Workbook()
    ws = wb.active
    ws.title = "Voucher"

    ws["A1"] = "Payment Voucher"
    ws["A1"].font = Font(size=14, bold=True)

    ws["A3"] = "Vendor Name"
    ws["A4"] = "Invoice Number"
    ws["A5"] = "Invoice Date"
    ws["A6"] = "Due Date"
    ws["A8"] = "Subtotal"
    ws["A9"] = "Tax"
    ws["A10"] = "Total"
    ws["A12"] = "Notes"

    ws.column_dimensions["A"].width = 20
    ws.column_dimensions["B"].width = 32

    wb.save(TEMPLATE_PATH)


def fill_voucher(data: InvoiceData) -> bytes:
    ensure_template_exists()
    wb = load_workbook(TEMPLATE_PATH)
    ws = wb["Voucher"]

    ws["B3"] = data.vendor_name
    ws["B4"] = data.invoice_number
    ws["B5"] = data.invoice_date
    ws["B6"] = data.due_date
    ws["B8"] = data.subtotal
    ws["B9"] = data.tax
    ws["B10"] = data.total
    ws["B12"] = data.notes

    output = BytesIO()
    wb.save(output)
    output.seek(0)
    return output.read()
