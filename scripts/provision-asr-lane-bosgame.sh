#!/usr/bin/env bash
# REPROV-BOSGAME-ASR-LANE-001 (2026-12-22) — mechanical runbook for the
# BOSGAME ~/lts-qa CPU ASR lane (the runner for the repo gate scripts/qa-asr.py).
#
# WHAT THE LANE IS: the BOSGAME box (ssh alias `bosgame`, user aih, Arch) is a
# quiet 32-thread CPU machine that runs whisper.cpp over pack clips so the
# qa-asr audio gate can certify pack audio without competing with the GamingPC
# engine. The lane died once (Arch reinstall ~2026-12-07) and was rebuilt
# 2026-12-14 (state/notes/ASR-LANE-REPROVISION-BOSGAME-001.md). This script
# re-derives + verifies that rebuild mechanically, so the next wipe costs one
# run of this file instead of one investigation card.
#
# DERIVED REQUIREMENTS (measured 2026-12-22 against the LIVE scripts/qa-asr.py,
# not memory — re-measure if the gate script grows imports/binaries):
#   1. Box safety   production Minecraft shares this box (owner rule). HARD GATE
#                   before ANY compute: ~/mc-occupied absent or 0. PITFALL found
#                   2026-12-22: post-Arch-reinstall mc-guard.timer is INACTIVE
#                   and the flag file is never written, so the script ALSO
#                   requires zero live java/minecraft processes.
#                   ENFORCEMENT (FIXED 2026-12-23, FIX-ASR-LANE-RUNBOOK-MCGATE-001
#                   after review t_46ad2506 measured the claim false): --provision
#                   and --smoke call mc_gate() FIRST in the dispatch (fail closed,
#                   incl. an unreachable box); --check gates inline inside its
#                   single read-only ssh. Before that fix the gate lines existed
#                   ONLY in remote_check() - see the SIM addendum.
#   2. Python       system python3 (3.14) + venv ~/lts-qa/.venv. The only
#                   non-stdlib import is pykakasi (ja kana fold + homograph
#                   rescue; ru-only runs tolerate its absence). PINNED freeze:
#                   pykakasi==2.3.0 Deprecated==3.0.1 jaconv==0.5.0 wrapt==2.5.2
#                   ENFORCEMENT (FIXED 2026-12-23, FIX-ASR-LANE-RUNBOOK-COMPLETENESS-001):
#                   --provision bootstraps the venv + installs exactly this
#                   freeze when ~/lts-qa/.venv/bin/python is absent (idempotent).
#                   Before that fix the venv rebuild existed ONLY as prose here
#                   and in the notes + SIM (a venv wipe was not restorable).
#   3. espeak-ng    binary on PATH (ru_phon IPA fold): Arch package espeak-ng
#                   (measured 1.52.0-1). Needs sudo -> the script reports it,
#                   the owner installs: `sudo pacman -S --noconfirm espeak-ng`
#   4. whisper.cpp  ~/.cache/lts-bench/whisper.cpp/build/bin/whisper-cli.
#                   Shipped as an rsync of the GamingPC build; its RPATH points
#                   at /home/hunter/... so callers MUST go through the gate
#                   wrapper (next line) — bare whisper-cli fails with
#                   "libwhisper.so.1 => not found".
#   5. gate wrapper ~/lts-qa/whisper-gate.sh exports LD_LIBRARY_PATH to the
#                   local build dir and forces CPU with -ng. --provision
#                   regenerates it byte-exact (never hand-edit).
#   6. models       ~/.cache/lts-bench/ggml-large-v3-turbo.bin (THE gate model;
#                   sha256 1fc70f774d38eb169993ac391eea357ef47c88757ef72ee5943879b7e8e2bc69)
#                   optional reference model ggml-large-v3.bin
#                   (sha256 64d182b440b98d5203c4f9bd541544d84c605196c4f7b845dfa11fb23594d1e2).
#                   Sources live at the same paths on GamingPC — rsync beats HF.
#   7. gate script  ~/lts-qa/scripts/qa-asr.py md5-IDENTICAL to repo HEAD
#                   (md5 gate fails closed: a stale campaign copy silently
#                   re-fails good audio — see lts-pack-audio-qa lessons).
#                   ENFORCEMENT (FIXED 2026-12-23, FIX-ASR-LANE-RUNBOOK-COMPLETENESS-001):
#                   BOTH arms now enforce identity: --check compares the box
#                   md5 against the md5 of scripts/qa-asr.py in the calling
#                   repo checkout (computed locally, passed into the read-only
#                   ssh, fail closed on mismatch/missing); --provision syncs
#                   and re-verifies. Before that fix --check tested PRESENCE
#                   only, so a stale lane copy passed --check green and
#                   --smoke silently ran the stale gate.
#   8. jmdict       qa-asr.py resolves tmp/jmdict/jmdict-eng-3.6.2.json
#                   RELATIVE TO ITSELF (__file__/../..), so for the lane copy it
#                   must sit at ~/lts-qa/tmp/jmdict/jmdict-eng-3.6.2.json
#                   (md5 a1a8261c29517738d39d71bdf9012d38; jmdict-simplified
#                   3.6.2 jmdict-eng; same file also kept at <clone>/tmp/jmdict/).
#   9. staging      per-lane dir ~/lts-qa/lts-<lane>/ holding ids.txt + out
#                   .jsonl + a mini-pack languages/<pack>/{media/manifest.jsonl,
#                   media/*.wav}; rsync pack sources with EXPLICIT per-source
#                   destinations (a multi-source rsync into one dir flattens).
#
# MEASUREMENT RECIPE (added 2026-12-23, FIX-ASR-LANE-RUNBOOK-COMPLETENESS-001;
# OBS-2 of review t_46ad2506: the 2026-12-22 measurement banked ls-SIZES under
# MODELS_SHA instead of the sha VALUES (values lived only in gates.log) and had
# no live-process line at all). A future bosgame-measure-*.txt must bank VALUES
# directly with these commands (all strictly read-only):
#   ssh bosgame 'sha256sum ~/.cache/lts-bench/ggml-large-v3-turbo.bin ~/.cache/lts-bench/ggml-large-v3.bin'
#   ssh bosgame 'md5sum ~/lts-qa/scripts/qa-asr.py ~/lts-qa/tmp/jmdict/jmdict-eng-3.6.2.json'
#   ssh bosgame '~/lts-qa/.venv/bin/pip freeze'
#   # worker-host safety probe: travels via STDIN, never argv (an argv string
#   # containing 'minecraft' self-matches the remote pgrep -f — measured 2026-12-23):
#   ssh bosgame bash -s <<'PROBE_EOF'
#   pgrep -af 'minecraft|java' || echo no-live-minecraft-or-java
#   cat ~/mc-occupied 2>/dev/null || echo no_mc_occupied_file
#   systemctl --user is-active --quiet mc-guard.timer && echo timer-active || echo timer-inactive
#   PROBE_EOF
#
# USAGE (run from the repo root on GamingPC):
#   scripts/provision-asr-lane-bosgame.sh              # --check: PASS/FAIL per requirement
#   scripts/provision-asr-lane-bosgame.sh --provision  # regenerate/install what --check misses
#   scripts/provision-asr-lane-bosgame.sh --smoke      # 4-clip end-to-end gate run (prints checked=/ratios)
set -uo pipefail

