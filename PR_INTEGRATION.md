## feature/integration: PDF + vLLM + Prometheus

Объединяет три ветки в v0.2.0.

- feat(pdf): pdf2image + Docling, fallback OCR, poppler-utils
- feat(llm): LLMExtractor с batch, guided JSON, prefix caching, fallback
- feat(metrics): /metrics, docker-compose + prometheus, integration test

Конфликты решены в main.py, extractor.py, requirements.txt, Dockerfile.
