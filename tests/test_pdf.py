from unittest.mock import patch
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


@patch("app.main.extract_with_docling",
       return_value={"fio": "Иванов И.И.", "account": "40817810099910004312"})
def test_docling_path(mock_extract):
    r = client.post("/extract", files={"file": ("doc.pdf", b"%PDF-1.4", "application/pdf")})
    assert r.status_code == 200
    assert r.json()["fields"]["fio"]["value"] == "Иванов И.И."


@patch("app.main.extract_with_docling", side_effect=RuntimeError("down"))
@patch("app.main.pdf_to_images", return_value=[])
def test_fallback(mock_imgs, mock_docling):
    r = client.post("/extract", files={"file": ("doc.pdf", b"%PDF-1.4", "application/pdf")})
    assert r.status_code == 200
    assert r.json()["fields"] == {}
