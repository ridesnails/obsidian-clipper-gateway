from __future__ import annotations

from config import CONFIG
from adapters.cookiecloud import CookieCloudClient
from adapters.single_file import fetch_html as fetch_with_single_file
from core.markdown import title_from_html


async def fetch_html(article, policy):
    article.auth_required = bool(policy.needs_login)
    if article.raw_html:
        article.title = article.title or title_from_html(article.raw_html)
        return article
    cookies = []
    localstorage = {}
    if policy.needs_login:
        client = CookieCloudClient(CONFIG.get("cookiecloud_host"), CONFIG.get("cookiecloud_uuid"), CONFIG.get("cookiecloud_password"))
        cookies = await client.get_cookies_for_domain(article.domain)
        if policy.needs_localstorage:
            localstorage = await client.get_localstorage(article.domain)
    article.raw_html = await fetch_with_single_file(article.url, policy, cookies=cookies, localstorage=localstorage)
    article.title = title_from_html(article.raw_html, article.title)
    return article
