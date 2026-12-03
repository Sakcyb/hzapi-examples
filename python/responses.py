"""POST /v1/responses via the official openai SDK (base_url ends with /v1)."""
from openai import OpenAI

from common import API_KEY, MODEL_RESPONSES, OPENAI_BASE_URL

client = OpenAI(api_key=API_KEY, base_url=OPENAI_BASE_URL, timeout=180)
resp = client.responses.create(
    model=MODEL_RESPONSES,
    input="Write a five-step checklist for graceful shutdown of a microservice.",
)
print(resp.output_text)
