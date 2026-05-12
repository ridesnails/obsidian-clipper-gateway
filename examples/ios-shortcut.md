# iOS 快捷指令入口示例

目标：在 iOS 分享菜单中把当前网页 URL 提交到 `/api/clip`。

## 快捷指令步骤

1. 接收“网页 URL”作为共享输入。
2. 获取共享输入中的第一个 URL。
3. “获取 URL 内容”：
   - Method: `POST`
   - URL: `https://example.com/api/clip`
   - Headers:
     - `Authorization: Bearer <API_KEY>`
     - `Content-Type: application/json`
   - Body:

```json
{
  "url": "快捷指令变量：URL",
  "source": "ios",
  "notify_telegram": true
}
```

4. 解析返回 JSON，显示 `job_id`。

## 安全建议

- 不要把主 API_KEY 分享给他人。
- 如需多人使用，为 iOS 单独发一个可撤销的 API key。
- 可在 Traefik 或 Gateway 上对 iOS source 增加速率限制。
