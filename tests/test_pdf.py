from unittest.mock import patch

from fastapi.testclient import TestClient
from PIL import Image

from app.main import _img_to_bytes, app

client = TestClient(app)


def test_img_to_bytes_returns_png():
    data = _img_to_bytes(Image.new("RGB", (16, 16), "white"))
    assert data.startswith(b"\x89PNG\r\n\x1a\n")


@patch(
    "app.main.extract_with_docling",
    return_value={"fio": "Иванов И.И.", "account": "40817810099910004312"},
)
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
