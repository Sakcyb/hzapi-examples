# HZAPI (HZ AI) config cheat sheet for Cursor, Cline, Continue and Cherry Studio

> Checked on 2026-12-03. Field names were checked against: Cline's docs (OpenAI Compatible / Anthropic pages), Continue's docs (config.yaml reference and the OpenAI / Anthropic provider pages) and Cherry Studio's docs repo (provider settings, custom provider). For Cursor's BYOK see "What I could not confirm" at the end. Address rules follow HZ AI's guide, <https://hziai.cc/guide/>, section 02.

## Address rules first

| Client | Address | Note |
|---|---|---|
| Cline (Anthropic protocol / Claude) | `https://api.hzapi.vip` | **No `/v1`** (HZ's guide lists Cline, Roo Code and Claude Code on the same row) |
| Cline (OpenAI Compatible) | `https://api.hzapi.vip/v1` | With `/v1` |
| Cursor / Cherry Studio | `https://api.hzapi.vip/v1` | With `/v1` (HZ guide) |
| Continue (`provider: openai`) | `https://api.hzapi.vip/v1` | With `/v1` |
| Continue (`provider: anthropic`) | `https://api.hzapi.vip` | No `/v1` |

Rule of thumb: **Anthropic-style configs append `/v1/messages` themselves, so give them the root; OpenAI-compatible configs take `/v1`.** Before configuring anything, call `GET https://api.hzapi.vip/v1/models` (`Authorization: Bearer sk-xxxx`) to confirm key and group. A key is bound to one group, and that decides which models a client can use.

---

## 1. Cline (VS Code extension)

Two working setups in Cline's settings panel (⚙️):

**Option A: Anthropic protocol (what HZ's guide suggests for Claude models)**

1. API Provider: **Anthropic**.
2. API Key: `sk-xxxx`.
3. Tick **Use custom base URL** and enter `https://api.hzapi.vip` (no `/v1`).
4. Choose or type a model such as `claude-fable-5-2` (confirm with `/v1/models`).

**Option B: OpenAI Compatible**

1. API Provider: **OpenAI Compatible**.
2. Base URL `https://api.hzapi.vip/v1`; API Key `sk-xxxx`; Model ID e.g. `deepseek-v4-pro`.
3. In *Model Configuration* set Max Output Tokens, Context Window and image support to match the model.
4. Click **Verify** (the verification button in Cline's docs).

Cline's own troubleshooting: *Invalid API Key* → recopy; *Model Not Found* → model ID vs. group mismatch; connection errors → check the Base URL and your network.

---

## 2. Continue (VS Code / JetBrains)

Add models to Continue's `config.yaml` (usually `~/.continue/config.yaml`, or open it from Continue's config entry):

```yaml
name: HZAPI
version: 1.0.0
schema: v1
models:
  # OpenAI-compatible: Chat Completions
  - name: HZAPI deepseek-v4-pro
    provider: openai
    model: deepseek-v4-pro
    apiBase: https://api.hzapi.vip/v1
    apiKey: sk-xxxx            # or Continue's secrets syntax: ${{ secrets.HZAPI_API_KEY }}
    roles:
      - chat
      - edit
      - apply

  # Anthropic protocol: root address, no /v1
  - name: HZAPI claude-fable-5-2
    provider: anthropic
    model: claude-fable-5-2
    apiBase: https://api.hzapi.vip
    apiKey: sk-xxxx
    roles:
      - chat
      - edit
```

From Continue's docs:

- For OpenAI-compatible services use `provider: openai` plus `apiBase`; `apiKey` is sent as a Bearer header.
- By default Continue uses `/responses` for o-series and gpt-5 models. If your group/model doesn't support it you will see errors; add `useResponsesApi: false` to the model to force `/chat/completions`.
- Keys are bound to one group, so if the `openai` and `anthropic` entries use models from different groups they need different tokens.
- To keep the key out of the file, Continue supports `${{ secrets.NAME }}`; follow Continue's secrets docs for where to store the value.

---

## 3. Cherry Studio (desktop)

1. **Settings → Model Services**, click **+ Add Provider** under the list to open "Add Custom Provider".
2. Fill in:
   - **Provider name**: `HZAPI`
   - **API Key**: `sk-xxxx` (Cherry Studio can rotate several comma-separated keys; one is enough)
   - **Endpoint settings**: OpenAI and Anthropic endpoints are offered by default; *More settings* lets you add **OpenAI Responses** and others.
     - OpenAI endpoint: `https://api.hzapi.vip/v1` (HZ guide)
     - Anthropic endpoint: `https://api.hzapi.vip` (no `/v1`)
     - OpenAI Responses endpoint, if you need it: also `https://api.hzapi.vip/v1`
3. Save, open the provider, click **Get model list**, and press `+` in the Model Management popup to add models (or add a model ID manually). **Only models added to your list appear in model pickers.**
4. Click **Check** and pick a chat model to test.
5. **Turn on the provider's enable switch** (top right), otherwise its models won't show up.

About the automatic `/v1`: Cherry Studio's docs say you normally enter the root address and it appends paths like `/v1/chat/completions`; for non-standard paths enter the full address ending in `#`, which stops any version path from being appended. HZ's rule is `/v1` for OpenAI-compatible and the root for Anthropic. Fill the fields as in the table above and compare against the request-path preview under the field (if your version shows one) to make sure there's no `/v1/v1`. Never put `/chat/completions` in the address.

---

## 4. Cursor

Cursor's bring-your-own-key area (Settings → Models → API Keys) has an *OpenAI API Key* toggle and an *Override OpenAI Base URL* toggle. HZ's guide says Cursor takes `https://api.hzapi.vip/v1`:

1. Open Cursor Settings (`Cmd+Shift+J` on macOS, `Ctrl+Shift+J` elsewhere) → **Models** → expand **API Keys**.
2. Enter `sk-xxxx` as the OpenAI API Key and switch on *Use OpenAI API Key*.
3. Switch on **Override OpenAI Base URL** and enter `https://api.hzapi.vip/v1`.
4. Add the model IDs you want, spelled exactly as in `/v1/models`, then select one in Chat/Agent.

What to know (from third-party guides and Cursor staff replies on the Cursor forum; **not confirmed on Cursor's official docs page**, see the end):

- The override is **global**: while it is on, OpenAI-family requests all go to that address, including Cursor's built-in GPT models. Turn it off to go back.
- It affects Chat / Agent, not Tab completion.
- Requests are sent from Cursor's servers, so the address must be publicly reachable (`api.hzapi.vip` is).
- One third-party guide reports that model names starting with `claude-` are not sent through the OpenAI override. If Claude in your editor is the main goal, prefer Cline or Continue with the Anthropic setup.

---

## Shared troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| `404` | `/v1` misplaced: added to an Anthropic-style address, or missing from an OpenAI-style one; or `/chat/completions` pasted in | Use the address table above. HZ's guide says 90%+ of first-time 404s are this |
| `401` | Key incomplete, whitespace, or a Studio-site key | Re-copy it; keys must come from the hziai.cc console |
| `model_not_found` | Mistyped ID, or not in the key's group | Check `GET /v1/models`; use a token from the right group |
| `403` | Balance or sub-token quota exhausted | Wallet / Token management in the console |
| `410` | Still using the retired host `zlapi.hzapi.vip` | Switch to `https://api.hzapi.vip` |
| `429` | Burst concurrency hit group rate limits | Lower concurrency, back off and retry |
| Timeouts, `502`/`504` | Long reasoning before the first token; a local proxy cutting at 60s | Use streaming; raise client timeout to 180s+ |
| The model I want isn't listed | Didn't fetch/add it; the provider switch is off (Cherry Studio); not in the key's group | Re-check the steps above |

## What I could not confirm

- Cursor's official docs page (`cursor.com/docs/settings/api-keys`) currently describes BYOK for OpenAI, Anthropic, Google, Azure and AWS Bedrock only; it **does not mention an Override OpenAI Base URL field**. The Cursor steps above come from several third-party integration guides and Cursor-staff answers on the forum, and the UI may differ by version.
- The exact path `~/.continue/config.yaml` and where `secrets` values live weren't checked word-for-word on Continue's pages.
- Whether Cherry Studio leaves an existing `/v1` untouched isn't stated on its official docs page; only third-party articles mention it.

## References

- HZ AI guide: <https://hziai.cc/guide/>
- Cline: `https://docs.cline.bot/provider-config/openai-compatible`, `.../anthropic`
- Continue: `https://docs.continue.dev/reference`, `https://docs.continue.dev/customize/model-providers/top-level/openai`
- Cherry Studio docs repo: `CherryHQ/cherry-studio-website` (`pre-basic/settings/providers.md`, `pre-basic/providers/zi-ding-yi-fu-wu-shang.md`)
