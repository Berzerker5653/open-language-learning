#!/usr/bin/env bash
# ARCH-HOTSPOT-2026-12-20 — FE lane-tier gate battery (re-runnable).
# Usage: gates.sh <label>   (e.g. before | after)
# Logs full outputs beside this script; prints the exit set + counts.
set -u
LABEL="${1:?usage: gates.sh <label>}"
EV="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$(git rev-parse --show-toplevel)/apps/desktop" || exit 1
TOUCHED="src/journeys/harness.tsx src/journeys/ru-modality.journey.tsx src/journeys/upperband-sequence.journey.tsx"

echo "== [$LABEL] vitest run (apps/desktop, full) =="
npx vitest run > "$EV/$LABEL-vitest.log" 2>&1
echo "VITEST_EXIT[$LABEL]: $?"
grep -E "Test Files|Tests  " "$EV/$LABEL-vitest.log" | tail -2

echo "== [$LABEL] tsc --noEmit (apps/desktop) =="
npx tsc --noEmit > "$EV/$LABEL-tsc.log" 2>&1
echo "TSC_EXIT[$LABEL]: $?"

echo "== [$LABEL] eslint --max-warnings 0 (touched files) =="
# shellcheck disable=SC2086
npx eslint --max-warnings 0 $TOUCHED > "$EV/$LABEL-eslint.log" 2>&1
echo "ESLINT_EXIT[$LABEL]: $?"

echo "== [$LABEL] prettier --check (touched files) =="
# shellcheck disable=SC2086
npx prettier --check $TOUCHED > "$EV/$LABEL-prettier.log" 2>&1
echo "PRETTIER_EXIT[$LABEL]: $?"

echo "== [$LABEL] capture-harness builds (harness.tsx non-vitest consumers) =="
npx vite build -c vite.mobile-harness.config.ts > "$EV/$LABEL-build-mobile.log" 2>&1
echo "BUILD_MOBILE_EXIT[$LABEL]: $?"
npx vite build -c vite.history-harness.config.ts > "$EV/$LABEL-build-history.log" 2>&1
echo "BUILD_HISTORY_EXIT[$LABEL]: $?"

echo "BATTERY_COMPLETE[$LABEL]"
