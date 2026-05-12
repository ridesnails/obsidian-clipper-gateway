# LLM 配置与 Prompt 规范

v2 通过 provider 抽象支持 Anthropic、OpenAI、Gemini、Ollama。建议先实现 Anthropic，其他 provider 保持同一 `LLMResult` 输出结构。

## 环境变量

```bash
LLM_PROVIDER=anthropic
ANTHROPIC_API_KEY=
ANTHROPIC_MODEL=claude-haiku-4-5-20251001
OPENAI_API_KEY=
OPENAI_MODEL=gpt-4o-mini
GEMINI_API_KEY=
OLLAMA_HOST=http://ollama:11434
OLLAMA_MODEL=qwen3:8b
LLM_MAX_INPUT_TOKENS=120000
LLM_MONTHLY_BUDGET_USD=20
```

## 标准输出 Schema

```python
class LLMResult(BaseModel):
    clean_markdown: str
    telegraph_html: str
    summary: str
    key_points: list[str]
    tags: list[str]
    language: str
    reading_time_min: int
```

## Prompt 目标

单次调用产出多个字段：

1. `clean_markdown`：清洗后的 Markdown，保留语义结构和图片。
2. `telegraph_html`：符合 Telegraph 白名单标签的 HTML。
3. `summary`：2-3 句摘要。
4. `key_points`：3-7 个要点。
5. `tags`：3-6 个主题标签。
6. `language`：ISO 语言代码。
7. `reading_time_min`：预计阅读时间。

## Telegraph HTML 白名单

仅允许：`a, b, i, em, strong, u, s, br, p, blockquote, pre, code, h3, h4, ul, ol, li, hr, img, figure, figcaption, iframe`。

禁止输出 `html`、`body`、`head`、`script`、`style`。

## 成本控制

- 所有 provider 统一记录 token 用量与估算成本。
- 超出 `LLM_MONTHLY_BUDGET_USD` 的 80% 时发送告警。
- 超出预算后自动 fallback 到 `ollama` 或跳过 enhance。
- 对 GitHub 等代码站可通过 `sites.yaml` 指定 `llm_provider: ollama`。

## 失败处理

- JSON 解析失败：重试一次并附加“只输出 JSON”的修复提示。
- Telegraph HTML 校验失败：只重跑 `telegraph_html` 修复，或用本地 sanitizer 降级。
- provider 超时：按 RetryableError 进入任务重试。
