# LLM streaming stops mid-response? Fixing "stream disconnected before completion", incomplete chunked read and 504s

> Checked on 2026-12-04 against the vendors' public docs and HZ AI's official guide (<https://hziai.cc/guide/>). All keys are placeholders (`sk-xxxx`).

The symptom looks like one bug but has many names:

- Codex CLI: `stream disconnected before completion`
- Python: `httpx.RemoteProtocolError: peer closed connection without sending complete message body (incomplete chunked read)` or `openai.APIConnectionError`
- Browser: `net::ERR_INCOMPLETE_CHUNKED_ENCODING`
- Node: `ECONNRESET`, or a stream that just ends with no final event
- A 502/504/524 after a long "thinking" pause

They share one cause: **the HTTP connection closed before the stream said it was finished.** Usually that is something between you and the model (a proxy, VPN, firewall, load balancer or your own client timeout), not the model. Here is how to find which hop, then fix it. Examples use [HZAPI (HZ AI)](https://hziai.cc/?utm_source=github&utm_medium=docs&utm_campaign=streaming-disconnects), a gateway I maintain, but nothing here is specific to it.

## Step 0: was it really interrupted?

Don't assume a short answer is a broken stream. Look at how it ended:

| Protocol | A complete stream ends with | If it ended otherwise |
|---|---|---|
| Chat Completions | a chunk with `finish_reason` set, then `data: [DONE]` | `finish_reason: "length"` means you hit `max_tokens`, so raise the cap |
| Responses | a `response.completed` event | `response.incomplete` means a limit such as max output tokens cut it |
| Anthropic Messages | `message_delta` (with `stop_reason`), then `message_stop` | `stop_reason: "max_tokens"` is your cap, not the network |

Treat "connection closed with no terminal event" as the definition of an interrupted stream, and check for it in code.

## Step 1: bypass your stack with `curl -N`

```bash
export HZAPI_API_KEY="sk-xxxx"
curl -N -sS https://api.hzapi.vip/v1/chat/completions \
  -H "Authorization: Bearer $HZAPI_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"deepseek-v4-pro","stream":true,"messages":[{"role":"user","content":"Count from 1 to 300, one number per line."}]}'
```

`-N` turns off curl's own buffering; without it you will misread your own test. (`deepseek-v4-pro` is the example from HZ AI's guide; use an ID from your key's `/v1/models` list.)

- **Completes cleanly from curl** → the gateway is fine; the problem is in your client, proxy or network path.
- **Also dies** → the path to the gateway is the problem (VPN, corporate proxy, flaky network), or a timeout on your side that curl shares.

Run the same curl from a different network (phone hotspot) to separate "my network" from "my code".

## Step 2: client read timeouts

The read timeout has to cover the longest **silence** between bytes, not the whole response. A reasoning model can be quiet for a minute before its first token. HZ AI's own troubleshooting table recommends a 180 s+ client timeout and streaming for long generations ([guide, section 15](https://hziai.cc/guide/?utm_source=github&utm_medium=docs&utm_campaign=streaming-disconnects)).

Python (OpenAI SDK):

```python
import os, httpx
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["HZAPI_API_KEY"],
    base_url="https://api.hzapi.vip/v1",
    timeout=httpx.Timeout(connect=10.0, read=300.0, write=30.0, pool=10.0),
    max_retries=2,
)

stream = client.chat.completions.create(
    model="deepseek-v4-pro",
    messages=[{"role": "user", "content": "Write a long answer."}],
    stream=True,
)
finished = False
for chunk in stream:
    choice = chunk.choices[0] if chunk.choices else None
    if choice and choice.delta.content:
        print(choice.delta.content, end="", flush=True)
    if choice and choice.finish_reason:
        finished = True
if not finished:
    print("\n[stream ended without a finish_reason: treat as interrupted]")
```

Node (OpenAI SDK):

```js
import OpenAI from "openai";

const client = new OpenAI({
  apiKey: process.env.HZAPI_API_KEY,
  baseURL: "https://api.hzapi.vip/v1",
  timeout: 300_000,   // ms
  maxRetries: 2,
});

const stream = await client.chat.completions.create({
  model: "deepseek-v4-pro",
  messages: [{ role: "user", content: "Write a long answer." }],
  stream: true,
});
let finished = false;
for await (const chunk of stream) {
  const c = chunk.choices?.[0];
  if (c?.delta?.content) process.stdout.write(c.delta.content);
  if (c?.finish_reason) finished = true;
}
if (!finished) console.log("\n[no finish_reason: treat as interrupted]");
```

Create **one** client and reuse it so pooled connections stay warm.

## Step 3: a proxy you control (nginx and friends)

If your traffic goes through your own nginx, its defaults hurt SSE in two ways: response buffering is on, and `proxy_read_timeout` is 60 s of silence. HZ AI's guide names the 60 s cut-off as the usual cause of "stream broke halfway" behind a company proxy. For the location that forwards LLM traffic:

```nginx
location / {
    proxy_pass https://api.hzapi.vip;
    proxy_ssl_server_name on;
    proxy_set_header Host api.hzapi.vip;

    proxy_buffering off;          # flush each SSE event immediately
    proxy_cache off;
    proxy_http_version 1.1;
    proxy_set_header Connection "";

    proxy_read_timeout 600s;      # default is 60s of silence
    proxy_send_timeout 600s;
}
```

Reload with `nginx -t && systemctl reload nginx`. Also make sure compression is not applied to `text/event-stream`, because compressors buffer too.

Other hops have their own idle limits: corporate firewalls and NAT devices often drop connections that are silent for 30 to 120 seconds, and a CDN in front of your own origin has its own idle timer (Cloudflare surfaces it as a 524 after about 100 seconds without bytes). If you run a CDN or load balancer in front of a self-hosted gateway, raise or stream around that limit.

## Step 4: retry, and keep the partial text

A stream cannot be resumed server-side. For a late drop, keep what you received and ask the model to continue instead of starting over:

```python
import time
from openai import APIConnectionError, APITimeoutError

class StreamInterrupted(Exception):
    pass

def stream_with_continue(client, model, messages, retries=3):
    text = ""
    for attempt in range(retries + 1):
        try:
            msgs = list(messages)
            if text:
                msgs += [
                    {"role": "assistant", "content": text},
                    {"role": "user", "content": "Continue exactly where you stopped. Do not repeat anything."},
                ]
            finished = False
            for chunk in client.chat.completions.create(model=model, messages=msgs, stream=True):
                c = chunk.choices[0] if chunk.choices else None
                if c and c.delta.content:
                    text += c.delta.content
                if c and c.finish_reason:
                    finished = True
            if finished:
                return text
            raise StreamInterrupted()  # no terminal event
        except (APIConnectionError, APITimeoutError, StreamInterrupted):
            if attempt == retries:
                raise
            time.sleep(2 ** attempt)   # 1s, 2s, 4s
    return text
```

Retry on connection errors and 5xx, but not on 4xx (a 401 or 404 will never succeed on retry). For 429 use exponential backoff with jitter.

## Quick decision table

| Observation | Likely hop | Fix |
|---|---|---|
| curl -N completes, your app dies | client timeout or client bug | Step 2 |
| Dies at almost exactly 60 s of silence | nginx/proxy `proxy_read_timeout` | Step 3 |
| Dies at about 100 s behind a CDN (524) | CDN idle timer | stream through it or raise the limit |
| Text arrives in one burst at the end | buffering | `proxy_buffering off`, disable compression |
| Dies only on VPN or corporate network | firewall idle timeout | Another network; shorter silences by streaming |
| Always stops at the same length | `max_tokens` / output cap | raise the cap |

If the stream also fails from curl on several networks, ask your gateway's support with: the last 4 characters of your key, the model name and the time. Never the full key.

---

*Disclosure: I maintain HZAPI. Working Python, Node and curl examples against an OpenAI-compatible gateway are in [Sakcyb/hzapi-examples](https://github.com/Sakcyb/hzapi-examples) (MIT). Billing is usage-based and live rates are on the HZ AI model plaza, so I quote none.*
