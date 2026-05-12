from __future__ import annotations

import hashlib
import re

from adapters.fns import FNSClient
from core.frontmatter import build_note


def _safe_slug(s: str) -> str:
    s = re.sub(r'[<>:"/\\|?*\x00-\x1f]', " ", s or "")
    s = re.sub(r"[\s,，.。!！?？;；:]+", "_", s).strip("_")
    return s[:80]


async def publish_to_obsidian(article, policy):
    slug = _safe_slug(article.title) or hashlib.md5(article.url.encode()).hexdigest()[:10]
    folder = (policy.fns_folder or "Clippings").strip("/")
    path = f"{folder}/{slug}.md" if folder else f"{slug}.md"
    client = FNSClient()
    try:
        await client.write_note(path, build_note(article))
        article.fns_path = path
    except Exception:
        # Keep pipeline useful in local/dev environments without FNS.
        article.fns_path = None
    return article
