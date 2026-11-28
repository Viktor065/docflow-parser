from unittest.mock import patch
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_wrong_type():
    r = client.post("/extract", files={"file": ("x.txt", b"hi", "text/plain")})
    assert r.status_code == 400


def test_empty():
    r = client.post("/extract", files={"file": ("x.png", b"", "image/png")})
    assert r.status_code == 400


@patch("app.main.ocr_image",
       return_value="ФИО: Иванов Иван Иванович\nСчет: 40817810099910004312\nДата: 15.03.2024")
def test_ok(mock_ocr):
    r = client.post("/extract", files={"file": ("x.png", b"fake", "image/png")})
    assert r.status_code == 200
    assert r.json()["fields"]["account"]["value"] == "40817810099910004312"


@patch("app.main.ocr_image", side_effect=RuntimeError("boom"))
def test_ocr_fail(mock_ocr):
    r = client.post("/extract", files={"file": ("x.png", b"fake", "image/png")})
    assert r.status_code == 422
