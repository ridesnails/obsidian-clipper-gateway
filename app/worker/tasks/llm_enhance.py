from __future__ import annotations

from adapters.llm import get_provider


async def llm_enhance(article, policy):
    provider = get_provider(policy.llm_provider)
    hint = {"title": article.title, "domain": article.domain, "tags": article.tags, "language": article.language}
    result = await provider.enhance(article.markdown, hint)
    article.clean_markdown = result.clean_markdown
    article.telegraph_html = result.telegraph_html
    article.summary = result.summary
    merged_tags = list(dict.fromkeys((policy.tags_prepend or []) + (article.tags or []) + result.tags))
    article.tags = merged_tags[:12]
    article.key_points = result.key_points
    article.language = result.language
    article.reading_time_min = result.reading_time_min or article.reading_time_min
    article.llm_provider = policy.llm_provider
    return article
