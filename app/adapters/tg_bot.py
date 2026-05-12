from __future__ import annotations

import httpx

from config import CONFIG


async def send_message(text: str, chat_id: str | None = None, parse_mode: str | None = None) -> None:
    token = CONFIG.get("tg_notify_bot_token") or CONFIG.get("telegram_token")
    target = chat_id or CONFIG.get("tg_notify_chat_id") or CONFIG.get("telegram_chat_id")
    if not token or not target:
        return
    payload = {"chat_id": target, "text": text}
    if parse_mode:
        payload["parse_mode"] = parse_mode
    async with httpx.AsyncClient(timeout=20) as client:
        await client.post(f"https://api.telegram.org/bot{token}/sendMessage", json=payload)
