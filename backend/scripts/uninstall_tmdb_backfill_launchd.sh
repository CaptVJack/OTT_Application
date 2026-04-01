#!/usr/bin/env bash
set -euo pipefail

JOB_LABEL="com.cinemamatch.tmdb-language-backfill"
PLIST_PATH="$HOME/Library/LaunchAgents/${JOB_LABEL}.plist"

launchctl bootout "gui/$(id -u)/${JOB_LABEL}" >/dev/null 2>&1 || true
launchctl disable "gui/$(id -u)/${JOB_LABEL}" >/dev/null 2>&1 || true

if [[ -f "$PLIST_PATH" ]]; then
  rm -f "$PLIST_PATH"
  echo "[launchd uninstall] Removed $PLIST_PATH"
else
  echo "[launchd uninstall] No plist found at $PLIST_PATH"
fi
