#!/usr/bin/env bash
set -euo pipefail

# Backfill original_language for existing titles using TMDB find API.
# Requires TMDB_API_KEY in backend environment.
#
# Usage examples:
#   TMDB_API_KEY=xxx backend/scripts/backfill_tmdb_language.sh
#   TMDB_API_KEY=xxx BACKFILL_BATCH_SIZE=10000 BACKFILL_DRY_RUN=true backend/scripts/backfill_tmdb_language.sh

API_BASE_URL="${TMDB_API_BASE_URL:-http://localhost:8000}"
BATCH_SIZE="${BACKFILL_BATCH_SIZE:-5000}"
ONLY_MISSING="${BACKFILL_ONLY_MISSING:-true}"
DRY_RUN="${BACKFILL_DRY_RUN:-false}"
MAX_RETRIES="${BACKFILL_MAX_RETRIES:-2}"
REQUEST_DELAY_MS="${BACKFILL_REQUEST_DELAY_MS:-0}"

if [[ -z "${TMDB_API_KEY:-}" ]]; then
  echo "[TMDB Backfill] TMDB_API_KEY is not set. Export it before running this script."
  exit 1
fi

payload=$(cat <<JSON
{
  "batch_size": ${BATCH_SIZE},
  "only_missing": ${ONLY_MISSING},
  "dry_run": ${DRY_RUN},
  "max_retries": ${MAX_RETRIES},
  "request_delay_ms": ${REQUEST_DELAY_MS}
}
JSON
)

echo "[TMDB Backfill] Dataset stats before:"
curl -sS "${API_BASE_URL}/movies/dataset/stats"
echo

echo "[TMDB Backfill] Running language backfill: batch_size=${BATCH_SIZE}, only_missing=${ONLY_MISSING}, dry_run=${DRY_RUN}, max_retries=${MAX_RETRIES}, request_delay_ms=${REQUEST_DELAY_MS}"
curl -sS -X POST "${API_BASE_URL}/movies/ingest/tmdb/language-backfill" \
  -H "Content-Type: application/json" \
  -d "${payload}"
echo

echo "[TMDB Backfill] Dataset stats after:"
curl -sS "${API_BASE_URL}/movies/dataset/stats"
echo
