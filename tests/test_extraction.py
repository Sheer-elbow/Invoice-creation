from app.extraction import extract_invoice_data


class DummyPage:
    def __init__(self, text: str) -> None:
        self._text = text

    def extract_text(self) -> str:
        return self._text


class DummyPDF:
    def __init__(self, text: str) -> None:
        self.pages = [DummyPage(text)]

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False


def test_extract_invoice_data(monkeypatch):
    sample_text = """
Vendor: Polo Activity
Invoice Number: PA-12345
Invoice Date: 2024-08-10
Due Date: 2024-09-01
Subtotal: $100.00
Tax: $10.00
Total Due: $110.00
"""

    monkeypatch.setattr("app.extraction.pdfplumber.open", lambda _: DummyPDF(sample_text))

    data = extract_invoice_data(b"fake-pdf")

    assert data.vendor_name == "Polo Activity"
    assert data.invoice_number == "PA-12345"
    assert data.total == "110.00"
