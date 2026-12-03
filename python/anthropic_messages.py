"""POST /v1/messages via the official anthropic SDK.

base_url is the ROOT address WITHOUT /v1; the SDK appends /v1/messages itself.
"""
from anthropic import Anthropic

from common import API_KEY, MODEL_MESSAGES, ROOT_URL

client = Anthropic(api_key=API_KEY, base_url=ROOT_URL, timeout=180)
msg = client.messages.create(
    model=MODEL_MESSAGES,
    max_tokens=1024,
    messages=[{"role": "user", "content": "What is cancellation safety in async Rust? Keep it short."}],
)
print("".join(block.text for block in msg.content if block.type == "text"))
