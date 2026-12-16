#!/usr/bin/env bash
# CHORE-CAPTURE-CI-TRIPWIRE-001 — scheduled tripwire for the dev-only path
# capture harnesses, so seed-state/product drift goes loud instead of rotting.
#
# WHY THIS EXISTS: scripts/path-motion-capture.mjs sat RED at pristine main for
# ~3 weeks (17/17 green 2026-11-23, silently broken by FIX-LETTER-DRILLS-001
# cfaf1538 + TODAY-FIRSTSCREEN-001 6c84d2f6) because nothing outside a human
# card ever ran it — `grep -rn path-motion scripts/ci.sh .github/workflows/ci.yml`
# was 0 hits. A capture harness nobody runs is not a gate. This is the gate.
# It is deliberately NOT in the per-commit CI path: headless Chrome + a built
# lts-serve is minutes per run, and that cost trade is an owner/planner call.
#
# WHAT IT DOES, every run:
#   1. builds lts-serve --features serve + apps/desktop/dist from a clean
#      detached git worktree pinned to origin/main,
#   2. runs each enumerated capture harness against that build,
#   3. writes a dated report naming every harness with exit code + PASS/FAIL
#      counts, and exits non-zero on any FAIL, navigation error, timeout,
#      missing result.json, or VACUOUS (too few checks executed) green.
#
# ISOLATION (proven in the report, not just asserted):
#   - never builds in ~/game-dev/LTS: that tree is shared with live lanes, so
#     its apps/desktop/dist is what the lts-serve systemd unit serves and its
#     target/debug/lts-serve is that unit's binary. Building there would swap
#     the owner's running app mid-evening and would test whatever a lane left
#     uncommitted. So: separate worktree + separate CARGO_TARGET_DIR.
#   - every harness gets its own OUT_DIR. This is not optional cosmetics: each
#     harness's OUT_DIR DEFAULTS TO ANOTHER CARD'S EVIDENCE DIR (path-motion ->
#     state/evidence/PATH-FEEL-MOTION-001), so running the documented
#     verbatim command silently overwrites the original card's result.json + PNGs.
#   - LTS_DATA_DIR points at this state dir. The harnesses each mkdtemp their
#     own scratch data dir and pass it to the serve they spawn, so the live
#     ~/.local/share/openlang was already out of reach; this is the belt, and
#     the run additionally fingerprints the live dir before/after and reports
#     whether it changed.
#   - the harnesses bind 17900 + (pid % 60), i.e. 17900-17959; the lts-serve
#     unit's port is read from its own unit file and asserted disjoint, then
#     probed again after the run to prove the unit was neither killed nor
#     shadowed.
#
# ENV (all optional; systemd sets none of them):
#   LTS_TRIPWIRE_HOME   state dir           (default ~/.local/state/lts-capture-tripwire)
#   LTS_TRIPWIRE_REF    ref to pin          (default origin/main)
#   LTS_TRIPWIRE_SYNC   0 = skip fetch+checkout (red-proof / local-branch runs)
#   LTS_TRIPWIRE_REPO   main checkout       (default this script's repo root)
#   LTS_SERVE_UNIT      unit whose port must stay untouched (default lts-serve.service)
#   LTS_HARNESS_TIMEOUT per-harness seconds (default 900)
set -uo pipefail

REPO_ROOT=${LTS_TRIPWIRE_REPO:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}
STATE=${LTS_TRIPWIRE_HOME:-$HOME/.local/state/lts-capture-tripwire}
REF=${LTS_TRIPWIRE_REF:-origin/main}
SYNC=${LTS_TRIPWIRE_SYNC:-1}
SERVE_UNIT=${LTS_SERVE_UNIT:-lts-serve.service}
HARNESS_TIMEOUT=${LTS_HARNESS_TIMEOUT:-900}
LIVE_DATA_DIR=${LTS_LIVE_DATA_DIR:-$HOME/.local/share/openlang}
# cargo/pnpm are user-installed; systemd's minimal PATH would not see them.
export PATH="$HOME/.npm-global/bin:$HOME/.cargo/bin:$PATH"
# Where node's os.tmpdir() puts the harnesses' scratch data/Chrome dirs (the
# orphan sweep matches on it).
TMPDIR_BASE=${TMPDIR:-/tmp}
WORKTREE=$STATE/worktree
CARGO_TARGET=$STATE/cargo-target
STAMP=$(date +%Y-%m-%d_%H%M%S)
RUNDIR=$STATE/runs/$STAMP
REPORT=$RUNDIR/report.md

