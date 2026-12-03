# OpenAI SDK with a custom base_url: fixing 404 "Invalid URL (POST /chat/completions)", 401 and model_not_found

> Checked on 2026-12-04 against the vendors' public docs and HZ AI's official guide (<https://hziai.cc/guide/>). All keys are placeholders (`sk-xxxx`).

You changed `base_url` to a third-party OpenAI-compatible gateway and got one of these:

```text
openai.NotFoundError: Error code: 404 - {'message': 'Invalid URL (POST /chat/completions)'}
openai.AuthenticationError: Error code: 401 - ...
openai.NotFoundError: Error code: 404 - ... model_not_found ...
```

All three are "not found / not allowed" errors but they mean different things, and the SDK will tell you which one if you look at the right thing. Examples use [HZAPI (HZ AI)](https://hziai.cc/?utm_source=github&utm_medium=docs&utm_campaign=openai-sdk-custom-base-url), a gateway I maintain; the flow works for any OpenAI-compatible endpoint.

## The one rule

The official OpenAI SDKs treat `base_url` as the **prefix** and append the resource path to it (`/chat/completions`, `/responses`, `/models`). So the prefix must already contain the version segment:

| You set `base_url` to | SDK calls | Result |
|---|---|---|
| `https://api.hzapi.vip` | `https://api.hzapi.vip/chat/completions` | 404 `Invalid URL (POST /chat/completions)` |
| `https://api.hzapi.vip/v1` | `https://api.hzapi.vip/v1/chat/completions` | works |
| `https://api.hzapi.vip/v1/chat/completions` | `.../v1/chat/completions/chat/completions` | 404 |
| `https://api.hzapi.vip/v1/` | `.../v1/chat/completions` | works (trailing slash is harmless) |

Anthropic-style clients are the other way round (they want the root, no `/v1`). HZ AI's guide has the full table per client: [guide, section 02](https://hziai.cc/guide/?utm_source=github&utm_medium=docs&utm_campaign=openai-sdk-custom-base-url).

## Step 1: print the URL the SDK is really using

Don't guess. Python:

```python
import os, httpx
from openai import OpenAI

def log_request(request: httpx.Request):
    print(">>", request.method, request.url)

client = OpenAI(
    api_key=os.environ["HZAPI_API_KEY"],
    base_url="https://api.hzapi.vip/v1",
    http_client=httpx.Client(event_hooks={"request": [log_request]}),
)
print("base_url:", client.base_url)

client.models.list()    # free call, no tokens used
```

The `>>` line is the truth. If it shows `/chat/completions` with no `/v1`, you found your 404. You can also set `OPENAI_LOG=debug` in the environment; the SDK then logs requests itself.

Node:

```js
import OpenAI from "openai";

const client = new OpenAI({
  apiKey: process.env.HZAPI_API_KEY,
  baseURL: "https://api.hzapi.vip/v1",
});
console.log("baseURL:", client.baseURL);

const models = await client.models.list();   // free call
for await (const m of models) console.log(m.id);
```

`client.models.list()` doubles as the connectivity test: it hits `GET /v1/models`, spends nothing, and shows which model IDs your key can use.

## Step 2: read the status code correctly

| Status | What it means | What to do |
|---|---|---|
| `404` with a path in the message (`Invalid URL (POST /chat/completions)`) | The **path** doesn't exist on that host | Fix `base_url` as above |
| `404`/`400` mentioning `model_not_found` or "model does not exist" | The path is fine; the **model ID** isn't available to this key | Take an ID from `models.list()`. On HZAPI a key is bound to one group and the group decides the models |
| `401` | Path and model are fine; the **key** was rejected: truncated, stray whitespace/newline, or a key from a different site | Re-copy it; `echo ${HZAPI_API_KEY:0:6}` to check it's loaded |
| `403` | Key valid, but balance or sub-token quota is used up | Check the console |
| `410` | You still use a retired host | HZAPI's retired host is `zlapi.hzapi.vip`; switch to `https://api.hzapi.vip` |
| `429` | Burst limits | Back off with jitter: 1 s, 2 s, 4 s |

Tip: a `401` is *good news* for URL debugging. It proves the URL is right and only the key is wrong.

## Step 3: use environment variables so tools inherit it

The official SDKs read `OPENAI_API_KEY` and `OPENAI_BASE_URL` when you don't pass them:

```bash
export OPENAI_BASE_URL="https://api.hzapi.vip/v1"
export OPENAI_API_KEY="$HZAPI_API_KEY"
```

```python
from openai import OpenAI
client = OpenAI()          # picks both up from the environment
print(client.chat.completions.create(
    model="deepseek-v4-pro",    # an ID from your models.list()
    messages=[{"role": "user", "content": "ping"}],
).choices[0].message.content)
```

Many tools built on the SDK (LangChain-style wrappers, agents, notebooks) honour the same variables, which is why a single `export` often fixes "my tool ignores my base URL". If a tool has its own field, it usually wants the same `/v1` form.

## Step 4: when the model is a "Responses" model

Some models are served through the Responses API, not Chat Completions. Same base URL, different method:

```python
r = client.responses.create(model="gpt-6.2-astra", input="ping")
print(r.output_text)
```

`gpt-6.2-astra` is the Responses example in HZ AI's own guide. If a model works on `/v1/responses` but fails on `/v1/chat/completions` (or the reverse), that's about the model's group and protocol, not about `base_url`.

## Checklist

1. `base_url` ends exactly at `/v1` (Anthropic clients: no `/v1`).
2. `client.models.list()` returns IDs.
3. The `model` string is copied from that list.
4. The key has no spaces or newline (`.strip()` it if it comes from a file).
5. For streams that die halfway, see [this guide](https://github.com/Sakcyb/hzapi-examples/blob/main/docs/en/06-streaming-disconnects.md).

When you ask for help, send only the last 4 characters of the key, the model name and the time. Never the full key.

---

*Disclosure: I maintain HZAPI. Runnable Python, Node and curl samples are in [Sakcyb/hzapi-examples](https://github.com/Sakcyb/hzapi-examples) (MIT). Billing is usage-based; live rates are on the HZ AI model plaza, so I quote none.*
