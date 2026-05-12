from __future__ import annotations

from config import CONFIG


async def publish_telegraph(article, policy):
    if article.auth_required or not policy.publish_telegraph or not CONFIG.get("telegraph_token"):
        article.telegraph_url = None
        return article
    try:
        from telegraph import Telegraph
        th = Telegraph(access_token=CONFIG.get("telegraph_token"))
        page = th.create_page(title=article.title[:256], html_content=article.telegraph_html, author_name=CONFIG.get("telegraph_author") or "", author_url=CONFIG.get("telegraph_author_url") or None)
        article.telegraph_url = page.get("url")
    except Exception:
        article.telegraph_url = None
    return article
