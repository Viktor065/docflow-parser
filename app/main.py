import io
import logging
import time

from fastapi import FastAPI, File, HTTPException, UploadFile
from PIL import Image

from app.extractor import extract_fields, ocr_image
from app.metrics import (
    FIELDS_EXTRACTED, LATENCY, QUALITY_SCORE, REQUEST_COUNT, metrics_endpoint,
)
from app.pdf_parser import extract_with_docling, pdf_to_images
from app.schemas import BankDocumentFields, ExtractedField, ExtractionResult

logger = logging.getLogger(__name__)
app = FastAPI(title="DocFlow Parser", version="0.2.0")
ALLOWED_TYPES = {"image/png", "image/jpeg", "application/pdf"}


def _img_to_bytes(img: Image.Image) -> bytes:
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def _fields_from_structured(structured: dict) -> dict:
    return {k: ExtractedField(value=str(v), confidence=0.9)
            for k, v in structured.items() if v is not None}


def _fields_from_text(text: str) -> dict:
    raw = extract_fields(text)
    return {k: ExtractedField(**v) for k, v in raw.items()}


@app.get("/metrics")
async def metrics():
    return metrics_endpoint()


@app.post("/extract", response_model=ExtractionResult)
async def extract(file: UploadFile = File(...)) -> ExtractionResult:
    t0 = time.perf_counter()
    status = "ok"
    try:
        if file.content_type not in ALLOWED_TYPES:
            raise HTTPException(400, "Only PNG/JPEG/PDF supported")
        data = await file.read()
        if not data:
            raise HTTPException(400, "Empty file")

        if file.content_type == "application/pdf":
            structured = None
            try:
                structured = extract_with_docling(data, BankDocumentFields)
            except Exception:
                logger.warning("Docling failed", exc_info=True)
            if structured:
                result = ExtractionResult(document_type="bank_document",
                                          fields=_fields_from_structured(structured))
            else:
                text = "\n".join(ocr_image(_img_to_bytes(i)) for i in pdf_to_images(data))
                result = ExtractionResult(document_type="unknown",
                                          fields=_fields_from_text(text))
        else:
            try:
                text = ocr_image(data)
            except Exception as e:
                raise HTTPException(422, f"OCR failed: {e}") from e
            result = ExtractionResult(document_type="unknown",
                                      fields=_fields_from_text(text))

        if result.fields:
            avg = sum(f.confidence for f in result.fields.values()) / len(result.fields)
            QUALITY_SCORE.set(avg)
        for name in result.fields:
            FIELDS_EXTRACTED.labels(field=name).inc()
        return result
    except HTTPException:
        status = "client_error"
        raise
    except Exception:
        status = "server_error"
        raise
    finally:
        LATENCY.labels(stage="total").observe(time.perf_counter() - t0)
        REQUEST_COUNT.labels(endpoint="/extract", status=status).inc()