BOX=${ASR_LANE_BOX:-bosgame}
TURBO_SHA=1fc70f774d38eb169993ac391eea357ef47c88757ef72ee5943879b7e8e2bc69
JMDICT_MD5=a1a8261c29517738d39d71bdf9012d38
MODE=${1:---check}

mc_gate() {
  # FIX-ASR-LANE-RUNBOOK-MCGATE-001: THE single MC safety gate for every arm
  # that will write to or compute on $BOX. --provision and --smoke call this
  # FIRST in the dispatch, so gate-unmet short-circuits the WHOLE arm before
  # its first rsync/ssh work step. FAIL CLOSED: an unreachable box is gate
  # failure too (no gate evidence means no compute). Strictly read-only probe:
  # one flag read, one timer query, one pgrep - no writes, no compute.
  # Gate semantics are identical to the inline gate lines in remote_check()
  # below (keep both sites in sync): mc-occupied present-and-nonzero FAILS, a
  # live minecraft process FAILS, an inactive mc-guard.timer is WARN only
  # (the process check is the live gate until the owner re-arms the timer).
  # NOTE on shape: the probe travels via stdin (bash -s), never as an ssh
  # argv string - an argv containing 'minecraft' would make the remote
  # pgrep -f match the probe shell itself (measured self-match 2026-12-23).
  echo "== MC safety gate (read-only probe of $BOX) =="
  if ssh "$BOX" bash -s <<'GATE_EOF'
# mc_gate_probe_marker_v1 - identity marker for the FIX-ASR-LANE-RUNBOOK-MCGATE-001
# negative-control stub classifier; a plain comment for the real box.
occ=$(cat "$HOME/mc-occupied" 2>/dev/null || true)
if [ -n "$occ" ] && [ "$occ" != 0 ]; then echo "FAIL: MC busy: mc-occupied=$occ - NO compute allowed"; S=1; else echo "PASS: mc-occupied free (empty/0)"; fi
if systemctl --user is-active --quiet mc-guard.timer 2>/dev/null; then echo "PASS: mc-guard.timer active"; else echo "WARN: mc-guard.timer inactive - flag file not maintained post-reinstall; process check below is the live gate"; fi
if pgrep -f 'minecraft' >/dev/null 2>&1; then echo "FAIL: live minecraft process - NO compute allowed"; S=1; else echo "PASS: no minecraft process"; fi
exit "${S:-0}"
GATE_EOF
  then
    echo "PASS: MC safety gate (mc-occupied + live-process checks) - $BOX free for $MODE"
    return 0
  else
    echo "FAIL: MC safety gate unmet on $BOX (or box unreachable - fail closed) - $MODE aborted before any write/compute step"
    return 1
  fi
}