# The enumerated harnesses (Scope: do NOT invent new harnesses). MIN_CHECKS is
# the vacuous-green floor: a harness that exits 0 having executed fewer checks
# than this did not test what this card measured, which is exactly the failure
# mode of a capture script that silently navigated nowhere. Each floor is that
# harness's HIGHEST BANKED GREEN check count, not a guess (path-motion 17 ->
# state/evidence/FIX-PATH-MOTION-CAPTURE-REPIN-001/result.json; path-visual 17
# -> state/evidence/FIX-PATH-VISUAL-001-1/result.json; path-pin-consistency 10
# -> state/evidence/PATH-PIN-CONSISTENCY-001/result.json; all three also equal
# the check() sites in their source, 17/17/10 executable of 17/18/10 sites) —
# a harness that later gains checks stays above its floor; one that loses
# checks, or that navigated nowhere and "passed" nothing, trips the wire.
HARNESS_SCRIPTS=(
  scripts/path-motion-capture.mjs
  scripts/path-visual-capture.mjs
  scripts/path-pin-consistency-capture.mjs
)
declare -A MIN_CHECKS=(
  [scripts/path-motion-capture.mjs]=17
  [scripts/path-visual-capture.mjs]=17
  [scripts/path-pin-consistency-capture.mjs]=10
)

# Harness port window + packs whose gitignored bulk media must be restored into
# the worktree before a harness can install its pack (all three install the RU
# reference pack; add a pack here if a future harness installs another).
PACK_MEDIA=(languages/ru-RU)
# Harnesses bind 17900 + (pid % 60); keep that window visible in the report.
HARNESS_PORT_MIN=17900
HARNESS_PORT_MAX=17959

mkdir -p "$STATE" "$RUNDIR"

# Every report line goes both to stdout (so it lands in the journald log of the
# timer) and to the dated report file.
say() {
  printf '%s\n' "$*"
  printf '%s\n' "$*" >>"$REPORT"
}

fingerprint() {
  # Metadata-only fingerprint (paths/sizes/mtimes): cheap, and catches a harness
  # writing into the owner's real profile store without copying the store.
  if [ -d "$1" ]; then
    find "$1" -printf '%p|%s|%T@\n' 2>/dev/null | LC_ALL=C sort | sha256sum | cut -d' ' -f1
  else
    printf 'ABSENT'
  fi
}

# ~/gaming-active = owner rule: no agent compute while the machine is in use.
if [ -e "$HOME/gaming-active" ]; then
  echo "capture-tripwire: SKIP — ~/gaming-active exists (no agent compute during a gaming session)"
  printf 'SKIP %s gaming-active\n' "$STAMP" >"$STATE/STATUS"
  exit 0
fi

exec 9>"$STATE/lock"
if ! flock -n 9; then
  echo "capture-tripwire: SKIP — another run holds $STATE/lock"
  printf 'SKIP %s lock-held\n' "$STAMP" >"$STATE/STATUS"
  exit 0
fi

: >"$REPORT"
say "# LTS capture tripwire — $STAMP"
say ""
say "- repo: $REPO_ROOT"
say "- ref: $REF (sync=$SYNC)"
say "- state dir: $STATE"
say ""

# ------------------------------------------------------------------ isolation proof: before
LIVE_BEFORE=$(fingerprint "$LIVE_DATA_DIR")
say "## isolation: live data dir before"
say ""
say "- \`$LIVE_DATA_DIR\` fingerprint: \`$LIVE_BEFORE\`"

