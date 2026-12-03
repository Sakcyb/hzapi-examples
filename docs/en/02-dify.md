# Use HZAPI (HZ AI) as a custom OpenAI-compatible provider in Dify

> Applies to: Dify, via the official **OpenAI-API-compatible** plugin. Checked on 2026-12-03. Field names come from the provider definition in Dify's official plugin repo (`langgenius/dify-official-plugins`, `models/openai_api_compatible`, manifest 0.0.87) and HZ AI's guide, <https://hziai.cc/guide/> (section 09 names Dify, FastGPT and LangChain as Chat Completions clients). Some labels differ slightly between Dify versions; trust what your UI shows.

## TL;DR

In Dify set **API Base URL to `https://api.hzapi.vip/v1` (with `/v1`)**, without `/chat/completions`. The model name must match an ID returned by `GET /v1/models` exactly.

## 0. Prerequisites

- In the console at <https://hziai.cc/>, create a token in the group that serves your target model (**one key per group**). You get `sk-xxxx`.
- Verify key and group with a zero-cost call first:

```bash
curl -sS https://api.hzapi.vip/v1/models -H "Authorization: Bearer $HZAPI_API_KEY"
```

Note the model ID you want. HZ's Chat Completions example uses `deepseek-v4-pro`; what you can actually call depends on your token's group and the [model plaza](https://hziai.cc/model-plaza/).

## 1. Install the plugin

1. In Dify: avatar (top right) → **Settings** → **Model Provider**.
2. Find and install **OpenAI-API-compatible** (author: langgenius) from the plugin marketplace.

## 2. Add a model

On the provider card click **Add Model** and fill in:

| Dify field | Value | Notes |
|---|---|---|
| Model Type | LLM | |
| Model Name | `deepseek-v4-pro` (example) | Must exist in `/v1/models`; case-sensitive |
| Model display name | anything, e.g. `HZAPI deepseek-v4-pro` | Optional, UI only |
| API Key | `sk-xxxx` | Your group token |
| API Base URL (older: API endpoint URL) | `https://api.hzapi.vip/v1` | **With `/v1`**, no `/chat/completions` |
| Model name for API endpoint | leave empty (or same as Model Name) | Only if the name in Dify should differ from the gateway's |
| Completion mode | Chat | |
| Model context size | the model's real context window | Default is 4096, usually too small |
| Upper bound for max tokens | as needed | Default 4096 |
| Vision Support | per model | If unsure, choose Not Support |
| API Type (if your version has it) | Chat Completions API (`/chat/completions`) | For Responses-stack models such as `gpt-6.2-astra` you can pick Responses API (`/responses`); the HZ guide recommends `/v1/responses` for those |

Save, then pick the model in a chatbot or workflow. Each model is added once; for models from different groups, create one token per group and add each separately.

## 3. Verify in an app

Create a chat app, select the model, send a message. To separate "Dify field problem" from "key/group problem", run the equivalent request:

```bash
curl -sS https://api.hzapi.vip/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $HZAPI_API_KEY" \
  -d '{"model":"deepseek-v4-pro","messages":[{"role":"user","content":"ping"}]}'
```

curl works but Dify doesn't → a Dify field is wrong. curl fails too → key, group or model name.

## Common errors and troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| Credential validation / connection error on save | One of URL, key, model name is wrong | Run the curl above first, then recheck each Dify field |
| `404 Not Found` | Base URL lacks `/v1`, or has `/chat/completions` or a doubled `/v1` appended | Use `https://api.hzapi.vip/v1`. Remember: **Claude Code uses the root without `/v1`; Dify's OpenAI-compatible provider needs `/v1`** |
| `401 Unauthorized` | Key truncated or has stray whitespace/newline, or it's a Studio-site key | Re-copy it; make sure it came from the hziai.cc console |
| `model_not_found` | Wrong Model Name, or not in this token's group | Check `GET /v1/models`; create a token for the right group |
| `403` | Balance exhausted or sub-token quota cap reached | Adjust in Wallet / Token management |
| `429` | Burst concurrency hit group rate limits | Lower parallelism; add retries with backoff in workflows |
| Timeouts, `502`/`504` on long/thinking requests | Long reasoning before the first token, or a proxy cutting at 60s | Prefer streaming; raise Dify and reverse-proxy timeouts (HZ advises 180s+ client timeouts) |
| Context-length errors | "Model context size" set larger than the model's real window | Use the real limit |
| Errors on image nodes | Vision Support enabled for a model without vision | Disable it or switch model (check the model plaza) |

## References

- HZ AI guide: <https://hziai.cc/guide/>
- Dify plugin source: `https://github.com/langgenius/dify-official-plugins/tree/main/models/openai_api_compatible`