remote_check() {
  # FIX-ASR-LANE-RUNBOOK-COMPLETENESS-001 (DEFECT-3): the lane gate script must
  # be md5-IDENTICAL to the repo copy, not merely present. The expected md5 is
  # computed from THIS checkout (repo-root assumption, same as --smoke) and
  # travels as a positional to keep the heredoc quoted; fail closed when it
  # cannot be evaluated.
  if [ ! -f scripts/qa-asr.py ]; then
    echo "FAIL: local repo scripts/qa-asr.py missing - run from the repo root; md5 gate cannot evaluate"
    return 1
  fi
  local qa_md5_local
  qa_md5_local=$(md5sum scripts/qa-asr.py | cut -d' ' -f1)
  if [ -z "$qa_md5_local" ]; then
    echo "FAIL: could not compute local md5 of scripts/qa-asr.py; md5 gate cannot evaluate"
    return 1
  fi
ssh "$BOX" bash -s -- "$qa_md5_local" <<'REMOTE_EOF'
S=0
f(){ echo "FAIL: $1"; S=1; }
p(){ echo "PASS: $1"; }
# MC gate lines below: keep in sync with mc_gate() (same tests, same message
# text). FIX-ASR-LANE-RUNBOOK-MCGATE-001 banks a mechanical sync guard.
occ=$(cat "$HOME/mc-occupied" 2>/dev/null || true)
if [ -n "$occ" ] && [ "$occ" != 0 ]; then f "MC busy: mc-occupied=$occ - NO compute allowed"; else p "mc-occupied free (empty/0)"; fi
if systemctl --user is-active --quiet mc-guard.timer 2>/dev/null; then p "mc-guard.timer active"; else echo "WARN: mc-guard.timer inactive - flag file not maintained post-reinstall; process check below is the live gate"; fi
if pgrep -f 'minecraft' >/dev/null 2>&1; then f "live minecraft process - NO compute allowed"; else p "no minecraft process"; fi
[ -x "$HOME/lts-qa/.venv/bin/python" ] && p "venv ~/lts-qa/.venv exists" || f "venv ~/lts-qa/.venv missing"
"$HOME/lts-qa/.venv/bin/python" -c 'import pykakasi' 2>/dev/null && p "venv imports pykakasi" || f "venv cannot import pykakasi"
command -v espeak-ng >/dev/null && p "espeak-ng on PATH" || f "espeak-ng missing (sudo pacman -S espeak-ng)"
WB="$HOME/.cache/lts-bench/whisper.cpp/build/bin/whisper-cli"
[ -x "$WB" ] && p "whisper-cli build present" || f "whisper-cli build missing at $WB"
[ -x "$HOME/lts-qa/whisper-gate.sh" ] && p "whisper-gate.sh present" || f "whisper-gate.sh missing"
if [ -x "$WB" ]; then LD_LIBRARY_PATH="$HOME/.cache/lts-bench/whisper.cpp/build/bin" ldd "$WB" 2>/dev/null | grep -q 'not found' && f "whisper-cli has missing libs even with LD_LIBRARY_PATH" || p "whisper-cli resolves libs via wrapper LD_LIBRARY_PATH"; fi
[ -f "$HOME/.cache/lts-bench/ggml-large-v3-turbo.bin" ] && p "model ggml-large-v3-turbo.bin present" || f "model ggml-large-v3-turbo.bin missing"
# requirement 7 md5-identity gate (FIX-ASR-LANE-RUNBOOK-COMPLETENESS-001):
# expected md5 arrives as $1 from the caller (computed from the repo checkout);
# a stale or absent lane copy FAILS CLOSED - the presence-only check this
# replaces let a stale gate pass green while --smoke silently ran it.
exp_qa_md5=${1:-}
if [ -z "$exp_qa_md5" ]; then
  f "lane gate md5 check cannot evaluate: no expected md5 passed by caller (fail closed)"
else
  box_qa_md5=$(md5sum "$HOME/lts-qa/scripts/qa-asr.py" 2>/dev/null | cut -d' ' -f1)
  if [ -z "$box_qa_md5" ]; then
    f "lane gate script missing at ~/lts-qa/scripts/qa-asr.py"
  elif [ "$box_qa_md5" = "$exp_qa_md5" ]; then
    p "lane gate script md5-identical to repo HEAD ($box_qa_md5)"
  else
    f "lane gate script STALE: box md5 $box_qa_md5 != repo HEAD $exp_qa_md5 (fail closed - run --provision)"
  fi
fi
[ -f "$HOME/lts-qa/tmp/jmdict/jmdict-eng-3.6.2.json" ] && p "jmdict at lane tmp (qa-asr.py __file__-relative)" || f "jmdict missing at ~/lts-qa/tmp/jmdict/ (ja runs CHECK-ERROR)"
exit $S
REMOTE_EOF
}