SERVE_PORT=""
if command -v systemctl >/dev/null 2>&1; then
  SERVE_EXEC=$(systemctl --user show "$SERVE_UNIT" -p ExecStart --value 2>/dev/null || true)
  SERVE_PORT=$(printf '%s' "$SERVE_EXEC" | grep -oE '127\.0\.0\.1:[0-9]+' | tail -n1 | cut -d: -f2 || true)
fi
SERVE_ALIVE_BEFORE="not-probed"
probe_serve_port() {
  [ -n "$SERVE_PORT" ] || { printf 'no-port-in-unit'; return; }
  if curl -fsS -m 3 "http://127.0.0.1:$SERVE_PORT/api/capabilities" -o /dev/null 2>/dev/null; then
    printf 'answering'
  else
    printf 'not-answering'
  fi
}
SERVE_ALIVE_BEFORE=$(probe_serve_port)
PORT_DISJOINT="unknown"
if [ -n "$SERVE_PORT" ]; then
  if [ "$SERVE_PORT" -lt "$HARNESS_PORT_MIN" ] || [ "$SERVE_PORT" -gt "$HARNESS_PORT_MAX" ]; then
    PORT_DISJOINT="yes"
  else
    PORT_DISJOINT="NO"
  fi
fi
say "- \`$SERVE_UNIT\` port: \`${SERVE_PORT:-none}\` (state before: $SERVE_ALIVE_BEFORE)"
say "- harness port window \`$HARNESS_PORT_MIN-$HARNESS_PORT_MAX\` disjoint from it: \`$PORT_DISJOINT\`"
say ""

SETUP_RC=0

# ------------------------------------------------------------------ sync build tree
say "## build (clean worktree at $REF)"
say ""
if ! [ -d "$WORKTREE/.git" ] && ! [ -f "$WORKTREE/.git" ]; then
  say "- creating worktree $WORKTREE"
  if ! git -C "$REPO_ROOT" worktree add --detach "$WORKTREE" "$REF" >>"$REPORT" 2>&1; then
    say "- FAILED to create worktree"
    SETUP_RC=1
  fi
fi
if [ "$SETUP_RC" = 0 ] && [ "$SYNC" = "1" ]; then
  if ! git -C "$REPO_ROOT" fetch origin >>"$REPORT" 2>&1; then
    say "- WARN: fetch from origin failed; falling back to local main"
    REF=main
  fi
  if ! git rev-parse --verify -q "$REF" >/dev/null; then
    say "- WARN: $REF does not exist; falling back to local main"
    REF=main
  fi
  # Force the picture of $REF — `git checkout --detach <ref>` KEEPS unrelated
  # tracked modifications and carries them across the checkout, so a harness
  # edit left in this worktree by a red-proof run (LTS_TRIPWIRE_SYNC=0) would
  # silently ride into every later scheduled run and poison the signal.
  # reset --hard discards tracked edits; gitignored pack media and node_modules
  # are untracked and survive, so the audio/bundle restores below stay cheap.
  DIRTY_BEFORE=$(git -C "$WORKTREE" status --porcelain --untracked-files=no | wc -l)
  git -C "$WORKTREE" reset -q --hard >>"$REPORT" 2>&1 || true
  if git -C "$WORKTREE" checkout -q --detach "$REF" 2>>"$REPORT"; then
    say "- checked out \`${REF}\`"
    [ "$DIRTY_BEFORE" != 0 ] && say "- discarded \`$DIRTY_BEFORE\` tracked modification(s) a previous run left in the worktree"
  else
    say "- FAILED to check out $REF"
    SETUP_RC=1
  fi
  # Prove the build tree is a clean picture of $REF before spending minutes on
  # a build: if anything tracked still differs, this run's verdict is a lie.
  if [ "$SETUP_RC" = 0 ]; then
    WT_DIRTY=$(git -C "$WORKTREE" status --porcelain --untracked-files=no | wc -l)
    if [ "$WT_DIRTY" = 0 ]; then
      say "- worktree tracked files vs \`${REF}\`: clean"
    else
      say "- worktree tracked files vs \`${REF}\`: \`$WT_DIRTY\` DIFFER — refusing to run against a dirty build tree"
      SETUP_RC=1
    fi
  fi
