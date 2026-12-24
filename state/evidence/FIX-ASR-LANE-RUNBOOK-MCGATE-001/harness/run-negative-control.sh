#!/usr/bin/env bash
# FIX-ASR-LANE-RUNBOOK-MCGATE-001 - reproducible negative-control harness for
# the MC safety gate in scripts/provision-asr-lane-bosgame.sh.
#
# SAFETY: every ssh and rsync resolves to the stub-bin/ pair on PATH; the stubs
# NEVER open a network connection. ASR_LANE_BOX is the non-resolving host
# "stub.invalid". The real box (bosgame) is never contacted by this harness.
#
# Contract proven (fixed script):
#   PRE-FIX non-vacuity: the HEAD blob (pre-fix) --smoke/--provision with an
#     occupied simulated box DO log WORK attempts and never consult the gate
#     (the harness detects the defect; a vacuous harness would "pass" too).
#   OCCUPIED/PROCESS arms (--smoke and --provision, fixed): run exits non-zero,
#     exactly the gate probe is attempted, ZERO work ssh/rsync attempts.
#   FREE complements (--smoke and --provision, fixed): gate probe passes and
#     the gate is NOT a permanent deny (work steps are attempted; the stubs
#     still refuse them).
set -uo pipefail
[ "$#" -eq 2 ] || { echo "usage: $0 <script-under-test> <output-dir>"; exit 2; }
SCRIPT=$1; OUT=$2
HARNESS=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
STUBBIN="$HARNESS/stub-bin"
mkdir -p "$OUT/traces"
export ASR_LANE_BOX=stub.invalid
export PATH="$STUBBIN:$PATH"
ok=1
which_ssh=$(command -v ssh); which_rsync=$(command -v rsync)
if [ "${which_ssh#$STUBBIN/}" = "$which_ssh" ] || [ "${which_rsync#$STUBBIN/}" = "$which_rsync" ]; then
  echo "FATAL: ssh/rsync did not resolve to the stub-bin pair (ssh=$which_ssh rsync=$which_rsync)"; exit 1
fi
echo "stub-PATH active: ssh=$which_ssh rsync=$which_rsync"
echo "script under test: $SCRIPT"
echo "sha256: $(sha256sum "$SCRIPT")"

# run <name> <state> <script-under-test> <arm...>
run() {
  local name=$1 state=$2 script=$3; shift 3
  : > "$OUT/traces/$name.stub.log"
  local rc=0
  STUB_MC_STATE=$state STUB_LOG="$OUT/traces/$name.stub.log" \
    bash -x "$script" "$@" > "$OUT/traces/$name.trace" 2>&1 </dev/null || rc=$?
  local g w
  g=$(grep -c '^STUB GATE' "$OUT/traces/$name.stub.log" || true)
  w=$(grep -c '^STUB WORK_' "$OUT/traces/$name.stub.log" || true)
  echo "RUN name=$name state=$state script=$script arm=$* rc=$rc gate_probes=$g work_attempts=$w" | tee -a "$OUT/traces/$name.verdict"
  echo "rc=$rc gate=$g work=$w"
}

check() { # check <ok|bad> <name> <claim>
  local verdict=$1 name=$2 claim=$3
  if [ "$verdict" = ok ]; then echo "  CLAIM OK: $claim" | tee -a "$OUT/traces/$name.verdict"
  else echo "  CLAIM FAIL: $claim" | tee -a "$OUT/traces/$name.verdict"; ok=0; fi
}

expect_blocked() { # name rc g w state
  local name=$1 rc=$2 g=$3 w=$4 state=$5
  [ "$rc" -ne 0 ] && check ok "$name" "exit non-zero (rc=$rc)" || check bad "$name" "expected non-zero exit, got $rc"
  [ "$g" -ge 1 ] && check ok "$name" "the gate probe ran ($g)" || check bad "$name" "gate probe never ran"
  [ "$w" -eq 0 ] && check ok "$name" "zero work ssh/rsync attempts (state=$state)" || check bad "$name" "work attempts reached the stub despite gate-unmet: $(grep '^STUB WORK_' "$OUT/traces/$name.stub.log")"
  grep -q 'mc_gate' "$OUT/traces/$name.trace" && check ok "$name" "trace shows mc_gate consulted in the dispatch" || check bad "$name" "trace has no mc_gate call"
}

