# 站点策略 sites.yaml

`sites.yaml` 是 v2 的中央调度表，决定不同站点的抓取、登录态、图片存储、Telegraph 发布、LLM provider、FNS 目录等行为。

## 匹配顺序

1. 域名精确匹配：`news.ycombinator.com`
2. 父域名匹配：`articles.zsxq.com` 可命中 `zsxq.com`
3. `defaults` 兜底

## 字段说明

| 字段 | 说明 |
|---|---|
| `needs_login` | 是否需要 CookieCloud 注入 cookies |
| `cookie_domains` | 需要同步的 cookie domain 列表 |
| `needs_localstorage` | 是否注入 localStorage |
| `image_storage` | `tg-imgbed` 或 `r2-private` |
| `publish_telegraph` | 是否允许发布 Telegraph |
| `notify_telegram` | 是否发送 Telegram 通知 |
| `llm_provider` | `anthropic` / `openai` / `gemini` / `ollama` |
| `fns_folder` | 写入 Obsidian 的目录 |
| `scroll_to_bottom` | 抓取前是否自动滚动到底部 |
| `wait_until` | `load` / `domcontentloaded` / `networkidle` |
| `delay_ms` | 页面加载后的额外等待时间 |
| `remove_scripts` | 是否移除脚本 |
| `max_image_width` | 图片压缩最大宽度 |
| `tags_prepend` | 强制追加到最前的标签 |
| `headless` | 是否使用无头浏览器 |

## 示例

完整示例见 [../examples/sites.yaml.example](../examples/sites.yaml.example)。

```yaml
defaults:
  needs_login: false
  image_storage: tg-imgbed
  publish_telegraph: true
  notify_telegram: true
  llm_provider: anthropic
  fns_folder: Clippings
  wait_until: load
  delay_ms: 1000
  remove_scripts: true
  max_image_width: 1600

sites:
  zsxq.com:
    needs_login: true
    cookie_domains: [".zsxq.com"]
    needs_localstorage: true
    image_storage: r2-private
    publish_telegraph: false
    fns_folder: Clippings/星球
    scroll_to_bottom: true
    delay_ms: 3000
    tags_prepend: [私有, 知识星球]
```

## 安全约定

- 任何 `needs_login: true` 的内容默认 `auth_required: true`。
- `auth_required: true` 的文章禁止自动发布 Telegraph。
- 私有内容图片必须使用 `r2-private`，避免进入公开图床。
