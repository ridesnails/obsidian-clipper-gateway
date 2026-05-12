# Telegram Bot 入口与通知

Telegram Bot 是 v2 的主要移动端入口与告警出口。

## 环境变量

```bash
TG_NOTIFY_BOT_TOKEN=
TG_NOTIFY_CHAT_ID=
TG_BOT_WEBHOOK_SECRET=
ALLOWED_USER_IDS=123456789
```

若使用 Telegram Channel 图床，还需要：

```bash
TG_IMGBED_BOT_TOKEN=
TG_IMGBED_CHANNEL_ID=-1001234567890
TG_IMGBED_CDN=https://img.example.com
```

## 设置 Webhook

```bash
curl -X POST "https://api.telegram.org/bot${TG_NOTIFY_BOT_TOKEN}/setWebhook" \
  -d "url=https://${DOMAIN}/webhook/tg" \
  -d "secret_token=${TG_BOT_WEBHOOK_SECRET}"
```

服务端需校验 Telegram 请求头 `X-Telegram-Bot-Api-Secret-Token`。

## 命令设计

| 命令 | 说明 |
|---|---|
| `/clip <url> [#tag1 #tag2]` | 入队剪藏 URL |
| 直接发送 URL | 自动识别第一个 URL 并入队 |
| `/search <query>` | 搜索已归档内容 |
| `/retry <job_id>` | 重试失败任务 |
| `/status <job_id>` | 查询任务状态 |

## 完成通知格式

通知应包含：标题、摘要、标签、阅读时间、域名、原文、快照、Telegraph Instant View 按钮、重试/删除按钮。

## 权限控制

- 仅允许 `ALLOWED_USER_IDS` 中的用户触发命令。
- webhook 必须校验 secret token。
- Inline callback 中的 `retry/delete` 也要校验用户身份。

## 图床约定

TG Channel 图床使用 `sendDocument` 避免 Telegram 压缩图片。返回的 `file_path` 由 Cloudflare Worker 反代为自定义域名 URL，并设置长期缓存。
