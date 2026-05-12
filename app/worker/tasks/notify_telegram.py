from __future__ import annotations

from adapters.tg_bot import send_message


async def notify_telegram(article, policy):
    if not policy.notify_telegram:
        return article
    text = (
        f"新的网页剪藏\n\n"
        f"{article.title}\n\n"
        f"{article.summary}\n\n"
        f"Tags: {' '.join('#' + str(t) for t in article.tags)}\n"
        f"URL: {article.url}\n"
        f"Snapshot: {article.snapshot_url or article.snapshot_key or ''}\n"
    )
    if article.telegraph_url:
        text += f"Telegraph: {article.telegraph_url}\n"
    await send_message(text)
    return article
