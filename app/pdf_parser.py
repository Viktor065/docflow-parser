import logging
from typing import Any

from pdf2image import convert_from_bytes
from PIL import Image

try:
    from docling.datamodel.base_models import InputFormat
    from docling.document_extractor import DocumentExtractor

    _DOCLING_AVAILABLE = True
except ImportError:  # pragma: no cover
    _DOCLING_AVAILABLE = False

logger = logging.getLogger(__name__)


def pdf_to_images(pdf_bytes: bytes, dpi: int = 200) -> list[Image.Image]:
    return convert_from_bytes(pdf_bytes, dpi=dpi)


def extract_with_docling(source: bytes | str, template: type) -> dict[str, Any]:
    if not _DOCLING_AVAILABLE:  # pragma: no cover
        raise RuntimeError("docling is not installed")
    extractor = DocumentExtractor(allowed_formats=[InputFormat.PDF, InputFormat.IMAGE])
    result = extractor.extract(source=source, template=template)
    merged: dict[str, Any] = {}
    for page in result.pages:
        merged.update(page.extracted_data or {})
    return merged
