#!/usr/bin/env bash
# REVIEW-ARCH-HOTSPOT-2026-12-20 reviewer negative controls.
# Reviewer NCs are DIFFERENT mutation sites than the lane's probes A/B/C:
# the lane broke shared pins INSIDE the harness (h2 text, target pin, no-Check
# absence). The reviewer instead (1) flips the Play-the-sentence label pin,
# (2) flips the pack pin, (3-5) mutates each journey's CALL SITE (sentence +
# "X"), proving the per-journey sentence parameter is honest end to end:
# the failure echo must carry that journey's OWN sentence, never a shared one.
# Usage: reviewer_ncs.sh <worktree-at-7fdfac10> <output-log>
set -u
W="$1"; OUT="$2"
HA="$W/apps/desktop/src/journeys/harness.tsx"
RU="$W/apps/desktop/src/journeys/ru-modality.journey.tsx"
UP="$W/apps/desktop/src/journeys/upperband-sequence.journey.tsx"
JOURNEYS="src/journeys/ru-modality.journey.tsx src/journeys/upperband-sequence.journey.tsx"

mut() { python3 - "$1" "$2" "$3" <<'PY'
import sys
p, old, new = sys.argv[1], sys.argv[2], sys.argv[3]
s = open(p).read()
assert s.count(old) == 1, f"anchor not unique in {p}: {s.count(old)}"
open(p, "w").write(s.replace(old, new, 1))
PY
}

probe() {
  local name="$1"
  echo "===== $name =====" >> "$OUT"
  ( cd "$W/apps/desktop" && npx vitest run $JOURNEYS 2>&1 ) \
    | grep -E "AssertionError|Test Files|Tests |✓|×" | head -24 >> "$OUT" 2>&1
  local rc=${PIPESTATUS[0]}
  echo "VITEST_RC[$name]: $rc" >> "$OUT"
  ( cd "$W" && git checkout -- apps/desktop/src/journeys/ )
}

echo "# REVIEW-ARCH-HOTSPOT-2026-12-20 reviewer negative-control battery" > "$OUT"
echo "worktree: $(cd "$W" && git rev-parse HEAD)" >> "$OUT"

probe clean-control

mut "$HA" 'expect(app.button(speaking, "Play the sentence")).toBeTruthy();' \
          'expect(app.button(speaking, "MUTANT-PLAY")).toBeTruthy();'
probe NC1-card-shape-play-label-pin-flipped

mut "$HA" 'expect(attempt.pack_id).toBe(RU);' \
          'expect(attempt.pack_id).toBe(RU + "-MUTANT");'
probe NC2-dictation-pack-pin-flipped

mut "$RU" 'expectGuidedSpeakingCard(app, speaking, RU_SENTENCE);' \
          'expectGuidedSpeakingCard(app, speaking, RU_SENTENCE + "X");'
probe NC3-ru-callsite-sentence-perturbed

mut "$UP" 'await expectRecordedDictationCheck(app, engine, speaking, J1);' \
          'await expectRecordedDictationCheck(app, engine, speaking, J1 + "X");'
probe NC4-upper-callsite-dictation-sentence-perturbed

mut "$RU" 'await expectRecordedDictationCheck(app, engine, speaking, RU_SENTENCE);' \
          'await expectRecordedDictationCheck(app, engine, speaking, RU_SENTENCE + "X");'
probe NC5-ru-callsite-dictation-sentence-perturbed

echo "worktree-after-restore: $(cd "$W" && git status --short | wc -l) dirty files" >> "$OUT"
echo "BATTERY_COMPLETE" >> "$OUT"
