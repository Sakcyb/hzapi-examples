# 用自定义 Base URL 把 Claude Code 接到 HZAPI（HZ AI）网关

> 适用：Claude Code CLI。核对日期：2026-12-03。配置项取自 Claude Code 官方文档（`code.claude.com/docs` 的 *Connect Claude Code to an LLM gateway* 与 *Environment variables*）以及 HZ AI 官方接入手册 <https://hziai.cc/guide/>。
> 文中所有密钥均为占位符 `sk-xxxx`，请替换成你自己在控制台签发的令牌，**不要提交到 Git**。

## 一句话结论

Claude Code 要填**根地址** `https://api.hzapi.vip`，**不要带 `/v1`**：客户端会自己在后面拼 `/v1/messages`。填成 `/v1` 会变成 `/v1/v1/messages`，直接 404。

## 0. 准备

1. 在 <https://hziai.cc/> 控制台「令牌管理 → 新建令牌」签发密钥。官方手册说明：**每把密钥绑定一个分组**，Claude 模型要用能调 Claude 的分组下发的令牌。选哪个分组、有哪些模型，以 [模型广场](https://hziai.cc/model-plaza/) 实时数据为准。
2. 把密钥放进环境变量（官方手册统一用 `HZAPI_API_KEY`），别写进代码仓库：

```bash
# bash / zsh
export HZAPI_API_KEY="sk-xxxx"
```

## 1. 设置两个环境变量

官方手册（第 06 节）给出的配置：

```bash
export ANTHROPIC_BASE_URL="https://api.hzapi.vip"      # 根地址，不带 /v1
export ANTHROPIC_AUTH_TOKEN="$HZAPI_API_KEY"           # 以 Bearer 形式放进 Authorization 头
claude --model claude-fable-5-2
```

PowerShell：

```powershell
$env:ANTHROPIC_BASE_URL = "https://api.hzapi.vip"
$env:ANTHROPIC_AUTH_TOKEN = "sk-xxxx"
```

Claude Code 文档对两个变量的说明：

| 变量 | 作用 |
|---|---|
| `ANTHROPIC_BASE_URL` | 把请求指向网关 |
| `ANTHROPIC_AUTH_TOKEN` | 自定义 `Authorization` 头的值，会自动加 `Bearer ` 前缀 |
| `ANTHROPIC_API_KEY` | 另一种：以 `X-Api-Key` 头发送。网关要的是 Bearer 就用上面那个，别两个都设 |

> 只设 `ANTHROPIC_BASE_URL`、不设网关密钥，Claude Code 依然会用你本机已登录的 claude.ai 账号去访问网关，结果就是 401 或走错账。

## 2. 先别开 Claude Code，用 curl 验证一次

```bash
curl -sS -w '\n%{http_code}\n' https://api.hzapi.vip/v1/messages \
  -H "x-api-key: $HZAPI_API_KEY" \
  -H "anthropic-version: 2023-06-01" \
  -H "content-type: application/json" \
  -d '{"model":"claude-fable-5-2","max_tokens":16,"messages":[{"role":"user","content":"ping"}]}'
```

这是 HZ AI 官方示例里的 Messages 请求写法（`x-api-key` 头）。返回 `200` 和 `"content"` 字段说明 URL、密钥、分组都对。即便提示模型不存在，也说明地址和密钥是通的，只需要换一个你分组里有的模型。

零消耗的连通性检查是 `GET /v1/models`：

```bash
curl -sS https://api.hzapi.vip/v1/models -H "Authorization: Bearer $HZAPI_API_KEY"
```

## 3. 写进配置文件（可选，长期使用）

`~/.claude/settings.json`（Windows：`%USERPROFILE%\.claude\settings.json`）的 `env` 段：

```json
{
  "env": {
    "ANTHROPIC_BASE_URL": "https://api.hzapi.vip",
    "ANTHROPIC_AUTH_TOKEN": "sk-xxxx"
  }
}
```

注意：

