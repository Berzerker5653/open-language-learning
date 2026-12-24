#!/usr/bin/env bash
# REVIEWER-PROBE-P1 .. P4 (REVIEW-FIX-ASR-LANE-RUNBOOK-MCGATE-001)
# All local, never-networked: ssh/rsync resolve to a reviewer copy of the lane's
# stub-bin; ASR_LANE_BOX=stub.invalid; the whole battery also runs inside
# `unshare -rn` so a real network attempt is impossible.
set -uo pipefail
SCR=/home/hunter/.hermes/cache/scratch/mcgate-review
WT=$SCR/wt-03133af5
LANE_STUBBIN="$WT/state/evidence/FIX-ASR-LANE-RUNBOOK-MCGATE-001/harness/stub-bin"
RSTUB="$SCR/reviewer-stub-bin"
FIXED="$WT/scripts/provision-asr-lane-bosgame.sh"
PREFIX="$SCR/prefix-script.sh"
OUT="$SCR/reviewer-probes"
mkdir -p "$OUT" "$RSTUB"
cd "$WT"   # the runbook uses repo-relative paths (scripts/qa-asr.py, languages/...)
cp "$LANE_STUBBIN/ssh" "$LANE_STUBBIN/rsync" "$RSTUB/"
# P1 stub variant: the gate probe never returns evidence - emulate ssh transport
# failure (rc 255, stdout empty) exactly as an unreachable/down box behaves.
python3 - "$RSTUB/ssh" <<'PY'
import sys, pathlib
p = pathlib.Path(sys.argv[1]); t = p.read_text()
old = """    free)
      echo "PASS: mc-occupied free (empty/0)\""""
assert old in t, "stub shape unexpected"
new = """    unreachable)
      echo "STUB GATE target=$target state=unreachable verdict=TRANSPORT_FAIL exit=255" >> "$log"
      exit 255 ;;
    pgrep-missing)
      echo "PASS: mc-occupied free (empty/0)"
      echo "WARN: mc-guard.timer inactive - flag file not maintained post-reinstall; process check below is the live gate"
      echo "PASS: no minecraft process"
      echo "STUB GATE target=$target state=pgrep-missing verdict=PASS exit=0" >> "$log"
      exit 0 ;;
    free)
      echo "PASS: mc-occupied free (empty/0)\""""
t = t.replace('    case "${STUB_MC_STATE:-occupied}" in',
              '    case "${STUB_MC_STATE:-occupied}" in', 1)
t = t.replace(old, new, 1)
p.write_text(t)
PY
export ASR_LANE_BOX=stub.invalid
export PATH="$RSTUB:$PATH"
[ "$(command -v ssh)" = "$RSTUB/ssh" ] || { echo "FATAL: reviewer stub not first on PATH"; exit 1; }
[ "$(command -v rsync)" = "$RSTUB/rsync" ] || { echo "FATAL: reviewer rsync not first on PATH"; exit 1; }

arm_run() { # name state script arm...
  local name=$1 state=$2 script=$3; shift 3
  : > "$OUT/$name.stub.log"
  local rc=0
  STUB_MC_STATE=$state STUB_LOG="$OUT/$name.stub.log" bash "$script" "$@" > "$OUT/$name.out" 2>&1 </dev/null || rc=$?
  echo "RUN name=$name state=$state arm=$* rc=$rc gate=$(grep -c '^STUB GATE' "$OUT/$name.stub.log") work=$(grep -c '^STUB WORK_' "$OUT/$name.stub.log")"
  echo "rc=$rc gate=$(grep -c '^STUB GATE' "$OUT/$name.stub.log") work=$(grep -c '^STUB WORK_' "$OUT/$name.stub.log")"
}