fi
COMMIT=$(git -C "$WORKTREE" rev-parse --short HEAD 2>/dev/null || echo unknown)
say "- built commit: \`$COMMIT\`"

# ------------------------------------------------------------------ gitignored pack media
# languages/<pack>/media/*.wav are gitignored (ADR-0016) and the silent-archive
# guard refuses to install an audio-less pack (ADR-0024 removed the synthesis
# fallback), so a CLEAN worktree cannot run a single capture check: install_pack
# answers 422 "no generated audio is present" (measured on the first run of this
# card). Restore the bytes the way ci.sh does, cheapest first: this checkout's
# already-restored media (CoW copy, no network), then the catalog-pinned
# published archive. Only *.wav is copied — never a tracked file, or the
# worktree would stop being a clean picture of $REF.
say ""
say "## pack media (gitignored bulk audio; same two calls ci.sh makes)"
say ""
if [ "$SETUP_RC" = 0 ]; then
for pack in "${PACK_MEDIA[@]}"; do
  if (cd "$WORKTREE" && ./scripts/fetch-pack-audio.sh --pack-dir "$pack" --work-dir "$STATE/pack-audio" --verify-only) >>"$REPORT" 2>&1; then
    say "- \`$pack\`: media already valid in the worktree"
    continue
  fi
  say "- \`$pack\`: media missing in the worktree — restoring from \`$REPO_ROOT/$pack/media\` (CoW copy)"
  if [ -d "$REPO_ROOT/$pack/media" ]; then
    mkdir -p "$WORKTREE/$pack/media"
    rsync -a --include='*/' --include='*.wav' --exclude='*' "$REPO_ROOT/$pack/media/" "$WORKTREE/$pack/media/" >>"$REPORT" 2>&1 || true
  fi
  if ! (cd "$WORKTREE" && ./scripts/fetch-pack-audio.sh --pack-dir "$pack" --work-dir "$STATE/pack-audio" --verify-only) >>"$REPORT" 2>&1; then
    say "- \`$pack\`: local bytes did not satisfy the manifest — fetching the catalog-pinned published archive"
    if ! (cd "$WORKTREE" && ./scripts/fetch-pack-audio.sh --pack-dir "$pack" --work-dir "$STATE/pack-audio") >>"$REPORT" 2>&1; then
      say "- FAILED: pack media restore for \`$pack\`"
      SETUP_RC=1
    fi
  fi
  if (cd "$WORKTREE" && ./scripts/fetch-pack-audio.sh --pack-dir "$pack" --work-dir "$STATE/pack-audio" --verify-only) >>"$REPORT" 2>&1; then
    say "- \`$pack\`: media valid (every manifest row hash/size verified)"
  else
    say "- FAILED: \`$pack\` media still fails verification"
    SETUP_RC=1
  fi
done
fi

if [ "$SETUP_RC" = 0 ]; then
  say "- \`pnpm install --frozen-lockfile\`"
  if ! (cd "$WORKTREE" && pnpm install --frozen-lockfile) >>"$REPORT" 2>&1; then
    say "- FAILED: pnpm install"
    SETUP_RC=1
  fi
fi
if [ "$SETUP_RC" = 0 ]; then
  say "- \`pnpm --filter @openlang/desktop build\` (apps/desktop/dist)"
  if ! (cd "$WORKTREE" && pnpm --filter @openlang/desktop build) >>"$REPORT" 2>&1; then
    say "- FAILED: desktop dist build"
    SETUP_RC=1
  fi
fi
if [ "$SETUP_RC" = 0 ]; then
  say "- \`cargo build --bin lts-serve --features serve\` (CARGO_TARGET_DIR=$CARGO_TARGET)"
  if ! (cd "$WORKTREE" && CARGO_TARGET_DIR="$CARGO_TARGET" cargo build --bin lts-serve --features serve) >>"$REPORT" 2>&1; then
    say "- FAILED: cargo build lts-serve --features serve"
    SETUP_RC=1
  fi
fi

