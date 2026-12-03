"""Shared settings for the samples. Reads .env (if present) and the environment."""
import os
import sys

try:
    from dotenv import load_dotenv

    load_dotenv()  # looks for .env in the current dir / parents
except ImportError:  # python-dotenv is optional
    pass


def _need(name: str) -> str:
    value = os.environ.get(name, "").strip()
    if not value:
        sys.exit(f"Missing {name}. Copy .env.example to .env (or export it) first.")
    return value


API_KEY = _need("HZAPI_API_KEY")
# Root address, no /v1 (Anthropic clients use it directly).
ROOT_URL = os.environ.get("HZAPI_BASE_URL", "https://api.hzapi.vip").rstrip("/")
# OpenAI SDKs need the /v1 base.
OPENAI_BASE_URL = ROOT_URL + "/v1"

MODEL_CHAT = os.environ.get("HZAPI_MODEL_CHAT", "deepseek-v4-pro")
MODEL_RESPONSES = os.environ.get("HZAPI_MODEL_RESPONSES", "gpt-6.2-astra")
MODEL_MESSAGES = os.environ.get("HZAPI_MODEL_MESSAGES", "claude-fable-5-2")
