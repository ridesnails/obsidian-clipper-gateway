# 开发与发布流程

## 推荐技术栈

```text
Python    >= 3.12
FastAPI   >= 0.115
Pydantic  >= 2.9
SQLModel  >= 0.0.22
Redis     7.x
single-file-cli 最新版
Playwright 可选，用于反爬严格站点
```

## 本地开发建议

```bash
cp .env.example .env
cp examples/sites.yaml.example sites.yaml
docker compose up -d redis fns cookiecloud
cd app
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Worker 单独启动：

```bash
python -m app.worker.runner
```

## 测试策略

### 单元测试

- `site_policy.match()`：域名匹配、默认值、父域名。
- `frontmatter`：字段完整性和 YAML 转义。
- `dedup`：图片 SHA256 去重。
- `llm`：provider mock 与 JSON schema 校验。

### 集成测试

- 公开 URL 全链路：fetch → snapshot → md → llm → fns。
- 登录 URL mock：CookieCloud cookies 注入。
- 图片处理：公开图床与私有 R2 双轨。
- 失败重试与死信队列。

## v1 → v2 迁移

迁移脚本 `scripts/migrate-v1-to-v2.py` 建议完成：

1. 扫描 v1 GitHub Pages 仓库并下载 HTML。
2. 重新跑图片抽取：旧 GitHub Pages 链接 → TG/R2。
3. 可选重新跑 LLM enhance。
4. 写入 v2 SQLite + FNS。
5. 标记 v1 数据 archived，旧仓库设只读。

迁移期间 v1/v2 可并行运行，稳定后再切换扩展 endpoint。

## 发布前检查

- lint/typecheck/test 通过。
- `.env.example` 与新增配置保持同步。
- docs 与实际 API/环境变量一致。
- Docker 镜像可构建。
- 有数据库迁移与回滚说明。
