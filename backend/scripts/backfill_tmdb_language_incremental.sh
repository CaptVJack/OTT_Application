#!/usr/bin/env bash
set -euo pipefail

# Incremental TMDB language backfill runner.
# Runs multiple batches until updates stall or max rounds reached.
#
# Usage:
#   TMDB_API_KEY=xxx backend/scripts/backfill_tmdb_language_incremental.sh
#   TMDB_API_KEY=xxx BACKFILL_BATCH_SIZE=3000 BACKFILL_ROUNDS=30 backend/scripts/backfill_tmdb_language_incremental.sh

API_BASE_URL="${TMDB_API_BASE_URL:-http://localhost:8000}"
BATCH_SIZE="${BACKFILL_BATCH_SIZE:-3000}"
ONLY_MISSING="${BACKFILL_ONLY_MISSING:-true}"
MAX_RETRIES="${BACKFILL_MAX_RETRIES:-2}"
REQUEST_DELAY_MS="${BACKFILL_REQUEST_DELAY_MS:-0}"
ROUNDS="${BACKFILL_ROUNDS:-20}"
SLEEP_BETWEEN_ROUNDS_SEC="${BACKFILL_SLEEP_SEC:-1}"
STALL_THRESHOLD_ROUNDS="${BACKFILL_STALL_ROUNDS:-3}"

PROJECT_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
if [[ -f "$PROJECT_ROOT/.env.local" ]]; then
  set -a
  # shellcheck source=/dev/null
  source "$PROJECT_ROOT/.env.local"
  set +a
fi
if [[ -f "$PROJECT_ROOT/.env" ]]; then
  set -a
  # shellcheck source=/dev/null
  source "$PROJECT_ROOT/.env"
  set +a
fi

if [[ -z "${TMDB_API_KEY:-}" ]]; then
  echo "[TMDB Incremental] TMDB_API_KEY is not set. Export it before running this script."
  exit 1
fi

echo "[TMDB Incremental] Starting with rounds=${ROUNDS}, batch_size=${BATCH_SIZE}"

echo "[TMDB Incremental] Initial stats:"
curl -sS "${API_BASE_URL}/movies/dataset/stats"
echo

stall_count=0
total_updated=0

for ((round=1; round<=ROUNDS; round++)); do
  payload=$(cat <<JSON
{
  "batch_size": ${BATCH_SIZE},
  "only_missing": ${ONLY_MISSING},
  "dry_run": false,
  "max_retries": ${MAX_RETRIES},
  "request_delay_ms": ${REQUEST_DELAY_MS}
}
JSON
)

  response=$(curl -sS -X POST "${API_BASE_URL}/movies/ingest/tmdb/language-backfill" \
    -H "Content-Type: application/json" \
    -d "${payload}")

  updated=$(printf "%s" "${response}" | /usr/local/bin/python3 -c 'import json,sys; obj=json.load(sys.stdin); print(obj.get("data",{}).get("updated_titles",0))')
  failed=$(printf "%s" "${response}" | /usr/local/bin/python3 -c 'import json,sys; obj=json.load(sys.stdin); print(obj.get("data",{}).get("failed_titles",0))')
  matched=$(printf "%s" "${response}" | /usr/local/bin/python3 -c 'import json,sys; obj=json.load(sys.stdin); print(obj.get("data",{}).get("matched_titles",0))')

  total_updated=$((total_updated + updated))

  echo "[TMDB Incremental] round=${round} updated=${updated} matched=${matched} failed=${failed} total_updated=${total_updated}"

  if [[ "${updated}" -eq 0 ]]; then
    stall_count=$((stall_count + 1))
  else
    stall_count=0
  fi

  if [[ "${stall_count}" -ge "${STALL_THRESHOLD_ROUNDS}" ]]; then
    echo "[TMDB Incremental] No updates for ${STALL_THRESHOLD_ROUNDS} consecutive rounds. Stopping early."
    break
  fi

  sleep "${SLEEP_BETWEEN_ROUNDS_SEC}"
done

echo "[TMDB Incremental] Final stats:"
curl -sS "${API_BASE_URL}/movies/dataset/stats"
echo
