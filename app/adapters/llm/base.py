from typing import Protocol
from core.models import LLMResult


class LLMProvider(Protocol):
    async def enhance(self, content: str, hint: dict) -> LLMResult: ...
