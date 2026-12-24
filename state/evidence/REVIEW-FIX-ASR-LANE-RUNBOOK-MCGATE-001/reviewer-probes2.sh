#!/usr/bin/env bash
# REVIEWER-PROBE P3 + P4 re-run (first attempt had reviewer-side script bugs:
# P3 env -i lacked bash in PATH; P4 python min() type error). Self-reported.
set -uo pipefail
SCR=/home/hunter/.hermes/cache/scratch/mcgate-review
FIXED="$SCR/wt-03133af5/scripts/provision-asr-lane-bosgame.sh"
OUT="$SCR/reviewer-probes"

echo "== P3 GATE-PROBE FALSE-PASS MEASUREMENT: pgrep unavailable on the far side (local only) =="
sed -n "/^# mc_gate_probe_marker_v1/,/^exit \"\${S:-0}\"$/p" "$FIXED" > "$OUT/gate-probe-body.sh"
echo "  probe body lines: $(wc -l < "$OUT/gate-probe-body.sh")"
FARM="$SCR/cmdfarm"; rm -rf "$FARM"; mkdir -p "$FARM"
ln -s "$(command -v cat)" "$FARM/cat"
echo "  farm contents: $(ls "$FARM")  (pgrep deliberately absent)"
env -i HOME="$SCR/no-such-home" PATH="$FARM" /bin/bash -s < "$OUT/gate-probe-body.sh" > "$OUT/P3-pgrep-missing.out" 2>&1
echo "  P3 probe exit=$? output:"; sed 's/^/    | /' "$OUT/P3-pgrep-missing.out"
if grep -q '^PASS: no minecraft process' "$OUT/P3-pgrep-missing.out"; then
  echo "  P3 MEASURED: with pgrep unavailable the probe prints 'PASS: no minecraft process' and exits 0"
  echo "  P3 => the live-process check fails OPEN when its probe tool is missing (OBS: hardening; procps/pgrep ships on Arch, real box unaffected)"
else
  echo "  P3 NOT REPRODUCED: probe did not false-pass"
fi
# control: same probe with a PATH that HAS pgrep but no mc-occupied file -> also PASS exit 0
env -i HOME="$SCR/no-such-home" PATH=/usr/bin:/bin /bin/bash -s < "$OUT/gate-probe-body.sh" > "$OUT/P3-control-normal.out" 2>&1
echo "  P3 CONTROL (normal PATH, free box): exit=$? lines: $(grep -c . "$OUT/P3-control-normal.out") -> $(tr '\n' ';' < "$OUT/P3-control-normal.out")"

echo "== P4 DISPATCH-ORDER STATIC PROOF =="
python3 - "$FIXED" <<'PY'
import re, sys
src = open(sys.argv[1], encoding="utf-8").read()
lines = src.splitlines()
# identify function bodies so top-level analysis ignores their contents
funcs = {}
for m in re.finditer(r'^(\w+)\(\) \{', src, re.M):
    start = src.index("{", m.start())
    depth = 0; i = start
    while i < len(src):
        if src[i] == "{": depth += 1
        elif src[i] == "}":
            depth -= 1
            if depth == 0: break
        i += 1
    funcs[m.group(1)] = (src[:start].count("\n") + 1, src[:i].count("\n") + 1)
inside = lambda ln: any(a <= ln <= b for a, b in funcs.values())
case_line = next(i for i, l in enumerate(lines, 1) if l.startswith('case "$MODE"'))
box_re = re.compile(r'(^|[\s&;`(])(ssh|rsync)\s')
top = [i for i, l in enumerate(lines, 1) if i < case_line and not inside(i) and box_re.search(l) and not l.lstrip().startswith("#")]
print(f"  P4 function line-ranges: {funcs}")
print(f"  P4 top-level ssh/rsync lines before the dispatch: {top}")
print(f"  P4 CLAIM {'OK' if not top else 'FAIL'}: no worker-touching command executes at top level (dispatch at line {case_line})")
for i, l in enumerate(lines, 1):
    m = re.match(r'\s*--(provision|smoke)\)\s+(.*);;', l)
    if m:
        arm, body = m.group(1), m.group(2).strip()
        gi = body.find("mc_gate")
        work = min([body.find(w) for w in ("provision", "smoke", "rsync", "ssh") if body.find(w) >= 0])
        ok = gi == 0 and gi < work
        print(f"  P4 CLAIM {'OK' if ok else 'FAIL'}: --{arm} dispatch line {i}: {body} (mc_gate at offset {gi}, first work token at {work})")
# the first thing mc_gate itself does that touches the box must be the probe, and provision/smoke must not run before it
PY
echo "== P4b mc_gate body ordering: probe precedes any decision =="
python3 - "$FIXED" <<'PY'
import re, sys
src = open(sys.argv[1], encoding="utf-8").read()
body = re.search(r'^mc_gate\(\) \{(.*?)^\}', src, re.S | re.M).group(1)
calls = [(i+1, l.strip()[:70]) for i, l in enumerate(body.splitlines()) if re.search(r'\b(ssh|rsync|scp)\b', l) and not l.lstrip().startswith("#")]
print(f"  mc_gate box-touching lines: {calls}")
print(f"  P4b CLAIM {'OK' if len(calls) == 1 and 'bash -s' in calls[0][1] else 'FAIL'}: mc_gate issues exactly one box command, the stdin-heredoc probe")
PY
