import pytest

import app.extractor as extractor
from app.llm_extractor import LLMExtractionConfig, LLMExtractor, _inc_llm_metrics
from app.metrics import LLM_COST, LLM_TOKENS
from app.schemas import BankDocumentFields


def test_config_defaults():
    cfg = LLMExtractionConfig()
    assert cfg.model_name == "Qwen/Qwen2.5-7B-Instruct"
    assert cfg.temperature == 0.0


def test_singleton_instance():
    assert LLMExtractor() is LLMExtractor()


def test_build_prompt_contains_schema():
    prompt = LLMExtractor._build_prompt("текст", {"type": "object"})
    assert "текст" in prompt
    assert '"type": "object"' in prompt


def test_inc_llm_metrics_updates_counters():
    before_tokens = LLM_TOKENS.labels(kind="prompt")._value.get()
    before_cost = LLM_COST._value.get()
    _inc_llm_metrics(prompt_tokens=100, completion_tokens=50)
    assert LLM_TOKENS.labels(kind="prompt")._value.get() == before_tokens + 100
    assert LLM_COST._value.get() > before_cost


def test_extract_batch_requires_init():
    with pytest.raises(RuntimeError, match="init"):
        LLMExtractor().extract_batch(["x"], BankDocumentFields)


def test_get_llm_returns_none_when_init_fails(monkeypatch):
    class BrokenLLM:
        def init(self, config):
            raise RuntimeError("no gpu")

    monkeypatch.setattr(extractor, "_llm", None)
    monkeypatch.setattr(extractor, "_llm_init_failed", False)
    monkeypatch.setattr(extractor, "LLMExtractor", BrokenLLM)

    assert extractor._get_llm() is None
    assert extractor._llm_init_failed is True
    # Second call short-circuits on the cached failure flag.
    assert extractor._get_llm() is None


def test_get_llm_returns_instance_after_successful_init(monkeypatch):
    class WorkingLLM:
        def init(self, config):
            self.config = config

    monkeypatch.setattr(extractor, "_llm", None)
    monkeypatch.setattr(extractor, "_llm_init_failed", False)
    monkeypatch.setattr(extractor, "LLMExtractor", WorkingLLM)

    assert isinstance(extractor._get_llm(), WorkingLLM)


def test_llm_extract_parses_results(monkeypatch):
    class FakeLLM:
        def extract_batch(self, texts, schema):
            return [{"fio": "Петров П.П.", "date": None}]

    monkeypatch.setattr(extractor, "_get_llm", lambda: FakeLLM())
    result = extractor.llm_extract("текст")
    assert result == {"fio": {"value": "Петров П.П.", "confidence": 0.92}}


def test_llm_extract_swallows_errors(monkeypatch):
    class ExplodingLLM:
        def extract_batch(self, texts, schema):
            raise RuntimeError("model crashed")

    monkeypatch.setattr(extractor, "_get_llm", lambda: ExplodingLLM())
    assert extractor.llm_extract("текст") == {}
