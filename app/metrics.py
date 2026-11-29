import time
from collections.abc import Callable
from functools import wraps

from fastapi import Response
from prometheus_client import (
    CONTENT_TYPE_LATEST,
    Counter,
    Gauge,
    Histogram,
    generate_latest,
)

REQUEST_COUNT = Counter("docflow_requests_total", "Total requests", ["endpoint", "status"])
LATENCY = Histogram(
    "docflow_latency_seconds", "Latency", ["stage"], buckets=(0.1, 0.5, 1, 2, 5, 10, 30, 60)
)
LLM_COST = Counter("docflow_llm_cost_usd_total", "Estimated LLM cost (USD)")
LLM_TOKENS = Counter("docflow_llm_tokens_total", "Tokens", ["kind"])
QUALITY_SCORE = Gauge("docflow_quality_score", "Avg confidence")
FIELDS_EXTRACTED = Counter("docflow_fields_extracted_total", "Fields", ["field"])


def metrics_endpoint() -> Response:
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


def track_latency(stage: str) -> Callable:
    def decorator(fn: Callable) -> Callable:
        @wraps(fn)
        def wrapper(*args, **kwargs):
            t0 = time.perf_counter()
            try:
                return fn(*args, **kwargs)
            finally:
                LATENCY.labels(stage=stage).observe(time.perf_counter() - t0)

        return wrapper

    return decorator
