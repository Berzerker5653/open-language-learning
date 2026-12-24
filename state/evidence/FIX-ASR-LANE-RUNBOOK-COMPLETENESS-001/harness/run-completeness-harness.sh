#!/usr/bin/env bash
# FIX-ASR-LANE-RUNBOOK-COMPLETENESS-001 - reproducible negative-control harness
# for the --check md5-identity gate and the --provision venv bootstrap in
# scripts/provision-asr-lane-bosgame.sh.
#
# SAFETY: every ssh and rsync resolves to the stub-bin/ pair on PATH; the stubs
# NEVER open a network connection (pip-install heredocs are LOGGED, never
# executed; the jmdict curl heredoc is refused). ASR_LANE_BOX is the
# non-resolving host "stub.invalid". The real box (bosgame) is never contacted.
#
# FAITHFULNESS: the stub ssh EXECUTES the remote_check() body for real with
# HOME pointed at a freshly seeded fake lane tree, so the actual md5-comparison
# logic under test runs against fake files whose bytes the harness controls.
#
# Claims (fixed artifact): matching lane copy PASSes the md5 gate (11 PASS +
# 1 WARN on a healthy fake tree); a STALE copy FAILS CLOSED naming both hashes;
# a MISSING copy FAILS; --provision emits the venv bootstrap (create + all four
# pins) exactly when the venv is absent and NONE when present.
# Non-vacuity (pre-fix blob, sha-pinned): the old presence-only gate passed a
# STALE copy green, and the old provision logged no venv/pin command at all.
set -uo pipefail
[ -f scripts/qa-asr.py ] && [ -f scripts/provision-asr-lane-bosgame.sh ] || { echo "FATAL: run from the repo root"; exit 2; }
[ $# -eq 1 ] || { echo "usage: $0 <output-dir>"; exit 2; }
HARNESS=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
STUBBIN="$HARNESS/stub-bin"
PREFIX="$HARNESS/pre-fix-script.sh"
OUT=$1
SCRIPT=${SCRIPT:-scripts/provision-asr-lane-bosgame.sh}
mkdir -p "$OUT/traces"
ok=1
export ASR_LANE_BOX=stub.invalid
export PATH="$STUBBIN:$PATH"
which_ssh=$(command -v ssh); which_rsync=$(command -v rsync)
if [ "${which_ssh#$STUBBIN/}" = "$which_ssh" ] || [ "${which_rsync#$STUBBIN/}" = "$which_rsync" ]; then
  echo "FATAL: ssh/rsync did not resolve to the stub-bin pair (ssh=$which_ssh rsync=$which_rsync)"; exit 1
fi
echo "stub-PATH active: ssh=$which_ssh rsync=$which_rsync"
echo "script under test: $SCRIPT (sha256 $(sha256sum "$SCRIPT" | cut -d' ' -f1))"
[ -f "$PREFIX" ] || { echo "FATAL: pre-fix blob copy missing at $PREFIX"; exit 1; }
grep -q 'pre-fix-script.sha256' /dev/null 2>/dev/null
if [ -f "$HARNESS/pre-fix-script.sha256" ]; then
  ( cd "$HARNESS" && sha256sum -c pre-fix-script.sha256 ) || { echo "FATAL: pre-fix blob pin mismatch"; exit 1; }
fi
echo "pre-fix blob: $PREFIX (sha256 $(sha256sum "$PREFIX" | cut -d' ' -f1))"

check() { # check <ok|bad> <name> <claim>
  local verdict=$1 name=$2 claim=$3
  if [ "$verdict" = ok ]; then echo "  CLAIM OK: $claim" | tee -a "$OUT/traces/$name.verdict"
  else echo "  CLAIM FAIL: $claim" | tee -a "$OUT/traces/$name.verdict"; ok=0; fi
}

REPO_QA_MD5=$(md5sum scripts/qa-asr.py | cut -d' ' -f1)
FAKE=${TMPDIR:-/tmp}/lts-completeness-fakehome.$$   # TMPDIR = Hermes scratch on workers
trap 'rm -rf "$FAKE"' EXIT

seed() { # seed <qa:match|stale|absent> <venv:present|absent>
  local qa=$1 venv=$2
  rm -rf "$FAKE"
  mkdir -p "$FAKE/lts-qa/scripts" "$FAKE/lts-qa/tmp/jmdict" "$FAKE/.cache/lts-bench/whisper.cpp/build/bin" "$FAKE/fake-bin"
  : > "$FAKE/lts-qa/tmp/jmdict/jmdict-eng-3.6.2.json"
  : > "$FAKE/.cache/lts-bench/ggml-large-v3-turbo.bin"
  : > "$FAKE/.cache/lts-bench/ggml-large-v3.bin"
  echo '#!/bin/sh' > "$FAKE/.cache/lts-bench/whisper.cpp/build/bin/whisper-cli"
  echo 'exit 0' >> "$FAKE/.cache/lts-bench/whisper.cpp/build/bin/whisper-cli"
  chmod +x "$FAKE/.cache/lts-bench/whisper.cpp/build/bin/whisper-cli"
  echo '#!/bin/sh' > "$FAKE/lts-qa/whisper-gate.sh"
  echo 'exit 0' >> "$FAKE/lts-qa/whisper-gate.sh"
  chmod +x "$FAKE/lts-qa/whisper-gate.sh"
  echo '#!/bin/sh' > "$FAKE/fake-bin/espeak-ng"
  echo 'exit 0' >> "$FAKE/fake-bin/espeak-ng"
  chmod +x "$FAKE/fake-bin/espeak-ng"
  case "$qa" in
    match) cp scripts/qa-asr.py "$FAKE/lts-qa/scripts/qa-asr.py" ;;
    stale) cp scripts/qa-asr.py "$FAKE/lts-qa/scripts/qa-asr.py"
           echo "# stale campaign copy appended by harness" >> "$FAKE/lts-qa/scripts/qa-asr.py" ;;
    absent) : ;;
    *) echo "FATAL: bad qa state $qa"; exit 2 ;;
  esac
  if [ "$venv" = present ]; then
    mkdir -p "$FAKE/lts-qa/.venv/bin"
    echo '#!/bin/sh' > "$FAKE/lts-qa/.venv/bin/python"
    echo 'exit 0' >> "$FAKE/lts-qa/.venv/bin/python"
    chmod +x "$FAKE/lts-qa/.venv/bin/python"
  fi
}

