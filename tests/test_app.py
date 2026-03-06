from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_home_page():
    response = client.get("/")
    assert response.status_code == 200
    assert "Invoice" in response.text


def test_reject_non_pdf():
    response = client.post(
        "/convert",
        files={"file": ("bad.txt", b"notpdf", "text/plain")},
    )
    assert response.status_code == 400
