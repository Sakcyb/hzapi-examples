# hzapi-examples

调用 **HZAPI**（官网品牌 **HZ AI**，<https://hziai.cc/>）网关的最小可运行示例：官方 OpenAI / Anthropic SDK 与 `curl`。

[English](README.md) · [教程文档](docs/) · 官方接入手册：<https://hziai.cc/guide/> · 模型广场：<https://hziai.cc/model-plaza/>

HZAPI 是面向开发者的 LLM API 网关。按其官方文档，网关原生直通三种协议：**Anthropic Messages**、**OpenAI Responses**、**OpenAI Chat Completions**，按量计费，实时费率见 HZ AI 的[模型广场](https://hziai.cc/model-plaza/)与[计费页](https://hziai.cc/pricing/)。本仓库不对价格、可用性承诺或具体可用模型做任何声明，一切以官方页面为准。

## 造成多数 404 的那一条规则

| 客户端 | Base URL |
|---|---|
| Anthropic SDK、Claude Code、Cline（Anthropic 模式） | `https://api.hzapi.vip`（**不带** `/v1`，客户端自己拼 `/v1/messages`） |
| OpenAI SDK（Python / Node / Go）、Cursor、Cherry Studio、Dify、n8n | `https://api.hzapi.vip/v1` |

## 快速开始

```bash
git clone https://github.com/Sakcyb/hzapi-examples.git
cd hzapi-examples
cp .env.example .env        # 然后把你自己的令牌填进 HZAPI_API_KEY（不要提交 .env）
```

密钥在 HZ AI 控制台签发，**一把密钥绑定一个分组**，能调用哪些模型取决于这个分组。先跑零消耗的模型列表，并把返回的某个 ID 填进 `.env`：

```bash
bash curl/models.sh                         # GET /v1/models
```

| 用途 | Python | Node.js | curl |
|---|---|---|---|
| 模型列表 | `python python/list_models.py` | `npm run models` | `bash curl/models.sh` |
| Chat Completions | `python python/chat_completions.py [--stream]` | `npm run chat [-- --stream]` | `bash curl/chat-completions.sh` |
| Responses | `python python/responses.py` | `npm run responses` | `bash curl/responses.sh` |
| Anthropic Messages | `python python/anthropic_messages.py` | | `bash curl/anthropic-messages.sh` |

环境准备：

```bash
# Python 3.10+
python -m venv .venv && source .venv/bin/activate
pip install -r python/requirements.txt

# Node 20.6+（npm 脚本会读取 ../.env）
cd node && npm install
```

没有 `.env` 时直接 `export HZAPI_API_KEY=sk-xxxx` 也行。

## 配置（`.env`）

| 变量 | 含义 |
|---|---|
| `HZAPI_API_KEY` | 你的令牌（`.env.example` 里是占位符 `sk-xxxx`） |
| `HZAPI_BASE_URL` | 根地址，默认 `https://api.hzapi.vip`。OpenAI 示例会自动补 `/v1` |
| `HZAPI_MODEL_CHAT` | Chat Completions 用的模型，默认取官方手册示例 `deepseek-v4-pro` |
| `HZAPI_MODEL_RESPONSES` | Responses 用的模型，默认取手册示例 `gpt-6.2-astra` |
| `HZAPI_MODEL_MESSAGES` | Anthropic Messages 用的模型，默认取手册示例 `claude-fable-5-2` |

报 `model_not_found` 说明该模型不在你令牌的分组里，请改成 `GET /v1/models` 返回的 ID。

## 教程（docs/）

| 主题 | 中文 | English |
|---|---|---|
| Claude Code 自定义 Base URL | [docs/zh/01-claude-code.md](docs/zh/01-claude-code.md) | [docs/en/01-claude-code.md](docs/en/01-claude-code.md) |
| Dify（OpenAI-API-compatible 供应商） | [docs/zh/02-dify.md](docs/zh/02-dify.md) | [docs/en/02-dify.md](docs/en/02-dify.md) |
| n8n OpenAI 节点自定义 Base URL | [docs/zh/03-n8n.md](docs/zh/03-n8n.md) | [docs/en/03-n8n.md](docs/en/03-n8n.md) |
| Cursor、Cline、Continue、Cherry Studio | [docs/zh/04-cursor-cline-continue-cherry-studio.md](docs/zh/04-cursor-cline-continue-cherry-studio.md) | [docs/en/04-cursor-cline-continue-cherry-studio.md](docs/en/04-cursor-cline-continue-cherry-studio.md) |

## 常见报错

| 状态码 | 常见原因 | 处理 |
|---|---|---|
| 401 | 密钥不完整、带空格，或用了别的站的密钥 | 从 HZ AI 控制台重新复制 |
| 404 | `/v1` 重复（`/v1/v1/...`）或漏写 | 看上面第一张表 |
| 403 | 余额或子令牌额度耗尽 | 到控制台查看 |
| 410 | 还在用已退役的 `zlapi.hzapi.vip` | 改用 `https://api.hzapi.vip` |
| `model_not_found` | 模型不在令牌的分组里 | 用 `/v1/models` 返回的 ID |
| 429 | 突发并发 | 带抖动的退避重试 |
| 502 / 504 / 超时 | 深度思考耗时长，或代理切断空闲连接 | 用流式，客户端超时 180s 以上 |

向官方排障时只提供密钥**后 4 位**、模型名和大致时间，不要发完整密钥。

## 安全提示

- 不要提交 `.env` 或真实密钥（`.gitignore` 已排除 `.env`）。
- 示例只从环境变量读取密钥。
- 用真实密钥运行时会发出真实请求，HZ AI 按量计费。

## 许可证

MIT，见 [LICENSE](LICENSE)。
