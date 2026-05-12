from __future__ import annotations

import re

from fastapi import APIRouter, Header, HTTPException, Request

from adapters.redis_queue import enqueue
from adapters.tg_bot import send_message
from config import CONFIG
from core.models import ClipJob
from db.schema import insert_job

router = APIRouter(tags=["telegram"])


@router.post("/webhook/tg")
async def telegram_webhook(request: Request, x_telegram_bot_api_secret_token: str | None = Header(default=None)):
    expected = CONFIG.get("tg_bot_webhook_secret")
    if expected and x_telegram_bot_api_secret_token != expected:
        raise HTTPException(401, "Invalid Telegram secret token")
    update = await request.json()
    message = update.get("message") or {}
    text = message.get("text") or ""
    user_id = str((message.get("from") or {}).get("id") or "")
    allowed = [x.strip() for x in str(CONFIG.get("allowed_user_ids") or "").split(",") if x.strip()]
    if allowed and user_id not in allowed:
        return {"ok": True}
    urls = re.findall(r"https?://\S+", text)
    if not urls:
        return {"ok": True}
    tags = [p.lstrip("#") for p in text.split() if p.startswith("#")]
    chat_id = str((message.get("chat") or {}).get("id") or "")
    job = ClipJob(url=urls[0], tags=tags, source="telegram", reply_chat_id=chat_id, reply_message_id=message.get("message_id"))
    insert_job(job)
    await enqueue(job)
    await send_message(f"已入队\nJob: {job.id}", chat_id=chat_id)
    return {"ok": True, "job_id": job.id}
