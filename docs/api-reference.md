# API Reference v2

## 鉴权

除健康检查和 Telegram webhook 外，默认使用：

```http
Authorization: Bearer <API_KEY>
```

## POST /api/clip

提交 URL 剪藏任务，立即入队。

### Request

```json
{
  "url": "https://example.com/article",
  "tags": ["example"],
  "summarize": true,
  "publish_telegraph": null,
  "notify_telegram": true,
  "source": "api"
}
```

### Response `202 Accepted`

```json
{
  "job_id": "01HF...",
  "status": "queued",
  "eta_seconds": 30
}
```

## POST /api/upload

兼容浏览器扩展直传 HTML。请求体可为 multipart 或 JSON，至少包含 HTML 内容、原始 URL、标题。

## POST /webhook/tg

Telegram webhook 入口。必须验证 `X-Telegram-Bot-Api-Secret-Token`。

## POST /webhook/rss

RSS 订阅器 webhook 入口。建议内部调用或单独 API key。

## GET /api/mcp

MCP SSE 入口，提供：

- `clip_url(url, tags, summarize)`
- `search_clippings(query, limit)`
- `get_job_status(job_id)`

## GET /api/health

健康检查。

```json
{"status":"ok"}
```

## 管理接口

| Endpoint | 说明 |
|---|---|
| `GET /api/admin/jobs/{job_id}` | 查询任务详情 |
| `POST /api/admin/jobs/{job_id}/retry` | 重试任务 |
| `DELETE /api/admin/jobs/{job_id}` | 删除任务与关联产物（谨慎） |
| `GET /api/admin/dlq` | 查看死信队列 |
