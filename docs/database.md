# 数据库 Schema

v2 使用 SQLite 持久化任务、文章、图片去重与 stage 日志。推荐通过 SQLModel 定义表结构。

## ClipJob

```python
class ClipJob(SQLModel, table=True):
    id: str = Field(primary_key=True)
    url: str
    domain: str
    user: str
    source: str
    status: str
    current_stage: str | None = None
    attempts: int = 0
    last_error: str | None = None
    created_at: datetime
    updated_at: datetime
    finished_at: datetime | None = None
    article_id: str | None = None
    reply_chat_id: str | None = None
    reply_message_id: int | None = None
```

## Article

```python
class Article(SQLModel, table=True):
    id: str = Field(primary_key=True)
    job_id: str
    title: str
    url: str
    domain: str
    snapshot_key: str
    telegraph_url: str | None = None
    fns_path: str | None = None
    github_path: str | None = None
    auth_required: bool = False
    tags: str
    summary: str
    language: str
    word_count: int
    reading_time_min: int
    llm_cost_usd: float = 0.0
    created_at: datetime
```

## Image

```python
class Image(SQLModel, table=True):
    sha256: str = Field(primary_key=True)
    cdn_url: str
    storage: str
    storage_key: str
    size_bytes: int
    width: int
    height: int
    mime: str
    first_seen_article: str
    ref_count: int = 1
    created_at: datetime
```

## StageLog

```python
class StageLog(SQLModel, table=True):
    id: int = Field(primary_key=True)
    job_id: str
    stage: str
    status: str
    duration_ms: int
    error: str | None = None
    created_at: datetime
```

## 索引建议

- `ClipJob.status + created_at`：后台列表和队列观测。
- `ClipJob.domain`：按站点统计失败率。
- `Article.domain + created_at`：归档统计。
- `Image.sha256`：图片去重主键。
- `StageLog.job_id + stage`：任务详情页。

## 迁移建议

- 使用 Alembic 或 SQLModel metadata 初始化。
- 每次 schema 变更附带迁移脚本。
- 生产库升级前先执行 `.backup`。