- 文件必须是严格 JSON，不能有注释和尾逗号，否则启动时报 Settings Error。
- **不要**把密钥写进项目里的 `.claude/settings.json`（会被提交）。项目内要用就写 `.claude/settings.local.json` 并先加进 `.gitignore`。
- shell 里的变量和配置文件里的 `env` 同时存在时，**配置文件的值生效**。

## 4. 确认已经走网关

启动 `claude`，输入 `/status`，应能看到：

- `Anthropic base URL` 一行显示 `https://api.hzapi.vip`；
- 认证来源一行显示 `ANTHROPIC_AUTH_TOKEN`，而不是 claude.ai 账号。

然后随便发一句话。模型选择：`claude --model <模型ID>`，或设 `ANTHROPIC_MODEL`。想让 `/model` 选择器出现网关里的模型，可设 `CLAUDE_CODE_ENABLE_GATEWAY_MODEL_DISCOVERY=1`（Claude Code 会向网关的 `/v1/models` 取列表）。`ANTHROPIC_DEFAULT_OPUS_MODEL`、`ANTHROPIC_DEFAULT_SONNET_MODEL`、`ANTHROPIC_DEFAULT_HAIKU_MODEL` 可以分别指定三档默认模型 ID。模型 ID 一律以 `GET /v1/models` 和模型广场为准。

## 常见报错与排查

| 现象 | 常见原因 | 处理 |
|---|---|---|
| `404 Not Found` | 根地址多写了 `/v1`（拼成 `/v1/v1/messages`） | 改成 `https://api.hzapi.vip`；官方手册称 90% 以上的首次 404 都是 `/v1` 填错 |
| `401 Unauthorized` | 密钥没复制完整；变量没生效；用了 Studio 独立站的密钥；变量选错（Bearer 与 x-api-key） | `echo ${HZAPI_API_KEY:0:6}` 看前几位；确认令牌来自 hziai.cc 控制台；改用 `ANTHROPIC_AUTH_TOKEN`（HZ 手册的写法） |
| 启动时提示两个凭据冲突（auth conflict） | 同时存在已保存的登录和网关密钥 | 执行 `/logout` 保留网关密钥；或 `unset` 其中一个变量 |
| `model_not_found` | 模型名拼错，或不在这把令牌绑定的分组里 | 跑 `GET /v1/models` 看本令牌能用的 ID，或新建对应分组的令牌 |
| `403` | 余额用完或子令牌触达独立额度上限 | 到控制台「钱包」/「令牌管理」查看并调整 |
| `410 Gone` | 配置里还留着已退役的旧域名 `zlapi.hzapi.vip` | 换成 `https://api.hzapi.vip` |
| `429` | 瞬时并发触发分组流控，或客户端死循环重试 | 加指数退避（1s→2s→4s 加抖动）；可分流到同系其他分组 |
| 超时 / `502` / `504` | 深度思考首字前推演较久；本地代理 60 秒切断空闲连接 | 保持流式输出；超时调到 180s 以上；检查本地反向代理的 `proxy_read_timeout`（以上为 HZ 官方 FAQ 建议） |
| `400`，提示 `Extra inputs are not permitted` / `context_management` | 上游拒绝 Claude Code 发出的实验性字段（Claude Code 官方排障表） | 设 `CLAUDE_CODE_DISABLE_EXPERIMENTAL_BETAS=1` |
| 配了变量但 `/status` 没有 Base URL 一行 | 变量没进当前终端，或被别的配置覆盖 | 在同一终端 `echo $ANTHROPIC_BASE_URL`；检查 `settings.json` 里的 `env` |

## 找官方排障时该给什么

HZ AI 官方说明：排障只需要「密钥后 4 位 + 模型名 + 大致时间」，**严禁发送完整密钥**。

## 参考

- HZ AI 接入手册：<https://hziai.cc/guide/>，常见问题：<https://hziai.cc/faq/>
- Claude Code：Connect Claude Code to an LLM gateway（`https://code.claude.com/docs/en/llm-gateway-connect`）、Environment variables（`https://code.claude.com/docs/en/env-vars`）
