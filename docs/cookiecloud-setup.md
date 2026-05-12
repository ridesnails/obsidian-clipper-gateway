# CookieCloud 集成指南

CookieCloud 是 v2 服务端抓取登录态页面的关键组件：浏览器端负责同步 cookies/localStorage，Worker 在抓取时按站点策略注入。

## 部署前提

- 自托管 CookieCloud Server，建议挂在 `https://cc.example.com`。
- Traefik 对 CookieCloud 域名启用 IP 白名单。
- 浏览器安装 CookieCloud 扩展并配置 server、UUID、password。

## 环境变量

```bash
COOKIECLOUD_HOST=https://cc.example.com
COOKIECLOUD_UUID=
COOKIECLOUD_PASSWORD=
```

## Worker 使用流程

1. 根据 `sites.yaml` 匹配站点策略。
2. 若 `needs_login: true`，读取 `cookie_domains` 对应 cookies。
3. 将 cookies 转成 single-file-cli 可消费的 JSON/Netscape 文件。
4. 若 `needs_localstorage: true`，生成注入脚本写入 localStorage。
5. 调用 single-file-cli 抓取完整 HTML。

## 实现要点

- CookieCloud 数据建议缓存 5 分钟，避免每个任务都请求服务端。
- 解密方式兼容 CryptoJS/OpenSSL：`EVP_BytesToKey + AES-CBC + PKCS7`。
- cookie domain 匹配需要支持父域名，例如 `.zsxq.com` 命中 `articles.zsxq.com`。
- `sameSite=unspecified` 应归一化为浏览器可接受的值（如 `Lax`）。

## 联通性测试

建议提供 `scripts/cookies-sync-test.py`：

```bash
python scripts/cookies-sync-test.py zsxq.com
```

测试内容：

- 能否访问 CookieCloud server。
- UUID/password 是否正确。
- 指定 domain 是否存在 cookies。
- localStorage 是否可读取。

## 故障排查

| 症状 | 可能原因 | 处理 |
|---|---|---|
| 抓登录页仍是未登录 | cookies 未同步或过期 | 重新登录目标站并等待同步 |
| CookieCloud 403 | IP 白名单不匹配 | 更新 `MY_HOME_IP` 或 Traefik middleware |
| 解密失败 | UUID/password 不一致 | 重新核对扩展和 `.env` |
| 页面需要 localStorage | `needs_localstorage` 未开 | 在站点策略中开启 |
