#!/usr/bin/env bash
# POST /v1/responses (OpenAI Responses protocol)
. "$(dirname "$0")/_env.sh"
curl -sS --fail-with-body "$HZAPI_BASE_URL/v1/responses" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $HZAPI_API_KEY" \
  -d "{\"model\":\"$HZAPI_MODEL_RESPONSES\",\"input\":\"Write a five-step checklist for graceful shutdown of a microservice.\"}"
echo
