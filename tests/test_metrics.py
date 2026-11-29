from unittest.mock import patch

from fastapi.testclient import TestClient

from app.main import app
from app.metrics import track_latency

client = TestClient(app)


@patch("app.main.ocr_image", return_value="ФИО: Иванов Иван Иванович\nДата: 15.03.2024")
def test_metrics(mock_ocr):
    client.post("/extract", files={"file": ("x.png", b"fake", "image/png")})
    r = client.get("/metrics")
    assert r.status_code == 200
    for name in (
        "docflow_requests_total",
        "docflow_latency_seconds",
        "docflow_quality_score",
        "docflow_fields_extracted_total",
    ):
        assert name in r.text


def test_track_latency_returns_value():
    @track_latency("unit-test")
    def add(a, b):
        return a + b

    assert add(2, 3) == 5
