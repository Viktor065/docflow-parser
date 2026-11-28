from unittest.mock import patch
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


@patch("app.main.extract_with_docling", side_effect=RuntimeError("unavailable"))
def test_integration_ocr(mock_docling, sample_pdf_bytes):
    r = client.post("/extract",
                    files={"file": ("doc.pdf", sample_pdf_bytes, "application/pdf")})
    assert r.status_code == 200
    fields = r.json()["fields"]
    assert fields["account"]["value"] == "40817810099910004312"


@patch("app.main.extract_with_docling",
       return_value={"account": "40817810099910004312", "date": "15.03.2024"})
def test_integration_docling(mock_docling, sample_pdf_bytes):
    r = client.post("/extract",
                    files={"file": ("doc.pdf", sample_pdf_bytes, "application/pdf")})
    assert r.status_code == 200
    assert r.json()["document_type"] == "bank_document"
