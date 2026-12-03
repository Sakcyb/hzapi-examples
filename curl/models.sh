#!/usr/bin/env bash
# GET /v1/models: run this first. 200 + a model array = URL, key and group are all fine.
. "$(dirname "$0")/_env.sh"
curl -sS --fail-with-body "$HZAPI_BASE_URL/v1/models" \
  -H "Authorization: Bearer $HZAPI_API_KEY"
echo
