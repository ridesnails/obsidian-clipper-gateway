from __future__ import annotations

from core.markdown import html_to_markdown, reading_time_min, title_from_html, word_count


async def convert_to_md(article, policy):
    article.title = title_from_html(article.raw_html, article.title)
    article.markdown = html_to_markdown(article.raw_html)
    article.word_count = word_count(article.markdown)
    article.reading_time_min = reading_time_min(article.markdown)
    return article
