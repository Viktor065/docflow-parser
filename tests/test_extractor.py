from unittest.mock import patch

from app.extractor import extract_fields, extract_with_rules

SAMPLE_TEXT = (
    "\nФИО: Иванов Иван Иванович\n"
    "Дата: 15.03.2024\n"
    "Сумма: 12 345,67 руб\n"
    "Счет: 40817810099910004312\n"
)


def test_fio():
    assert extract_with_rules(SAMPLE_TEXT)["fio"]["value"] == "Иванов Иван Иванович"


def test_date():
    assert extract_with_rules(SAMPLE_TEXT)["date"]["value"] == "15.03.2024"


def test_amount():
    assert extract_with_rules(SAMPLE_TEXT)["amount"]["value"] == "12345,67"


def test_account():
    assert extract_with_rules(SAMPLE_TEXT)["account"]["value"] == "40817810099910004312"


def test_empty():
    assert extract_with_rules("") == {}


@patch("app.extractor.llm_extract", return_value={})
def test_rules_only(mock_llm):
    fields = extract_fields(SAMPLE_TEXT)
    assert "fio" in fields and "account" in fields


@patch(
    "app.extractor.llm_extract", return_value={"fio": {"value": "Петров П.П.", "confidence": 0.92}}
)
def test_llm_overrides(mock_llm):
    assert extract_fields(SAMPLE_TEXT)["fio"]["value"] == "Петров П.П."
