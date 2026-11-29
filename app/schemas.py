from pydantic import BaseModel


class ExtractedField(BaseModel):
    value: str | None = None
    confidence: float = 0.0


class ExtractionResult(BaseModel):
    document_type: str | None = "unknown"
    fields: dict[str, ExtractedField]


class BankDocumentFields(BaseModel):
    fio: str | None = None
    date: str | None = None
    amount: float | None = None
    account: str | None = None
