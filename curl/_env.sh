# Sourced by the other scripts. Loads ../.env when present.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [ -f "$here/../.env" ]; then set -a; . "$here/../.env"; set +a; fi
: "${HZAPI_API_KEY:?Set HZAPI_API_KEY (see .env.example)}"
HZAPI_BASE_URL="${HZAPI_BASE_URL:-https://api.hzapi.vip}"
HZAPI_BASE_URL="${HZAPI_BASE_URL%/}"
HZAPI_MODEL_CHAT="${HZAPI_MODEL_CHAT:-deepseek-v4-pro}"
HZAPI_MODEL_RESPONSES="${HZAPI_MODEL_RESPONSES:-gpt-6.2-astra}"
HZAPI_MODEL_MESSAGES="${HZAPI_MODEL_MESSAGES:-claude-fable-5-2}"
