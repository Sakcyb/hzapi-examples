"""POST /v1/chat/completions via the official openai SDK (base_url ends with /v1)."""
import sys

from openai import OpenAI

from common import API_KEY, MODEL_CHAT, OPENAI_BASE_URL

client = OpenAI(api_key=API_KEY, base_url=OPENAI_BASE_URL, timeout=180)
messages = [{"role": "user", "content": "Explain idempotent retries in one short paragraph."}]

if "--stream" in sys.argv:
    # Streaming keeps the connection alive for slow "thinking" models.
    stream = client.chat.completions.create(
        model=MODEL_CHAT,
        messages=messages,
        stream=True,
        stream_options={"include_usage": True},
    )
    for chunk in stream:
        if chunk.choices and chunk.choices[0].delta.content:
            print(chunk.choices[0].delta.content, end="", flush=True)
    print()
else:
    resp = client.chat.completions.create(model=MODEL_CHAT, messages=messages)
    print(resp.choices[0].message.content)
    print("usage:", resp.usage)
