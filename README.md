# Invoice Creation App

A secure, lightweight FastAPI app that converts a PDF invoice (for example from Polo Activity) into an Excel payment voucher template.

## Features

- Drag-and-drop PDF upload web interface.
- Strict file validation (`application/pdf` only, max 8MB).
- In-memory processing (no invoice persistence to disk).
- Structured extraction of common invoice fields:
  - Vendor name
  - Invoice number
  - Invoice date
  - Due date
  - Subtotal
  - Tax
  - Total
- Auto-fill into an Excel payment voucher template (`.xlsx`) and immediate download.

## Security & performance decisions

- **No database** by default to minimize attack surface.
- **No shelling out** to external binaries for PDF parsing.
- **Input constraints** to reduce abuse risk (size and content-type checks).
- **Template reuse** to avoid repeated workbook creation overhead.
- **Simple architecture** suitable for a small DigitalOcean droplet.

## Run locally (macOS Terminal compatible)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Open: <http://localhost:8000>

## Run on DigitalOcean droplet

```bash
git clone <your-repo-url>
cd Invoice-creation
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

For production, put behind Nginx with TLS and run with a process manager (`systemd`) and multiple Uvicorn workers.

## Tests

```bash
pytest -q
```

## Template customization

Default template path:

- `templates/payment_voucher_template.xlsx`

If missing, it is generated automatically on first conversion.
