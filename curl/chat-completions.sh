#!/usr/bin/env bash
# POST /v1/chat/completions (OpenAI Chat Completions protocol)
. "$(dirname "$0")/_env.sh"
curl -sS --fail-with-body "$HZAPI_BASE_URL/v1/chat/completions" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $HZAPI_API_KEY" \
  -d "{\"model\":\"$HZAPI_MODEL_CHAT\",\"messages\":[{\"role\":\"user\",\"content\":\"Explain idempotent retries in one short paragraph.\"}]}"
echo
