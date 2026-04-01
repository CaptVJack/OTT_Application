#!/usr/bin/env bash
set -euo pipefail

# Refresh the local catalog from IMDb public datasets via running API.
# Usage:
#   IMDB_API_BASE_URL=http://localhost:8000 backend/scripts/refresh_imdb_catalog.sh

IMDB_API_BASE_URL="${IMDB_API_BASE_URL:-http://localhost:8000}"
MAX_TITLES="${IMDB_REFRESH_MAX_TITLES:-50000}"
MIN_VOTES="${IMDB_REFRESH_MIN_VOTES:-5}"
START_YEAR="${IMDB_REFRESH_START_YEAR_FROM:-1930}"
INCLUDE_MOVIES="${IMDB_REFRESH_INCLUDE_MOVIES:-true}"
INCLUDE_SERIES="${IMDB_REFRESH_INCLUDE_SERIES:-true}"

payload=$(cat <<JSON
{
  "max_titles": ${MAX_TITLES},
  "min_votes": ${MIN_VOTES},
  "include_movies": ${INCLUDE_MOVIES},
  "include_series": ${INCLUDE_SERIES},
  "start_year_from": ${START_YEAR}
}
JSON
)

printf "[IMDb Refresh] Posting ingest request to %s/movies/ingest/imdb\n" "$IMDB_API_BASE_URL"
response=$(curl -sS -X POST "$IMDB_API_BASE_URL/movies/ingest/imdb" \
  -H "Content-Type: application/json" \
  -d "$payload")
printf "%s\n" "$response"

printf "[IMDb Refresh] Current dataset stats:\n"
curl -sS "$IMDB_API_BASE_URL/movies/dataset/stats"
printf "\n"
