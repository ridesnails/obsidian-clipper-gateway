# obsidian-clipper-gateway v2 — 完整实现文档

> 从“被动接收 SingleFile HTML”升级为“AI 增强的全自动多入口知识中枢”

**文档版本**：v2.0  
**适用对象**：开发者、运维、AI 协作 Agent  
**前置项目**：[obsidian-clipper-gateway](https://github.com/yefeng8771/obsidian-clipper-gateway) v1

---

## 目录

- [第一章 总览](#第一章-总览)
- [第二章 项目目录结构 v2](#第二章-项目目录结构-v2)
- [第三章 核心模块详细设计](#第三章-核心模块详细设计)
- [第四章 部署方案](#第四章-部署方案)
- [第五章 数据库 Schema](#第五章-数据库-schema)
- [第六章 运维与可观测](#第六章-运维与可观测)
- [第七章 开发与发布流程](#第七章-开发与发布流程)
- [第八章 发布检查清单](#第八章-发布检查清单)
- [第九章 演进路线图](#第九章-演进路线图)
- [附录](#附录与原项目的对比与致谢)

---

## 第一章 总览

### 1.1 v1 → v2 的核心变化

| 维度 | v1 | v2 |
|---|---|---|
| 入口 | 仅浏览器 SingleFile 扩展 | 扩展 + Telegram Bot + AI Agent (MCP) + RSS + CLI cron + iOS 快捷指令 |
| 登录态 | 仅扩展端有（浏览器自带） | 通过 CookieCloud 全局共享，服务端可消费 |
| HTML 抓取 | 客户端完成 | 客户端 or 服务端 single-file-cli 双轨 |
| 存储后端 | GitHub Pages 公开仓 | GitHub 私有仓（元数据）+ R2（私有快照）+ TG Channel（图片） |
| HTML→MD 转换 | Jina Reader | Readability + Turndown + LLM 后处理 |
| 多端分发 | Notion + Obsidian + Telegram 简单通知 | Obsidian（主）+ Telegraph Instant View + Telegram bot 富通知 |
| 可靠性 | 同步串行，失败即丢 | 队列 + 异步 worker + 重试 + 死信 |
| 可观测 | docker logs | 结构化日志 + Uptime Kuma + 失败告警 |

### 1.2 v2 高层架构图

```text
                          【入口层 Producer】
┌──────────────┬───────────────┬──────────────┬─────────────┬────────────┐
│ SingleFile   │  Telegram     │  AI Agent    │   RSS       │  iOS 快捷  │
│ 浏览器扩展   │  Bot          │  (MCP Tool)  │   订阅器    │  指令      │
│ POST HTML    │  /clip <url>  │  clip_url()  │   webhook   │  Share     │
└──────┬───────┴───────┬───────┴──────┬───────┴──────┬──────┴──────┬─────┘
       │               │              │              │             │
       └───────────────┴──────────────┴──────────────┴─────────────┘
                                      ▼
                           Traefik (TLS, ACME, IP 白名单)
                                      ▼
              ┌─────────────────────────────────────────────┐
              │         Gateway (FastAPI, app/)             │
              │  POST /api/upload    收 HTML（扩展直传）    │
              │  POST /api/clip      收 URL                 │
              │  POST /webhook/tg    Telegram bot           │
              │  POST /webhook/rss   RSS 订阅器             │
              │  GET  /api/mcp       MCP server (SSE)       │
              │  GET  /api/health    健康检查               │
              └────────────────┬────────────────────────────┘
                               │ enqueue job
                               ▼
                    ┌─────────────────────┐
                    │  Job Queue          │
                    │  (Redis Streams)    │
                    └──────────┬──────────┘
                               │ consume
                               ▼
        ┌──────────────────────────────────────────────────┐
        │           Worker（异步，可水平扩展）              │
        │  Step 1: 路由判断（查 sites.yaml）                │
        │  Step 2: 抓取（已有 HTML 跳过 / single-file-cli） │
        │  Step 3: HTML 快照、图片、MD、LLM、发布与通知     │
        │  Step 4: 失败重试（3 次）→ 死信表                │
        └──────────────────────────────────────────────────┘

【侧服务】CookieCloud / FNS / R2 / TG Channel / CF Worker / Redis / SQLite / Uptime Kuma
```

### 1.3 数据流摘要

1. 用户通过任意入口提交 URL 或 HTML。
2. Gateway 鉴权后入队，立即返回 `202 Accepted` 和 `job_id`。
3. Worker 消费任务，根据站点策略决定抓取方式。
4. 处理 pipeline 串行执行，任一步失败进入重试队列。
5. 成功后向用户原入口回发通知（Telegram bot 推送 / 扩展 webhook）。
6. Obsidian 通过 FNS WebSocket 收到新笔记，实时显示。

---

## 第二章 项目目录结构 v2

```text
obsidian-clipper-gateway/
├── README.md
├── LICENSE
├── ATTRIBUTION.md
├── docker-compose.yml
├── .env.example
├── sites.yaml
├── app/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── pyproject.toml
│   ├── main.py
│   ├── config.py
│   ├── deps.py
│   ├── api/
│   │   ├── upload.py
│   │   ├── clip.py
│   │   ├── telegram.py
│   │   ├── rss.py
│   │   ├── mcp.py
│   │   ├── admin.py
│   │   └── health.py
│   ├── worker/
│   │   ├── runner.py
│   │   ├── pipeline.py
│   │   ├── retry.py
│   │   └── tasks/
│   │       ├── fetch.py
│   │       ├── extract_images.py
│   │       ├── html_to_md.py
│   │       ├── llm_enhance.py
│   │       ├── store_snapshot.py
│   │       ├── publish_fns.py
│   │       ├── publish_telegraph.py
│   │       ├── notify_telegram.py
│   │       └── commit_github.py
│   ├── adapters/
│   │   ├── cookiecloud.py
│   │   ├── single_file.py
│   │   ├── r2.py
│   │   ├── tg_imgbed.py
│   │   ├── telegraph.py
│   │   ├── tg_bot.py
│   │   ├── fns.py
│   │   ├── github.py
│   │   └── llm/
│   ├── core/
│   │   ├── models.py
│   │   ├── site_policy.py
│   │   ├── frontmatter.py
│   │   ├── markdown.py
│   │   ├── dedup.py
│   │   └── prompts.py
│   └── db/
│       ├── schema.py
│       └── migrations/
├── chrome/
├── cf-worker/
├── traefik/
├── monitoring/
├── scripts/
├── docs/
├── examples/
└── tests/
```

---

## 第三章 核心模块详细设计

### 3.1 Gateway (FastAPI)

职责只做三件事：鉴权、参数校验、入队。请求线程里不做抓取、转换、LLM 等长任务。

```python
from fastapi import APIRouter, Depends
from pydantic import BaseModel, HttpUrl

router = APIRouter()

class ClipRequest(BaseModel):
    url: HttpUrl
    tags: list[str] = []
    summarize: bool = True
    publish_telegraph: bool | None = None
    notify_telegram: bool = True
    source: str = "api"

class ClipResponse(BaseModel):
    job_id: str
    status: str = "queued"
    eta_seconds: int = 30

@router.post("/api/clip", response_model=ClipResponse)
async def clip_url(req: ClipRequest, user=Depends(verify_api_key), redis=Depends(get_redis)):
    job = ClipJob(id=ulid(), url=str(req.url), tags=req.tags, options=req.model_dump(), user=user.name, created_at=now())
    await redis.xadd("clip:queue", job.model_dump())
    await db.insert_job(job)
    return ClipResponse(job_id=job.id)
```

鉴权策略：`Authorization: Bearer <API_KEY>` 为基础；关键路径加 Traefik IP 白名单；Telegram webhook 验证 `secret_token`。

### 3.2 Worker Pipeline

Worker 是 v2 主动脉，必须做到幂等、可重试、可观测。

```python
PIPELINE_STAGES = [
    ("fetch", fetch_html),
    ("snapshot", store_snapshot),
    ("extract_images", extract_and_rehost),
    ("html_to_md", convert_to_md),
    ("llm_enhance", llm_enhance),
    ("publish_fns", publish_to_obsidian),
    ("publish_telegraph", publish_telegraph),
    ("notify", notify_telegram),
    ("commit_github", commit_to_github),
]

async def process(job: ClipJob) -> ProcessedArticle:
    article = ProcessedArticle.from_job(job)
    policy = site_policy.match(job.url)
    for stage_name, fn in PIPELINE_STAGES:
        if not policy.should_run(stage_name):
            await db.update_job_stage(job.id, stage_name, "skip")
            continue
        try:
            article = await fn(article, policy)
            await db.update_job_stage(job.id, stage_name, "ok")
        except Exception as e:
            await db.update_job_stage(job.id, stage_name, "fail", str(e))
            if not is_retryable(e) or article.attempts >= 3:
                await move_to_dlq(job, stage_name, e)
                raise
            raise RetryableError(stage=stage_name) from e
    return article
```

关键原则：每个 stage 接收并返回 `ProcessedArticle`；fetch 后尽早将原始 HTML 写入 R2；stage 可根据站点策略启停。

### 3.3 站点策略 (sites.yaml)

详见 [site-policy.md](site-policy.md) 与 [../examples/sites.yaml.example](../examples/sites.yaml.example)。匹配顺序：域名精确匹配 → 父域名匹配 → defaults 兜底。

### 3.4 CookieCloud 集成

CookieCloud 是服务端消费登录态的核心能力。详见 [cookiecloud-setup.md](cookiecloud-setup.md)。实现要点：5 分钟缓存、CryptoJS/OpenSSL AES 解密、父域名 cookie 匹配、必要时注入 localStorage。

### 3.5 图片处理双轨制

公开内容图片进入 Telegram Channel 图床并通过 Cloudflare Worker 反代；私有/登录内容图片进入 R2 私有 bucket。处理过程：下载 → SHA256 去重 → WebP/resize → 按策略上传 → 重写 HTML `img.src`。

### 3.6 LLM 增强

详见 [llm-config.md](llm-config.md)。单次调用输出 `clean_markdown`、`telegraph_html`、`summary`、`key_points`、`tags`、`language`、`reading_time_min`，降低成本并提升上下文一致性。

### 3.7 Telegraph、Telegram、MCP 多入口

- Telegraph：只发布 `auth_required=false` 且站点策略允许的内容。
- Telegram Bot：支持 `/clip <url> [#tag]`、直接发 URL、`/search`、`/retry`。
- MCP Server：提供 `clip_url`、`search_clippings`、`get_job_status` 等工具。

### 3.8 Frontmatter 标准

```yaml
---
title: "文章标题"
url: "https://example.com/path"
domain: "example.com"
snapshot: "r2://archive/2026/05/uuid.html"
snapshot_public: "https://r2.example.com/..."
telegraph: "https://telegra.ph/xxx-05-12"
clipped_at: 2026-05-12T10:00:00+08:00
source: "telegram"
auth_required: true
tags: [rust, async]
manual_tags: []
summary: "AI 摘要..."
key_points:
  - 要点 1
language: zh
word_count: 3200
reading_time_min: 12
llm_provider: anthropic
llm_model: claude-haiku-4-5
job_id: "01HF..."
---
```

`auth_required` 是公开分享与 Telegraph 发布的安全开关。

---

## 第四章 部署方案

v2 推荐使用 Docker Compose 编排：Traefik、app、worker、chrome、redis、cookiecloud、fns、uptime-kuma。完整部署步骤见 [deploy.md](deploy.md)，新增服务配置重点见 [operations.md](operations.md)。

核心环境变量见 `.env.example`，v2 需要补充：CookieCloud、R2、Telegram 图床/通知、Telegraph、LLM provider、GitHub 私有仓、Uptime Kuma 等配置。

---

## 第五章 数据库 Schema

详见 [database.md](database.md)。核心表：`ClipJob`、`Article`、`Image`、`StageLog`。

---

## 第六章 运维与可观测

详见 [operations.md](operations.md)。必备能力：Uptime Kuma 健康检查、Redis 队列积压告警、死信队列告警、LLM 预算告警、每日 SQLite/CookieCloud/FNS 备份。

---

## 第七章 开发与发布流程

详见 [development.md](development.md)。推荐栈：Python 3.12+、FastAPI 0.115+、Pydantic 2.9+、SQLModel 0.0.22+、Redis 7.x、single-file-cli 最新版。

---

## 第八章 发布检查清单

### 安全

- [ ] API_KEY 与所有 Token 均使用强随机值。
- [ ] CookieCloud server 端加 IP 白名单。
- [ ] Telegram bot 加 `ALLOWED_USER_IDS` 白名单。
- [ ] R2 私有 bucket 关闭公开访问。
- [ ] GitHub repo 设 private，token 最小权限。
- [ ] Traefik 自动 HTTPS，建议开启 HSTS。

### 可靠性

- [ ] Redis 开启 AOF + RDB。
- [ ] SQLite 每日备份到 R2。
- [ ] 死信队列有告警。
- [ ] LLM 有预算上限和 fallback。
- [ ] 所有外部调用有超时。

### 可观测

- [ ] 所有 stage 写 `StageLog`。
- [ ] 关键路径有结构化日志。
- [ ] Uptime Kuma 监控核心 endpoint。
- [ ] 失败告警接入 Telegram。

### 用户体验

- [ ] 入队后 1 秒内返回 `job_id`。
- [ ] Telegram 通知带重试/删除 Inline Button。
- [ ] 失败任务能一键重试。
- [ ] frontmatter 字段齐全，Dataview 索引可用。

---

## 第九章 演进路线图

### Phase 1 (MVP，2-3 周)

- [ ] CookieCloud 集成 + single-file-cli 抓取
- [ ] R2 + TG Channel 双轨图床
- [ ] LLM provider 抽象层（先 Anthropic）
- [ ] sites.yaml 站点策略
- [ ] Redis Streams 队列 + Worker
- [ ] 基础 frontmatter + FNS 写入

### Phase 2（增强，2-4 周）

- [ ] Telegram Bot 完整命令
- [ ] Telegraph 推送 + Instant View 通知
- [ ] MCP Server 接 Claude/Cursor
- [ ] 死信队列 + Inline Button 重试
- [ ] Uptime Kuma 监控

### Phase 3（协作，可选）

- [ ] RSS 订阅器
- [ ] 全文检索（SQLite FTS5 或 Meilisearch）
- [ ] 自有浏览器扩展
- [ ] 分享链接（仅 `auth_required: false`）

### Phase 4（向量化，远期）

- [ ] embedding 模型 + 向量库
- [ ] 语义搜索 + 相似文章推荐
- [ ] 内容自动聚类 + 知识图谱
- [ ] AI 主动推荐相关文章

---

## 附录：与原项目的对比与致谢

| 模块 | v1 来源 | v2 处理 |
|---|---|---|
| `/api/upload` | goxofy/web_clipper | 保留兼容，扩展原有逻辑 |
| FNS 集成 | haierkeys/fast-note-sync-service | 不变 |
| Notion 推送 | goxofy/web_clipper | 移除，可选作为 plugin |
| GitHub Pages | goxofy/web_clipper | 改为私有仓 + R2 双轨 |
| 摘要生成 | OpenAI 单点 | LLM provider 抽象层 |
| 登录态 | 无 | CookieCloud 全新引入 |
| 多入口 | 无 | Telegram Bot / MCP / RSS 全新引入 |

上游致谢：SingleFile、single-file-cli、CookieCloud、fast-note-sync-service、obsidian-fast-note-sync、goxofy/web_clipper、CloudFlare-ImgBed。项目代码在原 v1 MIT 许可证基础上继续以 MIT 发布，详见 [../ATTRIBUTION.md](../ATTRIBUTION.md)。
