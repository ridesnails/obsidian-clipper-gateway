from __future__ import annotations

from adapters.llm.openai import OpenAIProvider


def get_provider(name: str | None = None):
    # MVP uses OpenAI-compatible API with safe local fallback.
    return OpenAIProvider()
