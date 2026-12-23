#!/usr/bin/env bash
# FIX-WIREID-ENGINE-ERROR-PROSE-001 — TS + repo-tools lane battery. Full un-piped logs.
set -u
R=/home/hunter/game-dev/LTS
E="$R/state/evidence/FIX-WIREID-ENGINE-ERROR-PROSE-001"
mkdir -p "$E"
step () {
  local name="$1"; shift
  "$@" > "$E/$name.log" 2>&1
  echo "STEP $name exit=$?"
}
cd "$R/apps/desktop"
step tsc npx tsc --noEmit
step vitest npx vitest run
cd "$R"
step audit-learner-copy python3 tools/audit_learner_copy.py
step validate-handoff python3 tools/validate_handoff.py --require-explicit-ledger-records
echo "BATTERY_TS_DONE"
