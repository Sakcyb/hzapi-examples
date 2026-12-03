#!/usr/bin/env bash
# POST /v1/messages (Anthropic Messages protocol). Header is x-api-key, as in the official HZ AI guide.
. "$(dirname "$0")/_env.sh"
curl -sS --fail-with-body "$HZAPI_BASE_URL/v1/messages" \
  -H "x-api-key: $HZAPI_API_KEY" \
  -H "anthropic-version: 2023-06-01" \
  -H "content-type: application/json" \
  -d "{\"model\":\"$HZAPI_MODEL_MESSAGES\",\"max_tokens\":1024,\"messages\":[{\"role\":\"user\",\"content\":\"What is cancellation safety in async Rust? Keep it short.\"}]}"
echo
