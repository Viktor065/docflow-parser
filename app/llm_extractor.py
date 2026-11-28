import json
import logging
import time
from typing import Any, Dict, List, Optional

from pydantic import BaseModel

try:
    from vllm import LLM, SamplingParams
    from vllm.sampling_params import GuidedDecodingParams

    _VLLM_AVAILABLE = True
except ImportError:  # pragma: no cover
    _VLLM_AVAILABLE = False

logger = logging.getLogger(__name__)


class LLMExtractionConfig(BaseModel):
    model_name: str = "Qwen/Qwen2.5-7B-Instruct"
    max_model_len: int = 4096
    temperature: float = 0.0


class LLMExtractor:
    _instance: Optional["LLMExtractor"] = None
    _engine: Any = None

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def init(self, config: LLMExtractionConfig) -> None:
        if not _VLLM_AVAILABLE:  # pragma: no cover
            raise RuntimeError("vllm is not installed")
        if self._engine is None:
            logger.info("Loading vLLM model: %s", config.model_name)
            self._engine = LLM(
                model=config.model_name,
                max_model_len=config.max_model_len,
                enable_prefix_caching=True,
            )
            self._config = config

    def extract_batch(self, texts: List[str], schema: type[BaseModel]) -> List[Dict[str, Any]]:
        if self._engine is None:  # pragma: no cover
            raise RuntimeError("LLMExtractor.init() must be called first")

        json_schema = schema.model_json_schema()
        guided = GuidedDecodingParams(json=json_schema)
        sampling = SamplingParams(
            guided_decoding=guided,
            temperature=self._config.temperature,
            max_tokens=1024,
        )
        prompts = [self._build_prompt(t, json_schema) for t in texts]

        t0 = time.perf_counter()
        outputs = self._engine.generate(prompts, sampling)
        elapsed = time.perf_counter() - t0

        _inc_llm_metrics(
            prompt_tokens=sum(len(o.prompt_token_ids) for o in outputs),
            completion_tokens=sum(len(o.outputs[0].token_ids) for o in outputs),
        )

        logger.info("vLLM batch n=%d elapsed=%.2fs", len(texts), elapsed)

        results: List[Dict[str, Any]] = []
        for out in outputs:
            raw = out.outputs[0].text
            try:
                results.append(json.loads(raw))
            except json.JSONDecodeError:
                logger.warning("Invalid JSON: %s", raw[:200])
                results.append({})
        return results

    @staticmethod
    def _build_prompt(text: str, schema: Dict[str, Any]) -> str:
        return (
            "Извлеки поля из банковского документа. "
            f"Верни строго JSON по схеме: {json.dumps(schema, ensure_ascii=False)}.\n\n"
            f"Текст документа:\n{text}\n\nJSON:"
        )


def _inc_llm_metrics(prompt_tokens: int, completion_tokens: int) -> None:
    try:
        from app.metrics import LLM_COST, LLM_TOKENS
    except ImportError:
        return
    LLM_TOKENS.labels(kind="prompt").inc(prompt_tokens)
    LLM_TOKENS.labels(kind="completion").inc(completion_tokens)
    LLM_COST.inc((prompt_tokens + completion_tokens) / 1000 * 0.0001)
