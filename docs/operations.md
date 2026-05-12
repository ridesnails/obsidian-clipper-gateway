# 运维与可观测

## Uptime Kuma 监控项

| 监控项 | 类型 | 频率 | 告警 |
|---|---|---|---|
| `https://${DOMAIN}/api/health` | HTTP keyword `ok` | 1min | Telegram |
| `https://sync.${DOMAIN}/api/health` | HTTP | 1min | Telegram |
| CookieCloud `/get/test-uuid` | HTTP 200 | 5min | Telegram |
| Redis 队列长度 > 100 | Push | 1min | Telegram |
| 死信队列 > 0 | Push | 5min | Telegram |
| 每月 LLM 消费 > 80% 预算 | Push | 1h | Telegram |
| R2 存储用量 > 80% | Push | 1d | Telegram |

## 结构化日志

每个 stage 至少记录：

- `job_id`
- `stage`
- `duration_ms`
- `status`
- `domain`
- `attempts`
- `error`（失败时）

## 备份策略

每日备份：

1. SQLite：使用 `.backup` 生成一致性备份。
2. CookieCloud：归档 `/data/api/data`。
3. FNS storage：归档 vault 文件与历史。
4. 上传到 R2 备份 bucket。
5. 本地仅保留 30 天。

示例：

```bash
DATE=$(date +%Y%m%d)
BACKUP_DIR=/backup/$DATE
mkdir -p "$BACKUP_DIR"
docker compose exec -T app sqlite3 /data/app.db ".backup /tmp/app.db"
docker cp "$(docker compose ps -q app):/tmp/app.db" "$BACKUP_DIR/"
docker compose exec cookiecloud tar czf - /data/api/data > "$BACKUP_DIR/cookiecloud.tar.gz"
docker compose exec fns tar czf - /fast-note-sync/storage > "$BACKUP_DIR/fns.tar.gz"
aws s3 sync "$BACKUP_DIR" "s3://clipper-backups/$DATE/" --endpoint-url="$R2_ENDPOINT"
find /backup -mtime +30 -delete
```

## 故障应急

| 症状 | 排查 | 解决 |
|---|---|---|
| 扩展上传 401 | 检查 API_KEY | 重置后通知所有客户端 |
| 抓登录页面失败 | cookies-sync-test | 重新登录浏览器并等待 CookieCloud 同步 |
| Cloudflare 5s 盾 | site policy `headless`/`delay_ms` | 切有头模式，加大 delay |
| LLM 超预算 | article.llm_cost_usd 汇总 | fallback ollama 或跳过 enhance |
| Telegraph 推送失败 | HTML 标签校验 | sanitizer 或 LLM 重生成 |
| TG 图床裂图 | Worker 日志/Telegram file_path | 检查 Worker 与 bot token |
| Redis 队列积压 | `XLEN clip:queue` | 增加 worker 副本或定位慢 stage |
