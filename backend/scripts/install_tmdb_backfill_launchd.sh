#!/usr/bin/env bash
set -euo pipefail

# Install a daily launchd job that runs TMDB language backfill incrementally.
#
# Usage:
#   TMDB_API_KEY=xxx backend/scripts/install_tmdb_backfill_launchd.sh
# Optional overrides:
#   BACKFILL_HOUR=2 BACKFILL_MINUTE=30 BACKFILL_BATCH_SIZE=3000 BACKFILL_ROUNDS=20

JOB_LABEL="com.cinemamatch.tmdb-language-backfill"
PLIST_PATH="$HOME/Library/LaunchAgents/${JOB_LABEL}.plist"
LOG_DIR="$HOME/Library/Logs"
STDOUT_LOG="$LOG_DIR/${JOB_LABEL}.out.log"
STDERR_LOG="$LOG_DIR/${JOB_LABEL}.err.log"

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
INCREMENTAL_SCRIPT="$SCRIPT_DIR/backfill_tmdb_language_incremental.sh"

BACKFILL_HOUR="${BACKFILL_HOUR:-2}"
BACKFILL_MINUTE="${BACKFILL_MINUTE:-30}"
BACKFILL_BATCH_SIZE="${BACKFILL_BATCH_SIZE:-3000}"
BACKFILL_ROUNDS="${BACKFILL_ROUNDS:-20}"
BACKFILL_ONLY_MISSING="${BACKFILL_ONLY_MISSING:-true}"
BACKFILL_MAX_RETRIES="${BACKFILL_MAX_RETRIES:-2}"
BACKFILL_REQUEST_DELAY_MS="${BACKFILL_REQUEST_DELAY_MS:-50}"
BACKFILL_SLEEP_SEC="${BACKFILL_SLEEP_SEC:-1}"
BACKFILL_STALL_ROUNDS="${BACKFILL_STALL_ROUNDS:-3}"

if [[ ! -x "$INCREMENTAL_SCRIPT" ]]; then
  echo "[launchd install] Missing or non-executable script: $INCREMENTAL_SCRIPT"
  exit 1
fi

mkdir -p "$HOME/Library/LaunchAgents" "$LOG_DIR"

cat > "$PLIST_PATH" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key>
  <string>${JOB_LABEL}</string>

  <key>ProgramArguments</key>
  <array>
    <string>/bin/bash</string>
    <string>${INCREMENTAL_SCRIPT}</string>
  </array>

  <key>EnvironmentVariables</key>
  <dict>
    <key>BACKFILL_BATCH_SIZE</key>
    <string>${BACKFILL_BATCH_SIZE}</string>
    <key>BACKFILL_ROUNDS</key>
    <string>${BACKFILL_ROUNDS}</string>
    <key>BACKFILL_ONLY_MISSING</key>
    <string>${BACKFILL_ONLY_MISSING}</string>
    <key>BACKFILL_MAX_RETRIES</key>
    <string>${BACKFILL_MAX_RETRIES}</string>
    <key>BACKFILL_REQUEST_DELAY_MS</key>
    <string>${BACKFILL_REQUEST_DELAY_MS}</string>
    <key>BACKFILL_SLEEP_SEC</key>
    <string>${BACKFILL_SLEEP_SEC}</string>
    <key>BACKFILL_STALL_ROUNDS</key>
    <string>${BACKFILL_STALL_ROUNDS}</string>
    <key>TMDB_API_BASE_URL</key>
    <string>http://localhost:8000</string>
  </dict>

  <key>StartCalendarInterval</key>
  <dict>
    <key>Hour</key>
    <integer>${BACKFILL_HOUR}</integer>
    <key>Minute</key>
    <integer>${BACKFILL_MINUTE}</integer>
  </dict>

  <key>RunAtLoad</key>
  <false/>

  <key>StandardOutPath</key>
  <string>${STDOUT_LOG}</string>
  <key>StandardErrorPath</key>
  <string>${STDERR_LOG}</string>
</dict>
</plist>
PLIST

plutil -lint "$PLIST_PATH" >/dev/null

launchctl bootout "gui/$(id -u)/${JOB_LABEL}" >/dev/null 2>&1 || true
launchctl bootstrap "gui/$(id -u)" "$PLIST_PATH"
launchctl enable "gui/$(id -u)/${JOB_LABEL}"

echo "[launchd install] Installed: $PLIST_PATH"
echo "[launchd install] Schedule: daily at ${BACKFILL_HOUR}:$(printf '%02d' "$BACKFILL_MINUTE")"
echo "[launchd install] Logs: $STDOUT_LOG and $STDERR_LOG"
echo "[launchd install] Ensure TMDB_API_KEY is set in backend/.env or backend/.env.local"
