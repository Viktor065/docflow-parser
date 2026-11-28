from typing import Dict, Optional

from pydantic import BaseModel


class ExtractedField(BaseModel):
    value: Optional[str] = None
    confidence: float = 0.0


class ExtractionResult(BaseModel):
    document_type: Optional[str] = "unknown"
    fields: Dict[str, ExtractedField]


class BankDocumentFields(BaseModel):
    fio: Optional[str] = None
    date: Optional[str] = None
    amount: Optional[float] = None
    account: Optional[str] = None
