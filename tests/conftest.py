import shutil
from pathlib import Path

import pytest

FIXTURE = Path(__file__).parent / "fixtures" / "sample_bank_doc.pdf"


@pytest.fixture(scope="session")
def sample_pdf_bytes() -> bytes:
    if not shutil.which("tesseract"):
        pytest.skip("tesseract not installed")
    if not shutil.which("pdfinfo"):
        pytest.skip("poppler-utils not installed")
    if not FIXTURE.exists():
        from tests.fixtures.generate import main as gen

        gen()
    return FIXTURE.read_bytes()
