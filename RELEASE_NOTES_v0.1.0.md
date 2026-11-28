# v0.1.0 — MVP DocFlow Parser

Первый публичный релиз.

## Возможности

- POST /extract (FastAPI): PNG/JPEG/PDF, OCR (pytesseract, rus+eng)
- PDF: Docling DocumentExtractor + fallback постраничного OCR
- Гибридное извлечение: правила + LLM-слой (vLLM, batch, guided JSON)
- Метрики Prometheus (/metrics): latency, quality, cost, счётчики полей

## Инфраструктура

- Dockerfile с tesseract-ocr-rus и poppler-utils
- GitHub Actions CI + Release workflow (build + push GHCR + SBOM)
- pre-commit (ruff + hooks)
- Coverage >= 75%

## Roadmap

- Алерты Prometheus/Alertmanager
- Кэш по хэшу документа
- Очередь (Celery/Kafka)