run() { # run <name> <qa> <venv> <script> <arm...>
  local name=$1 qa=$2 venv=$3 script=$4; shift 4
  seed "$qa" "$venv"
  : > "$OUT/traces/$name.stub.log"
  local rc=0
  STUB_HOME="$FAKE" STUB_FAKE_BIN="$FAKE/fake-bin" STUB_LOG="$OUT/traces/$name.stub.log" \
    bash -x "$script" "$@" > "$OUT/traces/$name.trace" 2>&1 </dev/null || rc=$?
  echo "RUN name=$name qa=$qa venv=$venv script=$script arm=$* rc=$rc" | tee -a "$OUT/traces/$name.verdict"
}

echo "== ARTIFACT IDENTITY GUARDS =="
grep -q 'lane gate script md5-identical' "$SCRIPT" && grep -q 'python3 -m venv' "$SCRIPT" \
  && check ok identity "fixed artifact contains BOTH new gates (md5-identity check + venv bootstrap)" \
  || { check bad identity "script-under-test lacks the new gates - not the fixed artifact"; echo "FATAL: aborting"; exit 1; }
if grep -q 'lane gate script md5-identical' "$PREFIX" || grep -q 'python3 -m venv' "$PREFIX"; then
  echo "  NOTE: pre-fix blob already carries the fixes (control only meaningful pre-merge)"
fi

echo "== PRE-FIX NON-VACUITY: presence-only gate passed a STALE copy =="
run prefix-check-stale stale present "$PREFIX" --check
grep -q 'PASS: lane gate script present' "$OUT/traces/prefix-check-stale.trace" \
  && ! grep -q 'FAIL' "$OUT/traces/prefix-check-stale.trace" \
  && check ok prefix-check-stale "harness DETECTS DEFECT-3: pre-fix --check held the stale copy green (presence-only, rc as measured)" \
  || check bad prefix-check-stale "control not reproduced: pre-fix run did not pass the stale copy green"

echo "== PRE-FIX NON-VACUITY: provision shipped no venv/pin command =="
run prefix-provision-venvabsent match absent "$PREFIX" --provision
if grep -q 'python3 -m venv' "$OUT/traces/prefix-provision-venvabsent.stub.log" || grep -q 'pykakasi==' "$OUT/traces/prefix-provision-venvabsent.stub.log"; then
  check bad prefix-provision-venvabsent "control not reproduced: pre-fix provision DID emit a venv command"
else
  check ok prefix-provision-venvabsent "harness DETECTS DEFECT-4: pre-fix --provision logged ZERO venv-create/pin commands on a venv-wiped fake lane"
fi

echo "== FIXED: --check md5 gate =="
run fixed-check-match match present "$SCRIPT" --check
if grep -q "lane gate script md5-identical to repo HEAD ($REPO_QA_MD5)" "$OUT/traces/fixed-check-match.trace"; then
  check ok fixed-check-match "matching lane copy PASSes with the repo md5 named ($REPO_QA_MD5)"
else
  check bad fixed-check-match "matching copy did not produce the md5-identical PASS line"