echo "== P1 FAIL-CLOSED ON UNREACHABLE BOX (not covered by the banked harness) =="
for arm in --smoke --provision; do
  line=$(arm_run "P1-$arm-unreachable" unreachable "$FIXED" "$arm" | tail -1)
  rc=$(sed -n 's/.*rc=\([0-9]*\) gate=.*/\1/p' <<<"$line"); g=$(sed -n 's/.*gate=\([0-9]*\) work=.*/\1/p' <<<"$line"); w=$(sed -n 's/.*work=\([0-9]*\)$/\1/p' <<<"$line")
  [ "$rc" -ne 0 ] && echo "  P1 CLAIM OK: $arm exits non-zero on transport failure (rc=$rc)" || echo "  P1 CLAIM FAIL: $arm exited 0 with the box unreachable"
  [ "$w" -eq 0 ] && echo "  P1 CLAIM OK: $arm logged ZERO work ssh/rsync attempts (gate=$g work=$w)" || echo "  P1 CLAIM FAIL: $arm logged $w work attempts after the gate could not be evaluated"
  grep -q 'aborted before any write/compute step' "$OUT/P1-$arm-unreachable.out" && echo "  P1 CLAIM OK: $arm prints the fail-closed abort line" || echo "  P1 CLAIM FAIL: no fail-closed abort line for $arm"
done
echo "  P1 CONTROL: same arms with state=free must still reach work (prove P1 is not vacuous):"
for arm in --smoke --provision; do
  line=$(arm_run "P1ctl-$arm-free" free "$FIXED" "$arm" | tail -1)
  w=$(sed -n 's/.*work=\([0-9]*\)$/\1/p' <<<"$line")
  [ "$w" -ge 1 ] && echo "  P1 CONTROL OK: $arm free-state logs $w work attempts" || echo "  P1 CONTROL FAIL: $arm free-state logged 0 work attempts (control vacuous)"
done

echo "== P2 NON-TARGET PATH A/B: --check dispatch unchanged (pre-fix blob vs fixed) =="
for tag in prefix fixed; do
  s=$PREFIX; [ "$tag" = fixed ] && s=$FIXED
  : > "$OUT/P2-$tag-check.stub.log"
  STUB_MC_STATE=free STUB_LOG="$OUT/P2-$tag-check.stub.log" bash "$s" --check > "$OUT/P2-$tag-check.out" 2>&1 </dev/null; echo "  --check[$tag] rc=$? gate=$(grep -c '^STUB GATE' "$OUT/P2-$tag-check.stub.log") work=$(grep -c '^STUB WORK_' "$OUT/P2-$tag-check.stub.log")"
done
if diff -q "$OUT/P2-prefix-check.out" "$OUT/P2-fixed-check.out" >/dev/null && diff -q "$OUT/P2-prefix-check.stub.log" "$OUT/P2-fixed-check.stub.log" >/dev/null; then
  echo "  P2 CLAIM OK: --check arm behavior byte-identical pre-fix vs fixed (rc, local output, stub ledger)"
else
  echo "  P2 CLAIM FAIL: --check arm differs pre-fix vs fixed"; diff -u "$OUT/P2-prefix-check.out" "$OUT/P2-fixed-check.out" | head -20
fi
RC_DIFF=$(diff -u <(sed -n "/^remote_check() {/,/^}/p" "$PREFIX") <(sed -n "/^remote_check() {/,/^}/p" "$FIXED") | grep '^[+-]' | grep -v -e '^+++' -e '^---' | grep -v '^[+-][[:space:]]*#' || true)
if [ -n "$RC_DIFF" ]; then
  echo "  P2 CLAIM FAIL: remote_check has non-comment changes:"; printf '%s\n' "$RC_DIFF"
else
  echo "  P2 CLAIM OK: remote_check body differs from pre-fix ONLY by comment lines"
fi

echo "== P3 PROBE FALSE-PASS MEASUREMENT: gate probe with pgrep unavailable (local, no box) =="
sed -n "/^# mc_gate_probe_marker_v1/,/^exit \"\${S:-0}\"$/p" "$FIXED" > "$OUT/gate-probe-body.sh"
FARM="$SCR/cmdfarm"; mkdir -p "$FARM"
for b in cat systemctl echo; do ln -sf "$(command -v $b 2>/dev/null || echo /bin/true)" "$FARM/$b" 2>/dev/null; done
# NOTE: no pgrep in FARM on purpose - emulates a box where the probe's process check cannot run
env -i HOME="$SCR/nonexistent-home" PATH="$FARM" bash -s < "$OUT/gate-probe-body.sh" > "$OUT/P3-pgrep-missing.out" 2>&1
echo "  P3 probe exit=$? output:"; sed 's/^/    | /' "$OUT/P3-pgrep-missing.out"
grep -q '^PASS: no minecraft process' "$OUT/P3-pgrep-missing.out" && echo "  P3 MEASURED: with pgrep unavailable the probe prints PASS + exit 0 -> the process check fails OPEN (hardening OBS; pgrep ships in Arch procps, so the real box is unaffected)"

