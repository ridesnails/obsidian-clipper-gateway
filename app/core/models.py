from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any
from urllib.parse import urlparse
from uuid import uuid4

from pydantic import BaseModel, Field, HttpUrl


def now_utc() -> datetime:
    return datetime.now(timezone.utc)


def new_id() -> str:
    return uuid4().hex


def domain_from_url(url: str) -> str:
    parsed = urlparse(url)
    return (parsed.hostname or "").lower()


class ClipRequest(BaseModel):
    url: HttpUrl
    tags: list[str] = Field(default_factory=list)
    summarize: bool = True
    publish_telegraph: bool | None = None
    notify_telegram: bool = True
    source: str = "api"


class UploadRequest(BaseModel):
    url: HttpUrl | None = None
    html: str
    title: str | None = None
    tags: list[str] = Field(default_factory=list)
    source: str = "extension"
    summarize: bool = True


class ClipResponse(BaseModel):
    job_id: str
    status: str = "queued"
    eta_seconds: int = 30


class ClipJob(BaseModel):
    id: str = Field(default_factory=new_id)
    url: str
    domain: str = ""
    html: str | None = None
    title: str | None = None
    tags: list[str] = Field(default_factory=list)
    options: dict[str, Any] = Field(default_factory=dict)
    user: str = "api"
    source: str = "api"
    attempts: int = 0
    created_at: datetime = Field(default_factory=now_utc)
    reply_chat_id: str | None = None
    reply_message_id: int | None = None

    def __init__(self, **data: Any):
        super().__init__(**data)
        if not self.domain:
            self.domain = domain_from_url(self.url)

    def to_redis_dict(self) -> dict[str, str]:
        return {
            "id": self.id,
            "url": self.url,
            "domain": self.domain,
            "html": self.html or "",
            "title": self.title or "",
            "tags": json.dumps(self.tags, ensure_ascii=False),
            "options": json.dumps(self.options, ensure_ascii=False, default=str),
            "user": self.user,
            "source": self.source,
            "attempts": str(self.attempts),
            "created_at": self.created_at.isoformat(),
            "reply_chat_id": self.reply_chat_id or "",
            "reply_message_id": str(self.reply_message_id or ""),
        }

    @classmethod
    def from_redis_dict(cls, data: dict[str, Any]) -> "ClipJob":
        def _s(v: Any) -> str:
            if isinstance(v, bytes):
                return v.decode("utf-8")
            return str(v or "")

        tags_raw = _s(data.get("tags"))
        options_raw = _s(data.get("options"))
        created_raw = _s(data.get("created_at"))
        return cls(
            id=_s(data.get("id")) or new_id(),
            url=_s(data.get("url")),
            domain=_s(data.get("domain")),
            html=_s(data.get("html")) or None,
            title=_s(data.get("title")) or None,
            tags=json.loads(tags_raw) if tags_raw else [],
            options=json.loads(options_raw) if options_raw else {},
            user=_s(data.get("user")) or "api",
            source=_s(data.get("source")) or "api",
            attempts=int(_s(data.get("attempts")) or 0),
            created_at=datetime.fromisoformat(created_raw) if created_raw else now_utc(),
            reply_chat_id=_s(data.get("reply_chat_id")) or None,
            reply_message_id=int(_s(data.get("reply_message_id"))) if _s(data.get("reply_message_id")) else None,
        )


class LLMResult(BaseModel):
    clean_markdown: str
    telegraph_html: str
    summary: str
    key_points: list[str] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)
    language: str = "unknown"
    reading_time_min: int = 1


class ProcessedArticle(BaseModel):
    id: str = Field(default_factory=new_id)
    job_id: str
    url: str
    domain: str
    title: str = "Untitled"
    raw_html: str = ""
    markdown: str = ""
    clean_markdown: str = ""
    telegraph_html: str = ""
    summary: str = ""
    key_points: list[str] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)
    language: str = "unknown"
    reading_time_min: int = 1
    word_count: int = 0
    snapshot_key: str | None = None
    snapshot_url: str | None = None
    telegraph_url: str | None = None
    fns_path: str | None = None
    github_path: str | None = None
    auth_required: bool = False
    source: str = "api"
    attempts: int = 0
    llm_provider: str | None = None
    llm_model: str | None = None
    created_at: datetime = Field(default_factory=now_utc)

    @classmethod
    def from_job(cls, job: ClipJob) -> "ProcessedArticle":
        return cls(
            job_id=job.id,
            url=job.url,
            domain=job.domain or domain_from_url(job.url),
            title=job.title or "Untitled",
            raw_html=job.html or "",
            tags=job.tags,
            source=job.source,
            attempts=job.attempts,
        )
