from __future__ import annotations

from datetime import datetime, timezone

from adapters.r2 import upload_text


async def store_snapshot(article, policy):
    now = datetime.now(timezone.utc)
    key = f"archive/{now:%Y/%m}/{article.job_id}.html"
    article.snapshot_key = f"r2://{key}"
    article.snapshot_url = await upload_text(article.raw_html, key, "text/html; charset=utf-8")
    return article