fi
np=$(grep -c '^PASS: ' "$OUT/traces/fixed-check-match.trace" || true)
nw=$(grep -c '^WARN: ' "$OUT/traces/fixed-check-match.trace" || true)
nf=$(grep -c '^FAIL: ' "$OUT/traces/fixed-check-match.trace" || true)
[ "$nf" -eq 0 ] && [ "$np" -eq 11 ] && [ "$nw" -eq 1 ] \
  && check ok fixed-check-match "healthy fake lane tallies 11 PASS + 1 WARN + 0 FAIL (same shape as the banked live log)" \
  || check bad fixed-check-match "healthy fake lane tallied PASS=$np WARN=$nw FAIL=$nf (expected 11/1/0)"

run fixed-check-stale stale present "$SCRIPT" --check
stale_md5=$(md5sum "$FAKE/lts-qa/scripts/qa-asr.py" | cut -d' ' -f1)
grep -q "lane gate script STALE: box md5 $stale_md5 != repo HEAD $REPO_QA_MD5" "$OUT/traces/fixed-check-stale.trace" \
  && check ok fixed-check-stale "STALE copy FAILS CLOSED naming both hashes (box $stale_md5, repo $REPO_QA_MD5)" \
  || check bad fixed-check-stale "stale copy did not produce the fail-closed line"
grep -q '^FAIL: lane gate script STALE' "$OUT/traces/fixed-check-stale.trace" \
  && check ok fixed-check-stale-fail "FAIL line present in --check output" \
  || check bad fixed-check-stale-fail "no FAIL line for the stale copy"

run fixed-check-absent absent present "$SCRIPT" --check
grep -q '^FAIL: lane gate script missing' "$OUT/traces/fixed-check-absent.trace" \
  && check ok fixed-check-absent "MISSING lane copy FAILS" \
  || check bad fixed-check-absent "missing copy did not FAIL"

echo "== FIXED: --provision venv bootstrap =="
run fixed-provision-venvabsent match absent "$SCRIPT" --provision
grep -q 'STUB VENV_BOOTSTRAP' "$OUT/traces/fixed-provision-venvabsent.stub.log" \
  && check ok fixed-provision-venvabsent "venv-absent state EMITS the venv bootstrap heredoc" \
  || check bad fixed-provision-venvabsent "venv bootstrap never emitted on a wiped venv"
pins_ok=1
for pin in 'pykakasi==2.3.0' 'Deprecated==3.0.1' 'jaconv==0.5.0' 'wrapt==2.5.2'; do
  grep -q "STUB VENV_HEREDOC: ~/lts-qa/.venv/bin/pip install.*$pin" "$OUT/traces/fixed-provision-venvabsent.stub.log" || pins_ok=0
done
[ "$pins_ok" = 1 ] && check ok fixed-provision-pins "the bootstrap pins ALL FOUR freeze packages exactly (pykakasi==2.3.0 Deprecated==3.0.1 jaconv==0.5.0 wrapt==2.5.2)" \
  || check bad fixed-provision-pins "one or more pins missing from the logged heredoc"
grep -q 'python3 -m venv ~/lts-qa/.venv' "$OUT/traces/fixed-provision-venvabsent.stub.log" \
  && check ok fixed-provision-venvcreate "the bootstrap creates ~/lts-qa/.venv via python3 -m venv" \
  || check bad fixed-provision-venvcreate "no venv-create line logged"
[ "$(head -1 "$OUT/traces/fixed-provision-venvabsent.stub.log" | grep -c '^STUB GATE' || true)" = 1 ] \
  && check ok fixed-provision-gatefirst "first stub call is still the mc_gate probe (sibling gate untouched)" \
  || check bad fixed-provision-gatefirst "first stub call is not the gate probe"

run fixed-provision-venvpresent match present "$SCRIPT" --provision
if grep -q 'STUB VENV_BOOTSTRAP' "$OUT/traces/fixed-provision-venvpresent.stub.log"; then
  check bad fixed-provision-venvpresent "venv-present state STILL emitted a bootstrap (not idempotent)"
else
  check ok fixed-provision-venvpresent "venv-present state emits NO venv bootstrap (idempotent skip)"
fi
grep -q 'venv ~/lts-qa/.venv present (skipped)' "$OUT/traces/fixed-provision-venvpresent.trace" \
  && check ok fixed-provision-skipline "skip reported explicitly on stdout" \
  || check bad fixed-provision-skipline "no explicit skip line on stdout"

echo "== VERDICT =="
if [ "$ok" = 1 ]; then echo "COMPLETENESS HARNESS: ALL CLAIMS HOLD"; exit 0; else echo "COMPLETENESS HARNESS: CLAIMS FAILED"; exit 1; fi
