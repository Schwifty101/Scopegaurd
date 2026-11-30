"""Thin Groq LLM client + local fastembed embeddings with token/cost logging."""
from __future__ import annotations

import json
import os
import time
from typing import TypeVar

from groq import Groq
from pydantic import BaseModel

T = TypeVar("T", bound=BaseModel)

# Approximate USD per 1M tokens (input, output) for Groq models used in cost reporting.
MODEL_PRICING: dict[str, tuple[float, float]] = {
    "openai/gpt-oss-120b": (0.15, 0.75),
    "openai/gpt-oss-20b": (0.10, 0.50),
    "qwen/qwen3.8-27b": (0.20, 0.60),
}

_groq_client: Groq | None = None
_embedder = None


def get_groq_client() -> Groq:
    global _groq_client
    if _groq_client is None:
        api_key = os.getenv("GROQ_API_KEY", "").strip()
        if not api_key:
            raise RuntimeError("GROQ_API_KEY is not set")
        _groq_client = Groq(api_key=api_key)
    return _groq_client


def get_embedder():
    global _embedder
    if _embedder is None:
        from fastembed import TextEmbedding

        _embedder = TextEmbedding(model_name="BAAI/bge-small-en-v1.5")
    return _embedder


def embed_texts(texts: list[str]) -> list[list[float]]:
    if not texts:
        return []
    embedder = get_embedder()
    return [vec.tolist() for vec in embedder.embed(texts)]


def estimate_cost(model: str, input_tokens: int, output_tokens: int) -> float:
    in_price, out_price = MODEL_PRICING.get(model, (0.59, 0.79))
    return (input_tokens * in_price + output_tokens * out_price) / 1_000_000.0


def call_json_llm(
    stage: str,
    system_prompt: str,
    user_prompt: str,
    response_model: type[T],
    model: str | None = None,
    temperature: float = 0.0,
    max_retries: int = 3,
    log_to_db: bool = True,
) -> tuple[T, dict[str, float | int | str]]:
    """Call Groq with JSON output, validate into response_model, and return (parsed, metrics)."""
    chosen_model = model or os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
    schema_hint = json.dumps(response_model.model_json_schema())
    full_system = (
        f"{system_prompt}\n\n"
        f"Respond ONLY with a single valid JSON object matching this JSON Schema:\n{schema_hint}"
    )

    client = get_groq_client()
    last_err: Exception | None = None

    for attempt in range(max_retries):
        t0 = time.perf_counter()
        try:
            resp = client.chat.completions.create(
                model=chosen_model,
                temperature=temperature,
                response_format={"type": "json_object"},
                messages=[
                    {"role": "system", "content": full_system},
                    {"role": "user", "content": user_prompt},
                ],
            )
            latency_ms = int((time.perf_counter() - t0) * 1000)
            content = resp.choices[0].message.content or "{}"
            parsed = response_model.model_validate_json(content)

            usage = resp.usage
            in_tok = int(getattr(usage, "prompt_tokens", 0) or 0)
            out_tok = int(getattr(usage, "completion_tokens", 0) or 0)
            cost_usd = estimate_cost(chosen_model, in_tok, out_tok)

            if log_to_db:
                from db import log_llm_call

                log_llm_call(stage, chosen_model, in_tok, out_tok, latency_ms, cost_usd)

            metrics = {
                "model": chosen_model,
                "input_tokens": in_tok,
                "output_tokens": out_tok,
                "latency_ms": latency_ms,
                "cost_usd": cost_usd,
            }
            return parsed, metrics
        except Exception as exc:
            last_err = exc
            if attempt < max_retries - 1:
                time.sleep(1.5 * (2**attempt))

    raise RuntimeError(f"Groq call failed at stage '{stage}' after {max_retries} attempts: {last_err}") from last_err