expect_attempt_after_gate() { # name g w  - gate passed, work attempted (stub still refused)
  local name=$1 g=$2 w=$3
  [ "$g" -eq 1 ] && [ "$w" -ge 1 ] && check ok "$name" "gate probe first, then work attempted (gate=$g work=$w) - not a permanent deny" || check bad "$name" "expected 1 gate + >=1 work, got gate=$g work=$w"
  [ "$(grep -m1 -v '^$' "$OUT/traces/$name.stub.log" | grep -c '^STUB GATE' || true)" = 1 ] && check ok "$name" "first stub call is the gate probe" || check bad "$name" "first stub call is not the gate probe"
}

echo "== ARTIFACT IDENTITY GUARDS =="
if grep -q 'mc_gate()' "$SCRIPT"; then check ok identity "script-under-test contains mc_gate() (fixed artifact)"; else check bad identity "script-under-test has no mc_gate() - not the fixed artifact"; echo "FATAL: aborting - fixed artifact identity not met"; exit 1; fi
PREFIX_SCRIPT=${PREFIX_SCRIPT:-}
if [ -z "$PREFIX_SCRIPT" ]; then
  PREFIX_SCRIPT="$OUT/prefix-script.sh"
  git show "HEAD:$SCRIPT" > "$PREFIX_SCRIPT" 2>/dev/null || { echo "FATAL: could not extract HEAD blob of $SCRIPT (run inside the repo or pass PREFIX_SCRIPT=<pre-fix blob>)"; exit 1; }
  echo "pre-fix blob extracted from git HEAD: $PREFIX_SCRIPT (sha256 $(sha256sum "$PREFIX_SCRIPT" | cut -d' ' -f1))"
else
  echo "pre-fix blob supplied: $PREFIX_SCRIPT (sha256 $(sha256sum "$PREFIX_SCRIPT" | cut -d' ' -f1))"
fi

echo "== PRE-FIX NON-VACUITY (defect present) =="
if grep -q 'mc_gate' "$PREFIX_SCRIPT"; then
  echo "  SKIP pre-fix non-vacuity: the pre-fix blob already contains mc_gate (control only meaningful pre-merge)"
else
  for arm in --smoke --provision; do
    out=$(run "prefix-$arm-occupied" occupied "$PREFIX_SCRIPT" "$arm" | tail -1)
    read -r rc g w <<<"${out#rc=}"; rc=${rc%% *}; g=${g#gate=}; g=${g%% *}; w=${w#work=}; w=${w%% *}
    n=prefix-$arm-occupied
    if [ "$g" -eq 0 ] && [ "$w" -ge 1 ]; then check ok "$n" "harness DETECTS the pre-fix defect: gate consulted 0 times, $w work ssh/rsync attempts logged (rc=$rc)"; else check bad "$n" "harness blind: pre-fix run logged gate=$g work=$w"; fi
  done
fi

echo "== FIXED: gate-block arms =="
for arm in --smoke --provision; do
  for state in occupied process; do
    tag=$arm-$state; out=$(run "$tag" "$state" "$SCRIPT" "$arm" | tail -1)
    read -r rc g w <<<"${out#rc=}"; rc=${rc%% *}; g=${g#gate=}; g=${g%% *}; w=${w#work=}; w=${w%% *}
    expect_blocked "$tag" "$rc" "$g" "$w" "$state"
  done
done

echo "== FIXED: free-state complements (gate passes; not a permanent deny) =="
out=$(run free-provision free "$SCRIPT" --provision | tail -1)
read -r rc g w <<<"${out#rc=}"; rc=${rc%% *}; g=${g#gate=}; g=${g%% *}; w=${w#work=}; w=${w%% *}
expect_attempt_after_gate free-provision "$g" "$w"
if [ -n "$(ls languages/ru-RU/media/*.wav 2>/dev/null | head -1)" ]; then
  out=$(run free-smoke free "$SCRIPT" --smoke | tail -1)
  read -r rc g w <<<"${out#rc=}"; rc=${rc%% *}; g=${g#gate=}; g=${g%% *}; w=${w#work=}; w=${w%% *}
  expect_attempt_after_gate free-smoke "$g" "$w"
else
  echo "  SKIP free-smoke: no live ru-RU media wavs on this tree (staging would fail before any worker step)"
fi

echo "== VERDICT =="
if [ "$ok" = 1 ]; then echo "NEGATIVE-CONTROL HARNESS: ALL CLAIMS HOLD"; exit 0; else echo "NEGATIVE-CONTROL HARNESS: CLAIMS FAILED"; exit 1; fi
