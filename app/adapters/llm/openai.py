from __future__ import annotations

import json

from config import CONFIG
from core.markdown import markdown_to_telegraph_html, reading_time_min
from core.models import LLMResult


class OpenAIProvider:
    def __init__(self, api_key: str | None = None, model: str | None = None):
        self.api_key = api_key or CONFIG.get("openai_api_key")
        self.base_url = CONFIG.get("openai_base_url")
        self.model = model or CONFIG.get("openai_model") or "gpt-4o-mini"

    async def enhance(self, content: str, hint: dict) -> LLMResult:
        if not self.api_key:
            return fallback_enhance(content, hint)
        try:
            from openai import AsyncOpenAI
            client = AsyncOpenAI(api_key=self.api_key, base_url=self.base_url)
            prompt = (
                "Return one JSON object with keys clean_markdown, telegraph_html, summary, "
                "key_points, tags, language, reading_time_min. Clean the article for a personal knowledge base."
            )
            resp = await client.chat.completions.create(
                model=self.model,
                messages=[{"role": "system", "content": prompt}, {"role": "user", "content": content[:120000]}],
                response_format={"type": "json_object"},
            )
            return LLMResult(**json.loads(resp.choices[0].message.content or "{}"))
        except Exception:
            return fallback_enhance(content, hint)


def fallback_enhance(content: str, hint: dict) -> LLMResult:
    text = content.strip()
    title = hint.get("title") or ""
    summary = " ".join(text.replace("\n", " ").split()[:60])
    tags = list(dict.fromkeys((hint.get("tags") or []) + ([hint.get("domain")] if hint.get("domain") else [])))[:6]
    return LLMResult(clean_markdown=text, telegraph_html=markdown_to_telegraph_html(text), summary=summary, key_points=[], tags=tags, language="unknown", reading_time_min=reading_time_min(text))
