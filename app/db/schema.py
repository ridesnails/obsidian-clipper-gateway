from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from sqlmodel import Field, SQLModel, Session, create_engine, select

from config import CONFIG


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class DBClipJob(SQLModel, table=True):
    id: str = Field(primary_key=True)
    url: str
    domain: str
    user: str = "api"
    source: str = "api"
    status: str = "queued"
    current_stage: str | None = None
    attempts: int = 0
    last_error: str | None = None
    created_at: datetime = Field(default_factory=utcnow)
    updated_at: datetime = Field(default_factory=utcnow)
    finished_at: datetime | None = None
    article_id: str | None = None
    reply_chat_id: str | None = None
    reply_message_id: int | None = None


class Article(SQLModel, table=True):
    id: str = Field(primary_key=True)
    job_id: str
    title: str
    url: str
    domain: str
    snapshot_key: str = ""
    telegraph_url: str | None = None
    fns_path: str | None = None
    github_path: str | None = None
    auth_required: bool = False
    tags: str = "[]"
    summary: str = ""
    language: str = "unknown"
    word_count: int = 0
    reading_time_min: int = 1
    llm_cost_usd: float = 0.0
    created_at: datetime = Field(default_factory=utcnow)


class Image(SQLModel, table=True):
    sha256: str = Field(primary_key=True)
    cdn_url: str
    storage: str
    storage_key: str
    size_bytes: int
    width: int = 0
    height: int = 0
    mime: str = "application/octet-stream"
    first_seen_article: str
    ref_count: int = 1
    created_at: datetime = Field(default_factory=utcnow)


class StageLog(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    job_id: str
    stage: str
    status: str
    duration_ms: int = 0
    error: str | None = None
    created_at: datetime = Field(default_factory=utcnow)


def _database_url() -> str:
    return CONFIG.get("database_url") or "sqlite:///./data/app.db"


engine = create_engine(_database_url(), connect_args={"check_same_thread": False} if _database_url().startswith("sqlite") else {})


def init_db() -> None:
    url = _database_url()
    if url.startswith("sqlite:///"):
        db_path = url.replace("sqlite:///", "", 1)
        if not db_path.startswith(":"):
            Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    SQLModel.metadata.create_all(engine)


def insert_job(job) -> None:
    with Session(engine) as session:
        existing = session.get(DBClipJob, job.id)
        if existing:
            return
        session.add(DBClipJob(id=job.id, url=job.url, domain=job.domain, user=job.user, source=job.source, attempts=job.attempts, reply_chat_id=job.reply_chat_id, reply_message_id=job.reply_message_id))
        session.commit()


def update_job(job_id: str, **fields) -> None:
    with Session(engine) as session:
        row = session.get(DBClipJob, job_id)
        if not row:
            return
        for k, v in fields.items():
            setattr(row, k, v)
        row.updated_at = utcnow()
        session.add(row)
        session.commit()


def log_stage(job_id: str, stage: str, status: str, duration_ms: int = 0, error: str | None = None) -> None:
    with Session(engine) as session:
        session.add(StageLog(job_id=job_id, stage=stage, status=status, duration_ms=duration_ms, error=error))
        session.commit()


def save_article(article) -> None:
    import json
    with Session(engine) as session:
        session.merge(Article(id=article.id, job_id=article.job_id, title=article.title, url=article.url, domain=article.domain, snapshot_key=article.snapshot_key or "", telegraph_url=article.telegraph_url, fns_path=article.fns_path, github_path=article.github_path, auth_required=article.auth_required, tags=json.dumps(article.tags, ensure_ascii=False), summary=article.summary, language=article.language, word_count=article.word_count, reading_time_min=article.reading_time_min))
        row = session.get(DBClipJob, article.job_id)
        if row:
            row.status = "done"
            row.article_id = article.id
            row.finished_at = utcnow()
            row.updated_at = utcnow()
            session.add(row)
        session.commit()


def get_job(job_id: str):
    with Session(engine) as session:
        return session.get(DBClipJob, job_id)


def list_dead_jobs(limit: int = 50):
    with Session(engine) as session:
        return session.exec(select(DBClipJob).where(DBClipJob.status == "dead").limit(limit)).all()
