# hzapi-examples

Minimal, runnable samples for calling the **HZAPI** gateway (public brand: **HZ AI**, <https://hziai.cc/?utm_source=github&utm_medium=readme&utm_campaign=hzapi-examples>) with the official OpenAI and Anthropic SDKs, plus `curl`.

[简体中文](README.zh-CN.md) · [Docs / tutorials](docs/) · Official guide: <https://hziai.cc/guide/?utm_source=github&utm_medium=readme&utm_campaign=hzapi-examples> · Model plaza: <https://hziai.cc/model-plaza/?utm_source=github&utm_medium=readme&utm_campaign=hzapi-examples>

HZAPI is an LLM API gateway. According to its official docs it passes through three protocols natively: **Anthropic Messages**, **OpenAI Responses** and **OpenAI Chat Completions**. Billing is usage-based; live rates are on the HZ AI [model plaza](https://hziai.cc/model-plaza/?utm_source=github&utm_medium=readme&utm_campaign=hzapi-examples) and [pricing](https://hziai.cc/pricing/?utm_source=github&utm_medium=readme&utm_campaign=hzapi-examples) pages. This repo makes no claims about prices, SLAs or which models you can use; check the official pages.

## The one rule that causes most 404s

| Client | Base URL |
|---|---|
| Anthropic SDK, Claude Code, Cline (Anthropic mode) | `https://api.hzapi.vip` (**no** `/v1`; the client appends `/v1/messages`) |
| OpenAI SDKs (Python / Node / Go), Cursor, Cherry Studio, Dify, n8n | `https://api.hzapi.vip/v1` |

## Quick start

```bash
git clone https://github.com/Sakcyb/hzapi-examples.git
cd hzapi-examples
cp .env.example .env        # then put your own token in HZAPI_API_KEY (never commit .env)
```

A key is created in the HZ AI console and is **bound to one group**; the model IDs you can call depend on that group. Start with the zero-consumption model list, and use an ID from it in `.env`:

```bash
bash curl/models.sh                         # GET /v1/models
```

| What | Python | Node.js | curl |
|---|---|---|---|
| List models | `python python/list_models.py` | `npm run models` | `bash curl/models.sh` |
| Chat Completions | `python python/chat_completions.py [--stream]` | `npm run chat [-- --stream]` | `bash curl/chat-completions.sh` |
| Responses | `python python/responses.py` | `npm run responses` | `bash curl/responses.sh` |
| Anthropic Messages | `python python/anthropic_messages.py` | | `bash curl/anthropic-messages.sh` |

Setup:

```bash
# Python 3.10+
python -m venv .venv && source .venv/bin/activate
pip install -r python/requirements.txt

# Node 20.6+ (npm scripts read ../.env)
cd node && npm install
```

Without a `.env` file, `export HZAPI_API_KEY=sk-xxxx` works too.

## Configuration (`.env`)

| Variable | Meaning |
|---|---|
| `HZAPI_API_KEY` | Your token (placeholder in `.env.example`: `sk-xxxx`) |
| `HZAPI_BASE_URL` | Root address, default `https://api.hzapi.vip`. OpenAI samples append `/v1` themselves |
| `HZAPI_MODEL_CHAT` | Model for Chat Completions. Default is the example in the official guide: `deepseek-v4-pro` |
| `HZAPI_MODEL_RESPONSES` | Model for Responses. Default from the guide: `gpt-6.2-astra` |
| `HZAPI_MODEL_MESSAGES` | Model for Anthropic Messages. Default from the guide: `claude-fable-5-2` |

If you get `model_not_found`, the model isn't in your token's group. Pick an ID that `GET /v1/models` returns.

## Tutorials (docs/)

| Topic | English | 中文 |
|---|---|---|
| Claude Code with a custom Base URL | [docs/en/01-claude-code.md](docs/en/01-claude-code.md) | [docs/zh/01-claude-code.md](docs/zh/01-claude-code.md) |
| Dify (OpenAI-API-compatible provider) | [docs/en/02-dify.md](docs/en/02-dify.md) | [docs/zh/02-dify.md](docs/zh/02-dify.md) |
| n8n OpenAI node with a custom Base URL | [docs/en/03-n8n.md](docs/en/03-n8n.md) | [docs/zh/03-n8n.md](docs/zh/03-n8n.md) |
| Cursor, Cline, Continue, Cherry Studio | [docs/en/04-cursor-cline-continue-cherry-studio.md](docs/en/04-cursor-cline-continue-cherry-studio.md) | [docs/zh/04-cursor-cline-continue-cherry-studio.md](docs/zh/04-cursor-cline-continue-cherry-studio.md) |
| Codex CLI custom provider: `404 ... /responses`, `wire_api = "chat"` removed | [docs/en/05-codex-cli-custom-provider.md](docs/en/05-codex-cli-custom-provider.md) | |
| Streams that stop mid-response: `stream disconnected before completion`, incomplete chunked read, 504 | [docs/en/06-streaming-disconnects.md](docs/en/06-streaming-disconnects.md) | |
| OpenAI SDK custom `base_url`: 404 `Invalid URL (POST /chat/completions)`, 401, `model_not_found` | [docs/en/07-openai-sdk-custom-base-url.md](docs/en/07-openai-sdk-custom-base-url.md) | |

Also see the gateway-neutral config templates for Claude Code, Codex CLI, Continue, Aider and Cline, plus a protocol probe script: [Sakcyb/llm-gateway-client-configs](https://github.com/Sakcyb/llm-gateway-client-configs).

## Common errors

| Status | Usual cause | Fix |
|---|---|---|
| 401 | Incomplete or stray-whitespace key; a key from another site | Re-copy it from the HZ AI console |
| 404 | `/v1` doubled (`/v1/v1/...`) or missing | See the table at the top |
| 403 | Balance or sub-token quota exhausted | Check the console |
| 410 | Using the retired host `zlapi.hzapi.vip` | Use `https://api.hzapi.vip` |
| `model_not_found` | Model not in the token's group | Use an ID from `/v1/models` |
| 429 | Burst concurrency | Back off with jitter |
| 502 / 504 / timeouts | Long reasoning, or a proxy cutting idle connections | Stream, and use a 180s+ client timeout |

When asking support for help, send only the **last 4 characters** of the key, the model name and the approximate time, never the full key.

## Further reading

- [Why your LLM gateway returns 404: the /v1 rule for Claude Code vs OpenAI SDKs](https://dev.to/hzapi/why-your-llm-gateway-returns-404-the-v1-rule-for-claude-code-vs-openai-sdks-4pli) (DEV.to)
- [OpenAI SDK with a custom base_url: fixing 404 "Invalid URL (POST /chat/completions)", 401 and model_not_found](https://dev.to/hzapi/openai-sdk-with-a-custom-baseurl-fixing-404-invalid-url-post-chatcompletions-401-and-58pk) (DEV.to)
- Blog: [HZAPI Dev Notes on Hashnode](https://hzapi.hashnode.dev)
- Medium: [medium.com/@hzapi](https://medium.com/@hzapi)

## Maintainer

I maintain HZAPI (HZ AI), the gateway these samples use. The code is MIT and works against any OpenAI- or Anthropic-compatible endpoint if you change `HZAPI_BASE_URL`.

## Safety

- Never commit `.env` or a real key (`.gitignore` already excludes `.env`).
- The samples read the key from the environment only.
- These samples send real requests when you run them with a real key, and requests are billed usage-based by HZ AI.

## License

MIT, see [LICENSE](LICENSE).
