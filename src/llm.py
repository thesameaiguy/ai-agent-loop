"""
LLM client layer.

Engineering note (interview talking point):
The agent loop NEVER talks to the SDK directly. It talks to this thin
interface. Why this matters:
  1. Swappable providers — point at OpenAI/Gemini/local by writing one class.
  2. Centralized retries — transient 429/500s are handled here, once.
  3. Observability — every call is logged with token usage and cost.
This boundary is exactly what hiring managers mean by "production-grade".
"""

from __future__ import annotations

import logging
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any

from .config import settings

logger = logging.getLogger("agent.llm")


@dataclass
class LLMResponse:
    """Normalized response so the agent never sees provider-specific shapes."""
    content: list[dict[str, Any]]      # raw content blocks (text / tool_use)
    stop_reason: str
    input_tokens: int = 0
    output_tokens: int = 0


@dataclass
class UsageTracker:
    """Running tally of tokens. Cost control is a first-class concern, not
    an afterthought — an agent loop can silently 10x your bill."""
    input_tokens: int = 0
    output_tokens: int = 0
    calls: int = 0

    def add(self, resp: LLMResponse) -> None:
        self.input_tokens += resp.input_tokens
        self.output_tokens += resp.output_tokens
        self.calls += 1

    def summary(self) -> dict[str, int]:
        return {
            "calls": self.calls,
            "input_tokens": self.input_tokens,
            "output_tokens": self.output_tokens,
        }


class LLMClient(ABC):
    """Abstract boundary. Implement once per provider."""

    @abstractmethod
    def complete(
        self,
        system: str,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]] | None = None,
    ) -> LLMResponse:
        ...


class AnthropicClient(LLMClient):
    def __init__(self, usage: UsageTracker | None = None) -> None:
        # Imported lazily so the rest of the project (and the test suite)
        # can run without the SDK installed.
        import anthropic

        if not settings.api_key:
            raise RuntimeError(
                "ANTHROPIC_API_KEY is not set. Copy .env.example to .env "
                "and add your key."
            )
        self._client = anthropic.Anthropic(api_key=settings.api_key)
        self.usage = usage or UsageTracker()

    def complete(
        self,
        system: str,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]] | None = None,
    ) -> LLMResponse:
        last_err: Exception | None = None
        for attempt in range(settings.max_retries):
            try:
                kwargs: dict[str, Any] = {
                    "model": settings.model,
                    "max_tokens": settings.max_tokens,
                    "temperature": settings.temperature,
                    "system": system,
                    "messages": messages,
                }
                if tools:
                    kwargs["tools"] = tools

                raw = self._client.messages.create(**kwargs)

                resp = LLMResponse(
                    content=[block.model_dump() for block in raw.content],
                    stop_reason=raw.stop_reason or "end_turn",
                    input_tokens=raw.usage.input_tokens,
                    output_tokens=raw.usage.output_tokens,
                )
                self.usage.add(resp)
                logger.info(
                    "llm_call ok stop=%s in=%d out=%d",
                    resp.stop_reason, resp.input_tokens, resp.output_tokens,
                )
                return resp

            except Exception as err:  # noqa: BLE001 - we re-raise after retries
                last_err = err
                delay = settings.retry_base_delay * (2 ** attempt)
                logger.warning(
                    "llm_call failed (attempt %d/%d): %s — retrying in %.1fs",
                    attempt + 1, settings.max_retries, err, delay,
                )
                time.sleep(delay)

        raise RuntimeError(f"LLM call failed after retries: {last_err}")
