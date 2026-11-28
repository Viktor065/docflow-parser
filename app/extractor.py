import io
import logging
import re
from typing import Any, Dict, Optional

import pytesseract
from PIL import Image

from app.llm_extractor import LLMExtractionConfig, LLMExtractor
from app.schemas import BankDocumentFields

logger = logging.getLogger(__name__)

_llm: Optional[LLMExtractor] = None
_llm_init_failed = False


def ocr_image(image_bytes: bytes) -> str:  # pragma: no cover
    image = Image.open(io.BytesIO(image_bytes))
    return pytesseract.image_to_string(image, lang="rus+eng")


def extract_with_rules(text: str) -> Dict[str, Any]:
    fields: Dict[str, Any] = {}

    fio = re.search(r"ФИО[:\s]+([А-ЯЁ][а-яё]+\s+[А-ЯЁ][а-яё]+\s+[А-ЯЁ][а-яё]+)", text)
    if fio:
        fields["fio"] = {"value": fio.group(1), "confidence": 0.90}

    date = re.search(r"\b(\d{2}\.\d{2}\.\d{4})\b", text)
    if date:
        fields["date"] = {"value": date.group(1), "confidence": 0.85}

    amount = re.search(r"(\d[\d\s]*[.,]\d{2})\s*(?:руб|₽|RUB)", text, re.IGNORECASE)
    if amount:
        fields["amount"] = {"value": amount.group(1).replace(" ", ""), "confidence": 0.80}

    account = re.search(r"\b(\d{20})\b", text)
    if account:
        fields["account"] = {"value": account.group(1), "confidence": 0.95}

    return fields


def _get_llm() -> Optional[LLMExtractor]:
    global _llm, _llm_init_failed
    if _llm_init_failed:
        return None
    if _llm is None:
        try:
            _llm = LLMExtractor()
            _llm.init(LLMExtractionConfig())
        except Exception:
            logger.exception("vLLM init failed; falling back to rules only")
            _llm_init_failed = True
            return None
    return _llm


def llm_extract(text: str) -> Dict[str, Any]:
    llm = _get_llm()
    if llm is None:
        return {}
    try:
        results = llm.extract_batch([text], BankDocumentFields)
        raw = results[0]
        return {
            k: {"value": str(v), "confidence": 0.92}
            for k, v in raw.items()
            if v is not None
        }
    except Exception:
        logger.exception("LLM extraction failed, falling back to rules")
        return {}


def extract_fields(text: str) -> Dict[str, Any]:
    rules = extract_with_rules(text)
    llm = llm_extract(text)
    return {**rules, **llm}
