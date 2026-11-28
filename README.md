# DocFlow Parser

MVP-сервис извлечения полей из банковских документов: OCR + правила + LLM + Prometheus.

## Возможности

- POST /extract: PNG/JPEG/PDF, OCR (pytesseract, rus+eng)
- PDF: Docling + fallback на постраничный OCR
- Гибрид: правила + LLM (vLLM, batch, guided JSON) с fallback
- Метрики Prometheus: latency, quality, cost
- GET /metrics

## Запуск

    docker build -t docflow-parser .
    docker run -p 8000:8000 docflow-parser

Swagger: http://localhost:8000/docs

## API

    curl -X POST http://localhost:8000/extract -F "file=@document.pdf"

## Локальный стек

    docker compose up --build

app: http://localhost:8000
prometheus: http://localhost:9090

## Разработка

    pip install -r requirements-dev.txt
    python tests/fixtures/generate.py
    pytest
    ruff check . && ruff format --check .

## Релиз

    git tag -a v0.1.0 -m "v0.1.0"
    git push origin v0.1.0

Workflow создаёт GitHub Release и пушит образ в GHCR.
