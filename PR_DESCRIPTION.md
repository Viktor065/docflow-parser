## MVP DocFlow Parser

Гибридный пайплайн OCR -> rules -> LLM/VLM с метриками Prometheus.

- POST /extract: PNG/JPEG/PDF, OCR, извлечение ФИО/даты/суммы/счёта
- PDF: Docling + fallback OCR
- LLM-слой: vLLM batch + guided JSON, fallback на правила
- Метрики: /metrics
- Тесты: unit + API + PDF + metrics + integration
- Инфра: Dockerfile, docker-compose, CI, ruff, pre-commit, coverage
