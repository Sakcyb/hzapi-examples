# Point Claude Code at HZAPI (HZ AI) with a custom Base URL

> Applies to: the Claude Code CLI. Checked on 2026-12-03 against Claude Code's own docs (*Connect Claude Code to an LLM gateway* and *Environment variables* at `code.claude.com/docs`) and HZ AI's official guide, <https://hziai.cc/guide/>.
> Every key below is the placeholder `sk-xxxx`. Use a token from your own console and never commit it.

## TL;DR

Claude Code takes the **root address** `https://api.hzapi.vip` with **no `/v1`**. The client appends `/v1/messages` itself. If you enter `/v1`, the request becomes `/v1/v1/messages` and you get a 404.

## 0. Prerequisites

1. Create a token in the console at <https://hziai.cc/> (Token management → New token). Per the official guide, **each key is bound to one group**, so for Claude models use a token from a group that serves them. Groups and model IDs are listed live on the [model plaza](https://hziai.cc/model-plaza/).
2. Keep the key in an environment variable (the guide uses `HZAPI_API_KEY`), not in a repo:

```bash
export HZAPI_API_KEY="sk-xxxx"
```

## 1. Set two environment variables

From the official guide (section 06):

```bash
export ANTHROPIC_BASE_URL="https://api.hzapi.vip"      # root address, no /v1
export ANTHROPIC_AUTH_TOKEN="$HZAPI_API_KEY"           # sent as "Authorization: Bearer ..."
claude --model claude-fable-5-2
```

PowerShell:

```powershell
$env:ANTHROPIC_BASE_URL = "https://api.hzapi.vip"
$env:ANTHROPIC_AUTH_TOKEN = "sk-xxxx"
```

What Claude Code's docs say about the variables:

| Variable | Meaning |
|---|---|
| `ANTHROPIC_BASE_URL` | Routes requests to the gateway |
| `ANTHROPIC_AUTH_TOKEN` | Custom value for the `Authorization` header, prefixed with `Bearer ` |
| `ANTHROPIC_API_KEY` | The alternative: sent as `X-Api-Key`. Don't set both |

> Setting only `ANTHROPIC_BASE_URL` without a gateway credential leaves a saved claude.ai login as the active credential. Requests still go to the gateway, with the wrong credential.

## 2. Verify with curl before opening Claude Code

```bash
curl -sS -w '\n%{http_code}\n' https://api.hzapi.vip/v1/messages \
  -H "x-api-key: $HZAPI_API_KEY" \
  -H "anthropic-version: 2023-06-01" \
  -H "content-type: application/json" \
  -d '{"model":"claude-fable-5-2","max_tokens":16,"messages":[{"role":"user","content":"ping"}]}'
```

This is the Messages request shape used in HZ AI's own examples (`x-api-key`). A `200` with a `content` field proves URL, key and group. Even an "unknown model" error proves the URL and key work; just pick a model your group has.

The zero-cost connectivity check is `GET /v1/models`:

```bash
curl -sS https://api.hzapi.vip/v1/models -H "Authorization: Bearer $HZAPI_API_KEY"
```

## 3. Persist it (optional)

In `~/.claude/settings.json` (Windows: `%USERPROFILE%\.claude\settings.json`), the `env` block:

```json
{
  "env": {
    "ANTHROPIC_BASE_URL": "https://api.hzapi.vip",
    "ANTHROPIC_AUTH_TOKEN": "sk-xxxx"
  }
}
```

Notes:

- Settings files are strict JSON: no comments, no trailing commas, or Claude Code reports a Settings Error at startup.
- **Don't** put the credential in a project's committed `.claude/settings.json`. Use `.claude/settings.local.json` and git-ignore it first.
- If a shell export and a settings `env` entry set the same variable, the **settings file wins**.

## 4. Confirm it is using the gateway

Start `claude` and run `/status`. You should see an `Anthropic base URL` line showing `https://api.hzapi.vip`, and an auth line naming `ANTHROPIC_AUTH_TOKEN` rather than a claude.ai account.

Pick a model with `claude --model <model-id>` or `ANTHROPIC_MODEL`. To make gateway models show up in `/model`, set `CLAUDE_CODE_ENABLE_GATEWAY_MODEL_DISCOVERY=1` (Claude Code then reads the gateway's `/v1/models`). `ANTHROPIC_DEFAULT_OPUS_MODEL`, `ANTHROPIC_DEFAULT_SONNET_MODEL` and `ANTHROPIC_DEFAULT_HAIKU_MODEL` set the default ID for each tier. Always take model IDs from `GET /v1/models` and the model plaza.

## Common errors and troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| `404 Not Found` | An extra `/v1` in the root address (`/v1/v1/messages`) | Use `https://api.hzapi.vip`. The official guide says over 90% of first-time 404s are a misplaced `/v1` |
| `401 Unauthorized` | Key truncated; variable not exported; a Studio-site key; wrong header variable | `echo ${HZAPI_API_KEY:0:6}`; confirm the token came from the hziai.cc console; use `ANTHROPIC_AUTH_TOKEN` as in the HZ guide |
| Startup warning about two credential sources (auth conflict) | A saved login and a gateway credential are both active | Run `/logout` to keep the gateway credential, or unset one variable |
| `model_not_found` | Typo, or the model isn't in the token's group | `GET /v1/models` to see what this token can use, or create a token in the right group |
| `403` | Balance exhausted or the sub-token hit its own quota cap | Check Wallet / Token management in the console |
| `410 Gone` | A leftover retired host, `zlapi.hzapi.vip` | Switch to `https://api.hzapi.vip` |
| `429` | Burst concurrency hit group rate limits, or a tight retry loop | Exponential backoff with jitter (1s → 2s → 4s); spread load across groups |
| Timeouts / `502` / `504` | Long thinking before the first token; a local proxy cutting idle connections at 60s | Keep streaming on, raise client timeout to 180s+, check `proxy_read_timeout` (HZ FAQ advice) |
| `400` mentioning `Extra inputs are not permitted` / `context_management` | The upstream rejects experimental fields Claude Code sends (from Claude Code's own troubleshooting table) | Set `CLAUDE_CODE_DISABLE_EXPERIMENTAL_BETAS=1` |
| `/status` shows no Base URL line | Variable isn't in this terminal, or another setting overrides it | `echo $ANTHROPIC_BASE_URL` in the same terminal; check the `env` block in `settings.json` |

## What to send when asking support

HZ AI says debugging only needs "last 4 characters of the key + model name + approximate time". **Never send the full key.**

## References

- HZ AI guide: <https://hziai.cc/guide/>; FAQ: <https://hziai.cc/faq/>
- Claude Code: *Connect Claude Code to an LLM gateway* (`https://code.claude.com/docs/en/llm-gateway-connect`), *Environment variables* (`https://code.claude.com/docs/en/env-vars`)