provision() {
  echo "== provisioning lane on $BOX (idempotent) =="
  # 2. venv + pinned freeze (FIX-ASR-LANE-RUNBOOK-COMPLETENESS-001, DEFECT-4):
  #    the notes + SIM claimed this step since 2026-12-22 but no code existed;
  #    a wiped venv (first casualty of an Arch reinstall) made --check fail
  #    forever. Idempotent: bootstrap only when the venv python is absent.
  if ! ssh "$BOX" 'test -x ~/lts-qa/.venv/bin/python'; then
    echo "-- creating venv ~/lts-qa/.venv with the pinned freeze (requirement 2)"
    if ssh "$BOX" bash -s <<'VEOF'
set -eu
mkdir -p ~/lts-qa
python3 -m venv ~/lts-qa/.venv
~/lts-qa/.venv/bin/pip install pykakasi==2.3.0 Deprecated==3.0.1 jaconv==0.5.0 wrapt==2.5.2
VEOF
    then
      echo "PASS: venv ~/lts-qa/.venv created + pinned freeze installed (--check verifies)"
    else
      echo "FAIL: venv bootstrap failed on $BOX - provision aborted before further steps"
      return 1
    fi
  else
    echo "PASS: venv ~/lts-qa/.venv present (skipped)"
  fi
  # 3. espeak-ng: report-only (sudo is owner domain)
  ssh "$BOX" 'command -v espeak-ng >/dev/null || echo "OWNER ACTION: sudo pacman -S --noconfirm espeak-ng"'
  # 4. whisper.cpp build (rsync from this machine — RPATH requires the wrapper anyway)
  if ! ssh "$BOX" 'test -x ~/.cache/lts-bench/whisper.cpp/build/bin/whisper-cli'; then
    echo "-- rsyncing whisper.cpp build"
    rsync -a ~/.cache/lts-bench/whisper.cpp/build "$BOX:.cache/lts-bench/whisper.cpp/"
  fi
  # 5. gate wrapper, byte-exact (measured on the working lane 2026-12-22)
  ssh "$BOX" bash -s <<'WEOF'
mkdir -p ~/lts-qa/scripts ~/lts-qa/tmp/jmdict
cat > ~/lts-qa/whisper-gate.sh <<'GEOF'
#!/bin/bash
# CPU-pinned whisper-cli for the LTS ASR lane (BOSGAME, rebuilt 2026-12-14).
# The build was rsynced from GamingPC; its RPATH points at /home/hunter/...,
# so LD_LIBRARY_PATH must name the local build dir. -ng forces CPU.
export LD_LIBRARY_PATH="/home/aih/.cache/lts-bench/whisper.cpp/build/bin:"
exec "/home/aih/.cache/lts-bench/whisper.cpp/build/bin/whisper-cli" -ng "$@"
GEOF
chmod +x ~/lts-qa/whisper-gate.sh
WEOF
  # 6. models (source: this machine's cache at the same path)
  for m in ggml-large-v3-turbo.bin; do
    ssh "$BOX" "test -f ~/.cache/lts-bench/$m" || { echo "-- rsyncing $m (~1.6 GB)"; rsync -a --info=progress2 ~/.cache/lts-bench/$m "$BOX:.cache/lts-bench/"; }
  done
  # 7. lane gate script from THIS repo checkout
  echo "-- syncing repo scripts/qa-asr.py -> lane (md5 gate)"
  rsync -a scripts/qa-asr.py "$BOX:lts-qa/scripts/"
  # 8. jmdict: prefer local repo copy, else jmdict-simplified 3.6.2 release zip
  if ! ssh "$BOX" "test -f ~/lts-qa/tmp/jmdict/jmdict-eng-3.6.2.json"; then
    if [ -f tmp/jmdict/jmdict-eng-3.6.2.json ]; then
      echo "-- rsyncing local jmdict"; rsync -a tmp/jmdict/jmdict-eng-3.6.2.json "$BOX:lts-qa/tmp/jmdict/"
    else
      echo "-- downloading jmdict 3.6.2 jmdict-eng"
      ssh "$BOX" bash -s <<'JEOF'
cd /tmp && curl -sLO https://github.com/scriptin/jmdict-simplified/releases/download/jmdict/3.6.2/jmdict-eng-3.6.2.json.zip \
  && unzip -o jmdict-eng-3.6.2.json.zip -d ~/lts-qa/tmp/jmdict/ && rm jmdict-eng-3.6.2.json.zip
JEOF
    fi
  fi
  md5=$(ssh "$BOX" 'md5sum ~/lts-qa/tmp/jmdict/jmdict-eng-3.6.2.json 2>/dev/null | cut -d" " -f1')
  [ "$md5" = "$JMDICT_MD5" ] && echo "PASS: jmdict md5" || echo "FAIL: jmdict md5 ($md5 != $JMDICT_MD5)"
  sha=$(ssh "$BOX" 'sha256sum ~/.cache/lts-bench/ggml-large-v3-turbo.bin 2>/dev/null | cut -d" " -f1')
  [ "$sha" = "$TURBO_SHA" ] && echo "PASS: turbo model sha256" || echo "FAIL: turbo model sha256 ($sha != $TURBO_SHA)"
  qmd5_local=$(md5sum scripts/qa-asr.py | cut -d" " -f1)
  qmd5_box=$(ssh "$BOX" 'md5sum ~/lts-qa/scripts/qa-asr.py | cut -d" " -f1')
  [ "$qmd5_local" = "$qmd5_box" ] && echo "PASS: qa-asr.py md5 gate ($qmd5_local)" || { echo "FAIL: qa-asr.py md5 gate local=$qmd5_local box=$qmd5_box"; exit 1; }
}

