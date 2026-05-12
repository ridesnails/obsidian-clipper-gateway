from __future__ import annotations

import json
from datetime import datetime, timezone

from core.models import ProcessedArticle


def _yaml_str(value) -> str:
    if value is None:
        return '""'
    s = str(value).replace('\\', '\\\\').replace('"', '\\"').replace('\n', ' ')
    return f'"{s}"'


def build_frontmatter(article: ProcessedArticle) -> str:
    tags = ", ".join(_yaml_str(t) for t in article.tags)
    key_points = "".join(f"  - {_yaml_str(p)}\n" for p in article.key_points)
    clipped_at = article.created_at.astimezone(timezone.utc).isoformat()
    return (
        "---\n"
        f"title: {_yaml_str(article.title)}\n"
        f"url: {_yaml_str(article.url)}\n"
        f"domain: {_yaml_str(article.domain)}\n"
        f"snapshot: {_yaml_str(article.snapshot_key or '')}\n"
        f"snapshot_public: {_yaml_str(article.snapshot_url or '')}\n"
        f"telegraph: {_yaml_str(article.telegraph_url or '')}\n"
        f"clipped_at: {clipped_at}\n"
        f"source: {_yaml_str(article.source)}\n"
        f"auth_required: {str(article.auth_required).lower()}\n"
        f"tags: [{tags}]\n"
        "manual_tags: []\n"
        f"summary: {_yaml_str(article.summary)}\n"
        "key_points:\n"
        f"{key_points if key_points else '  []\n'}"
        f"language: {_yaml_str(article.language)}\n"
        f"word_count: {article.word_count}\n"
        f"reading_time_min: {article.reading_time_min}\n"
        f"llm_provider: {_yaml_str(article.llm_provider or '')}\n"
        f"llm_model: {_yaml_str(article.llm_model or '')}\n"
        f"job_id: {_yaml_str(article.job_id)}\n"
        "---\n\n"
    )


def build_note(article: ProcessedArticle) -> str:
    body = article.clean_markdown or article.markdown or ""
    if body.lstrip().startswith("#"):
        return build_frontmatter(article) + body
    return build_frontmatter(article) + f"# {article.title}\n\n" + body
