"""GET /v1/models: the first thing to run. A 200 + model list proves URL, key and group binding."""
from openai import OpenAI

from common import API_KEY, OPENAI_BASE_URL

client = OpenAI(api_key=API_KEY, base_url=OPENAI_BASE_URL)
for m in client.models.list():
    print(m.id)