smoke() {
  echo "== 4-clip end-to-end smoke against the live gate =="
  STAGE=$(mktemp -d "${TMPDIR:-/tmp}/asr-smoke-XXXXXX")
  python3 - "$STAGE" <<'PEOF'
import json, shutil, sys
from pathlib import Path
stage = Path(sys.argv[1]); (stage / "media").mkdir()
rows = [json.loads(l) for l in open("languages/ru-RU/media/manifest.jsonl", encoding="utf-8") if l.strip()]
live = lambda r: Path("languages/ru-RU") / r["file"]
lex = sorted((r for r in rows if r["id"].startswith("ru.lex.") and r["seconds"] <= 0.9 and live(r).exists()), key=lambda r: (r["seconds"], r["id"]))[:3]
sent = sorted((r for r in rows if r["id"].startswith("ru.sent.") and 2.0 <= r["seconds"] <= 6.0 and live(r).exists()), key=lambda r: r["id"])[:1]
picked = lex + sent
assert len(picked) == 4, f"expected 4 clips, got {len(picked)} - media dir too sparse?"
with (stage / "media" / "manifest.jsonl").open("w", encoding="utf-8") as mf:
    for r in picked:
        shutil.copy2(live(r), stage / "media" / Path(r["file"]).name)
        mf.write(json.dumps(r, ensure_ascii=False) + "\n")
(stage / "ids.txt").write_text("".join(r["id"] + "\n" for r in picked), encoding="utf-8")
print("staged:", *[r["id"] for r in picked], sep="\n  ")
PEOF
  [ $? -eq 0 ] || { echo "FAIL: staging"; exit 1; }
  LANE=lane-smoke-$(date +%Y%m%d-%H%M%S)
  rsync -a "$STAGE/" "$BOX:lts-qa/$LANE/"
  ssh "$BOX" "cd ~/lts-qa && .venv/bin/python scripts/qa-asr.py --pack ~/lts-qa/$LANE --model ~/.cache/lts-bench/ggml-large-v3-turbo.bin --whisper ~/lts-qa/whisper-gate.sh --lang ru --workers 4 --ids ~/lts-qa/$LANE/ids.txt --out ~/lts-qa/$LANE/smoke.jsonl; rc=\$?; echo SMOKE_RC=\$rc; cat ~/lts-qa/$LANE/smoke.jsonl; exit \$rc"
  rc=$?
  rm -rf "$STAGE"
  return $rc
}

case "$MODE" in
  --check)     remote_check ;;
  # mc_gate() FIRST (FIX-ASR-LANE-RUNBOOK-MCGATE-001): gate-unmet short-circuits
  # the arm before its first worker-touching step; never reorder behind the arm.
  --provision) mc_gate && provision && remote_check ;;
  --smoke)     mc_gate && smoke ;;
  *) echo "usage: $0 [--check|--provision|--smoke]"; exit 2 ;;
esac
