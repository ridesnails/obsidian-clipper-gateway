from __future__ import annotations

from bs4 import BeautifulSoup


async def extract_and_rehost(article, policy):
    # MVP sanitizer: keep existing image URLs, strip srcset/data-src/loading for safer Markdown/Telegraph conversion.
    soup = BeautifulSoup(article.raw_html or "", "html.parser")
    for img in soup.find_all("img"):
        src = img.get("src") or img.get("data-src")
        if src:
            img["src"] = src
        for attr in ("srcset", "data-src", "loading"):
            img.attrs.pop(attr, None)
    article.raw_html = str(soup)
    return article
