from __future__ import annotations

import io
import re
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal, InvalidOperation
from typing import Optional

import pdfplumber

MAX_PDF_SIZE_BYTES = 8 * 1024 * 1024  # 8 MB


@dataclass
class InvoiceData:
    vendor_name: str
    invoice_number: str
    invoice_date: str
    due_date: str
    subtotal: str
    tax: str
    total: str
    notes: str


def _search(pattern: str, text: str) -> Optional[str]:
    match = re.search(pattern, text, flags=re.IGNORECASE | re.MULTILINE)
    if not match:
        return None
    return match.group(1).strip()


def _normalize_date(value: Optional[str]) -> str:
    if not value:
        return ""

    candidate = value.strip()
    formats = ["%Y-%m-%d", "%m/%d/%Y", "%d/%m/%Y", "%b %d, %Y", "%B %d, %Y"]
    for fmt in formats:
        try:
            parsed = datetime.strptime(candidate, fmt)
            return parsed.strftime("%Y-%m-%d")
        except ValueError:
            continue
    return candidate


def _normalize_amount(value: Optional[str]) -> str:
    if not value:
        return ""

    clean = value.replace(",", "").replace("$", "").strip()
    try:
        amount = Decimal(clean)
        return f"{amount:.2f}"
    except (InvalidOperation, ValueError):
        return value.strip()


def extract_invoice_data(pdf_bytes: bytes) -> InvoiceData:
    if len(pdf_bytes) > MAX_PDF_SIZE_BYTES:
        raise ValueError("PDF too large. Maximum allowed size is 8 MB.")

    text_parts: list[str] = []
    with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
        if len(pdf.pages) == 0:
            raise ValueError("The uploaded PDF has no pages.")

        for page in pdf.pages:
            page_text = page.extract_text() or ""
            text_parts.append(page_text)

    text = "\n".join(text_parts)
    if not text.strip():
        raise ValueError("Unable to extract text from PDF.")

    vendor_name = _search(r"(?:Vendor|Supplier|From)\s*[:#]?\s*(.+)", text) or ""
    invoice_number = _search(r"(?:Invoice\s*(?:Number|No\.?))\s*[:#]?\s*([A-Z0-9\-_/]+)", text) or ""
    invoice_date = _normalize_date(_search(r"(?:Invoice\s*Date|Date)\s*[:#]?\s*([\w\-/, ]+)", text))
    due_date = _normalize_date(_search(r"(?:Due\s*Date|Payment\s*Due)\s*[:#]?\s*([\w\-/, ]+)", text))

    subtotal = _normalize_amount(_search(r"^\s*Subtotal\s*[:#]?\s*([$\d,.]+)\s*$", text))
    tax = _normalize_amount(_search(r"^\s*(?:Tax|VAT|GST)\s*[:#]?\s*([$\d,.]+)\s*$", text))
    total = _normalize_amount(_search(r"^\s*(?:Total\s*Due|Amount\s*Due|Total)\s*[:#]?\s*([$\d,.]+)\s*$", text))

    notes = "Extracted automatically from Polo Activity invoice PDF"

    return InvoiceData(
        vendor_name=vendor_name,
        invoice_number=invoice_number,
        invoice_date=invoice_date,
        due_date=due_date,
        subtotal=subtotal,
        tax=tax,
        total=total,
        notes=notes,
    )
