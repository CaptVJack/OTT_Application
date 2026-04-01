#!/usr/bin/env bash
set -euo pipefail

JOB_LABEL="com.cinemamatch.tmdb-language-backfill"
PLIST_PATH="$HOME/Library/LaunchAgents/${JOB_LABEL}.plist"

if [[ -f "$PLIST_PATH" ]]; then
  echo "[launchd status] plist: $PLIST_PATH"
  plutil -lint "$PLIST_PATH" || true
else
  echo "[launchd status] plist not found: $PLIST_PATH"
fi

echo "[launchd status] launchctl print"
launchctl print "gui/$(id -u)/${JOB_LABEL}" 2>/dev/null || echo "job not loaded"