echo "== P4 DISPATCH-ORDER STATIC PROOF (mc_gate precedes every worker-touching function) =="
python3 - "$FIXED" <<'PY'
import re, sys
src = open(sys.argv[1], encoding="utf-8").read()
lines = src.splitlines()
def find(pat):
    return [i+1 for i, l in enumerate(lines) if re.search(pat, l)]
dispatch = [i for i, l in enumerate(lines, 1) if re.match(r'\s*--(provision|smoke)\)', l)]
first_box_touch = min(find(r'\brsync\b'), *[i for i in find(r'ssh "\$BOX"') if i > 60])
gate_def = find(r'^mc_gate\(\)')[0]
print(f"  P4: mc_gate defined line {gate_def}; worker arms dispatched at lines {dispatch}")
for ln in dispatch:
    stmt = lines[ln-1]
    ok = "mc_gate" in stmt and stmt.index("mc_gate") < max(stmt.find("provision"), stmt.find("smoke"))
    print(f"  P4 {'CLAIM OK' if ok else 'CLAIM FAIL'}: line {ln}: {stmt.strip()}")
# no top-level box touch before the case dispatch
case_line = [i for i, l in enumerate(lines, 1) if l.startswith("case ")][0]
pre = [i for i, l in enumerate(lines[:case_line], 1) if re.search(r'^\s*(ssh|rsync)\b', l)]
print(f"  P4 {'CLAIM OK' if not pre else 'CLAIM FAIL: top-level box touch at '+str(pre)}: no ssh/rsync executes at top level before the dispatch (case at line {case_line})")
PY

echo "== P5 GATE-SYNC GUARD, reviewer re-derivation (different algorithm: AST-free line compare) =="
python3 - "$FIXED" <<'PY'
import re, sys
src = open(sys.argv[1], encoding="utf-8").read()
def body(name):
    m = re.search(rf"^{name}\(\) \{{(.*?)^\}}", src, re.S | re.M)
    return m.group(1)
gate, chk = body("mc_gate"), body("remote_check")
def strip(s):  # normalize away the echo-helper vs inline-echo shape difference
    s = re.sub(r'\bf\("([^"]*)"\)', r'echo "FAIL: \1"', s)
    s = re.sub(r'\bp\("([^"]*)"\)', r'echo "PASS: \1"', s)
    return s
gate, chk = strip(gate), strip(chk)
preds = [
    r'occ=\$\(cat "\$HOME/mc-occupied"',
    r'\[ -n "\$occ" \] && \[ "\$occ" != 0 \]',
    r'systemctl --user is-active --quiet mc-guard\.timer',
    r"pgrep -f 'minecraft' >/dev/null 2>&1",
    r'MC busy: mc-occupied=\$occ - NO compute allowed',
    r'mc-occupied free \(empty/0\)',
    r'WARN: mc-guard\.timer inactive - flag file not maintained post-reinstall; process check below is the live gate',
    r'live minecraft process - NO compute allowed',
]
bad = 0
for p in preds:
    g, c = len(re.findall(p, gate)), len(re.findall(p, chk))
    ok = g == 1 and c == 1
    bad += 0 if ok else 1
    print(f"  {'SYNC-OK' if ok else 'SYNC-FAIL'} gate={g} check={c}  {p}")
print(f"  reviewer sync guard: {len(preds)-bad}/{len(preds)} SYNC-OK")
PY

echo "== P6 harness/stub executability as committed =="
cd "$WT" && git ls-tree -r HEAD state/evidence/FIX-ASR-LANE-RUNBOOK-MCGATE-001/harness | awk '{print $1, $4}'