SERVE_BIN=$CARGO_TARGET/debug/lts-serve
SERVE_DIST=$WORKTREE/apps/desktop/dist
[ -x "$SERVE_BIN" ] || {
  say "- FAILED: serve binary missing: $SERVE_BIN"
  SETUP_RC=1
}
[ -f "$SERVE_DIST/index.html" ] || {
  say "- FAILED: serve dist missing: $SERVE_DIST/index.html"
  SETUP_RC=1
}
say ""

# ------------------------------------------------------------------ harnesses
read_counts() {
  # "checks pass fail" from a harness result.json; empty on missing/broken file.
  python3 - "$1" <<'PY' 2>/dev/null || true
import json, sys
try:
    d = json.load(open(sys.argv[1]))
except Exception:
    sys.exit(0)
checks = d.get("checks") or []
fails = sum(1 for c in checks if not c.get("pass"))
print(len(checks), len(checks) - fails, fails, (d.get("error") or ""))
PY
}

declare -a ROWS=()
OVERALL=0
if [ "$SETUP_RC" != 0 ]; then
  OVERALL=1
fi

say "## harnesses (each in its own OUT_DIR, sequential: they share the 17900-17959 port window)"
say ""
# Belt, not the load: each harness already mkdtemps its own scratch data dir and
# passes THAT to the lts-serve it spawns, so the owner's store was never
# reachable. LTS_DATA_DIR is exported anyway so nothing outside that spawn can
# inherit the default, and the before/after fingerprint above/below proves it.
mkdir -p "$STATE/isolated-data"
say "- env per harness: \`LTS_DATA_DIR=$STATE/isolated-data\` (harnesses override with their own mkdtemp), \`SERVE_BIN=$SERVE_BIN\`, \`SERVE_DIST=$SERVE_DIST\`, \`OUT_DIR=$RUNDIR/<harness>\`"
say "- harness OUT_DIR note: each script's built-in default is another card's evidence dir (path-motion -> \`state/evidence/PATH-FEEL-MOTION-001\`), so overriding OUT_DIR is mandatory, not cosmetic."
say ""
say "| harness | exit | PASS | FAIL | checks | min | verdict |"
say "| --- | --- | --- | --- | --- | --- | --- |"

