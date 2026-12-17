# Changedetection.io SSO Gateway

在 Changedetection.io 之上增加 TOS 单点登录、访问审计与页面变更事件接入的 Deb 应用。

## 为什么

Changedetection.io 监控网页变化并推送通知，但：

- 没有 TOS 单点登录，用户要单独维护一套账号；
- 没有平台级访问审计；
- watch 变更（diff）事件只发到外部通知渠道，无法进入 NAS 的统一审计链路。

本应用补上这三件事，不修改 Changedetection.io 本身。

## 与 Wekan / PocketBase / Gitea / Uptime Kuma 集成版的差异

| 维度 | Wekan | PocketBase | Gitea | Uptime Kuma | Changedetection.io |
|---|---|---|---|---|---|
| 健康检查 | `/api/info` | `/api/health` | `/api/healthz` | `/` | `/` |
| 事件模型 | card/list/board | collection/record | push/PR/issue/release | monitor down/up/pending | watch-changed / watch-test |
| 关键字段 | board/card/user | collection/record/action | ref/commits/PR/issue/tag | heartbeat/monitor | watch.uuid/title/url + diff |
| 审计语义 | 看板操作 | 数据记录变更 | 代码协作事件 | 监控状态变化 | 页面内容变更（diff 摘要） |

适配器、事件语义、健康检查均独立，不是同一模板改名。

## TOS 集成点

- `.sock` 模式：`/var/api/changedetection-sso.sock`（0660），平台 nginx 8181 代理。
- 认证契约：`Cookie`（TMSESSNAME）+ `X-Csrf-Token`，缺失 401。
- iframe 管理页：`webui.bz2`，配置上游、查看健康与事件审计。
- 审计：JSONL，2MB 轮转。
- 打包：Deb 单包。

## 结构

```
gateway-kit/     # 共享组件（socket/认证/审计/适配器/打包）
app/             # 生成的 Changedetection.io 集成应用包（Deb 源码）
```

## 构建与测试

```bash
python3 gateway-kit/generate.py \
  --app=changedetection-sso --name='Changedetection.io SSO Gateway' \
  --adapter=changedetection --upstream=http://127.0.0.1:5000

# 本地 socket 测试
python3 test_changedetection_sso.py   # nested/flat watch payload, test event, auth, audit
```

## 配置

| 路径 | 用途 |
|---|---|
| `/var/api/changedetection-sso.sock` | 平台代理 socket（0660） |
| `/usr/local/changedetection-sso/data` | 配置与审计 |
| `/usr/local/changedetection-sso/logs` | 日志 |
| Shared Folder: None | 不使用共享文件夹 |

webhook 地址：`/v2/proxy/changedetection-sso/api/webhook/changedetection`（在 Changedetection.io 的 Notification 里配置为 Webhook）。

## 隐私

不接收、不存储监控页面内容之外的业务数据；审计只记录事件元数据（watch UUID/标题/URL、diff 摘要、时间）。数据留在 NAS 本地。

## 许可

- 应用代码：MIT（见 LICENSE）
- Changedetection.io 上游：Apache-2.0（不作为本仓库代码分发）