for script in "${HARNESS_SCRIPTS[@]}"; do
  base=$(basename "$script" .mjs)
  outdir="$RUNDIR/$base"
  log="$RUNDIR/$base.log"
  mkdir -p "$outdir"

  if [ "$SETUP_RC" != 0 ]; then
    ROWS+=("$script | - | - | - | - | ${MIN_CHECKS[$script]} | SKIPPED (build failed)")
    say "| $base | - | - | - | - | ${MIN_CHECKS[$script]} | SKIPPED (build failed) |"
    OVERALL=1
    continue
  fi

  say ""
  say "### $script"
  say ""
  # NOTE: markdown fences are single-quoted. `say "\`\`\`"` in double quotes makes
  # bash run a command substitution and the script dies mid-loop (measured).
  say '```'
  (
    cd "$WORKTREE" || exit 1
    LTS_DATA_DIR="$STATE/isolated-data" \
      SERVE_BIN="$SERVE_BIN" \
      SERVE_DIST="$SERVE_DIST" \
      OUT_DIR="$outdir" \
      timeout --kill-after=30s "${HARNESS_TIMEOUT}s" node "$script"
  ) >"$log" 2>&1
  rc=$?
  # A timeout kills node only; its serve + Chrome children would survive in the
  # session scope. Sweep just those, precisely: harness serves are the only
  # lts-serve bound inside the 17900-17959 window (the systemd unit is elsewhere),
  # and the Chrome profile dirs are this harness's own mkdtemp names. Only on the
  # timeout path — a green run's children are already reaped by the harness, and
  # an unconditional sweep could clip a human's own concurrent capture run.
  if [ "$rc" = 124 ] || [ "$rc" = 137 ]; then
    pkill -f 'lts-serve 127\.0\.0\.1:179' 2>/dev/null || true
    pkill -f "user-data-dir=$TMPDIR_BASE/lts-" 2>/dev/null || true
    say "- orphan sweep after timeout (rc $rc)"
  fi
  sed 's/^/  /' "$log" >>"$REPORT"
  say '```'

  counts=$(read_counts "$outdir/result.json")
  if [ -z "$counts" ]; then
    total=NA; pass=NA; fail=NA; err=""
  else
    read -r total pass fail err <<<"$counts"
  fi

  # Verdict words the ACTUAL failure, in order: a harness that died on a FAIL is
  # reported as exit-failed first; a check-count shortfall is additional
  # information, never a replacement label (a truncated red run trips the floor
  # too, and calling that "vacuous" alone hides the FAIL that ended the run).
  verdict="PASS"
  reasons=()
  [ "$rc" = 0 ] || reasons+=("exit $rc")
  if [ "$total" = "NA" ]; then
    reasons+=("no result.json")
  elif [ "$total" -lt "${MIN_CHECKS[$script]}" ]; then
    reasons+=("vacuous: $total checks < floor ${MIN_CHECKS[$script]}")
  fi
  if [ "${#reasons[@]}" = 0 ]; then
    verdict="PASS"
  else
    reasons_str=""
    for r in "${reasons[@]}"; do
      if [ -z "$reasons_str" ]; then reasons_str="$r"; else reasons_str="$reasons_str; $r"; fi
    done
    verdict="FAIL($reasons_str)"
  fi
  [ "$verdict" = PASS ] || OVERALL=1

  say ""
  say "- exit \`$rc\`, checks \`$total\` (PASS \`$pass\` / FAIL \`$fail\`), floor \`${MIN_CHECKS[$script]}\` → **$verdict**"
  [ -n "$err" ] && say "- harness error field: \`$err\`"
  fails_seen=$(grep -E '^FAIL |^capture failed' "$log" | sed 's/^/  - /' || true)
  if [ -n "$fails_seen" ]; then
    say "- failing lines:"
    say ""
    say '```'
    printf '%s\n' "$fails_seen" | sed 's/^  //' >>"$REPORT"
    say '```'
  fi
  say "- artifacts: \`$outdir\` (result.json + PNGs), console log \`$log\`"
  ROWS+=("$script | $rc | $pass | $fail | $total | ${MIN_CHECKS[$script]} | $verdict")
done

say ""
say "| harness | exit | PASS | FAIL | checks | min | verdict |"
say "| --- | --- | --- | --- | --- | --- | --- |"
for r in "${ROWS[@]}"; do
  say "| $r |"
done

# ------------------------------------------------------------------ isolation proof: after
LIVE_AFTER=$(fingerprint "$LIVE_DATA_DIR")
SERVE_ALIVE_AFTER=$(probe_serve_port)
say ""
say "## isolation: after"
say ""
say "- \`$LIVE_DATA_DIR\` fingerprint: \`$LIVE_AFTER\`"
if [ "$LIVE_BEFORE" = "$LIVE_AFTER" ]; then
  say "- live data dir unmodified: **yes**"
else
  say "- live data dir unmodified: **NO — something wrote to the owner's real store**"
  OVERALL=1
fi
say "- \`$SERVE_UNIT\` port ${SERVE_PORT:-none} after the run: $SERVE_ALIVE_AFTER (before: $SERVE_ALIVE_BEFORE)"
say "- harnesses ran with \`LTS_DATA_DIR=$STATE/isolated-data\`, \`SERVE_BIN=$SERVE_BIN\`, \`SERVE_DIST=$SERVE_DIST\`"

say ""
if [ "$OVERALL" = 0 ]; then
  say "**TRIPWIRE GREEN** — all ${#HARNESS_SCRIPTS[@]} capture harnesses passed their own assertions and their check-count floors."
else
  say "**TRIPWIRE RED** — see the failing lines above. Attribute and open a fix card in the shape of state/evidence/FIX-PATH-MOTION-CAPTURE-REPIN-001/gates.log; do NOT weaken a harness assertion to get green."
fi
say ""
say "report: \`$REPORT\`"

ln -sfn "$RUNDIR" "$STATE/latest"
printf '%s %s %s\n' "$([ "$OVERALL" = 0 ] && echo OK || echo RED)" "$STAMP" "$COMMIT" >"$STATE/STATUS"

exit "$OVERALL"
