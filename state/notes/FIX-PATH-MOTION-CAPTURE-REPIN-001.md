# FIX-PATH-MOTION-CAPTURE-REPIN-001 — re-pin path-motion-capture to current seed state

## Verdict

scripts/path-motion-capture.mjs is GREEN at HEAD after the re-pin: 17/17 PASS, exit 0
(result.json + PNGs banked in this card's evidence dir). Two NAVIGATION/SEED expectations
were re-pinned; zero motion assertions were changed, added, or loosened. The harness red was
never a motion regression — every animation rule stayed intact through the month of drift.

Board run 587 re-verified this independently after run 586 exhausted its iteration budget at
the commit step: fresh `cargo build --bin lts-serve --features serve` + `npm run -s build` at
HEAD 6d03797f, then the PRISTINE harness (harness file stash-cycled out) RED at that same build
— 10 PASS / 1 FAIL `markerName:null` + `navigation error: no collapsed section to expand`, exit 1,
log banked as `path-motion-pristine-harness-red-at-6d03797f.log` — and the re-pinned harness
GREEN twice on that same build, exit 0, 17/17. Red and green therefore share one binary and one
dist: the only variable is the harness's two expectations. The check-name lists of the HEAD and
re-pinned versions diff EMPTY (17/17, same order), and the numeric-literal multiset diff between
them lands only in comments and in the new seeding loop — no threshold moved.

## The two reds, attributed (measured, not recalled)

Baseline proof of the reds at pristine main lives with the parent card
FIX-TOUCH-HOVER-LATCH-001: `path-motion-capture-HEAD-baseline.log` (stash-cycle) and
`path-motion-capture-lane.log`, byte-identical; run-2 re-verified byte-identity again at
HEAD. Last known green: state/evidence/PATH-FEEL-MOTION-001/gates.log (2026-11-23).

Empirical attribution this lane (API + DOM probes on a fresh dataDir against the freshly
built HEAD serve binary; digests kept in the lane-run notes below):

1. **FAIL "the done check pops in (marker keyframe present)"** — `{"markerName":null}`.
   The harness inferred the scene from DRILL COUNTS (`drilledFully > 0`), never from engine
   state. One letter per on-ramp unit went silently unanswered:
   `drill()` matched only the ortho rows' `reading`/`symbol` strings, but
   FIX-LETTER-DRILLS-001 (cfaf1538, 2026-11-27 — AFTER the harness's last green) rotated
   the letter drill into sound-mode prompts for the false-friend letters — т answers
   arrive romanized (`choices ["t","a","o","m"]`), н likewise (`["a","o","n","m"]`;
   probe2 drill-diag). Those refs failed every attempt, so "fully drilled" units sat at
   `refs_done 3/4, done:false` (probe1 targetsState) — the scene never contained a
   DONE node, and `.path-node--done .path-node-marker` legitimately found no subject.
   The CSS rule (styles.css path-marker-pop @2971 + ARCH-HOTSPOT-002 @3020) was never the
   problem.

2. **"navigation error: no collapsed section to expand"** — the press step picks
   `in-progress ?? current ?? first` visible node and touches its center. That is the
   PINNED frontier row, and TODAY-FIRSTSCREEN-001 (6c84d2f6, 2026-11-23 — the same day as
   the harness's last green, landed after the green run) rides a "Start today's plan"
   pill (`<button className="path-node-start">` → `startPlan()`, home.tsx:1772, rendered when
   `n.unit_id === pinTarget`) on exactly that row. The CDP tap hit
   the pill, `startPlan()` navigated to the session screen, every `.path-section-toggle`
   unmounted, and the band-toggle pass reported the misleading "no collapsed section"
   error. (DOM probe: with the tap avoided, the section scaffold is on-ramp open +
   A1/A2/B1/B2 closed with `aria-expanded="false"` — the original collapse query is fine
   once navigation stops happening under it.)

## The two re-pinned expectations (and what was NOT touched)

1. **Seed scene pinned to engine truth** (`the scene seeded` check): the harness now drives
   drills (unique refs, ≤4 rounds, matcher also accepting the ref's own `sound` so
   sound-mode prompts can be answered) until `unit_path` ITSELF reports target0
   `done:true` with `refs_done == refs_total` and target1 `done:false, refs_done >= 1`.
   If the engine never flips, the check FAILS with the measured refs — an honest red,
   never an inferred green. Strictly stronger than the old drill-count check.
2. **Press target pinned control-free**: the touch target is now a visible node with no
   `button`/`a` descendant (in-progress → current → any, among control-free rows). Still
   a real CDP touch on a real `.path-node` ring; by construction it cannot navigate. A
   navigation guard (`homeHealthy()` re-check before the band-toggle pass) makes any
   future tap-navigation failure name itself honestly.

Motion assertions UNCHANGED, check-for-check: arc stroke-dasharray easing, current-pulse
halo (2.4s infinite), ring transform transition + press scale <1 + release spring-back,
entrance keyframes + staggered delays, marker keyframe (same selector — it now has its
subject back), toggle press transition, collapse exit keyframe before unmount, all three
reduced-motion collapses. Same 17 checks, same names, same thresholds.

## Lane gates

`state/evidence/FIX-PATH-MOTION-CAPTURE-REPIN-001/gates.log` — fresh-build record, the
pristine-harness RED command + exit code, the acceptance command + exit code read via
`${PIPESTATUS[0]}`, all 17 result lines (byte-diffed against the run's own stdout), the
re-pin/attribution write-up and the gate summary. `path-motion-pristine-harness-red-at-6d03797f.log`
is the RED run's raw stdout. `result.json` + the four PNGs are from the banked GREEN run.

`node --check` 0 · `npx prettier --check` 0 · `python3 tools/validate_handoff.py` 0
(HANDOFF VALIDATION PASSED). vitest/tsc NOT re-run: this lane changed zero product code, zero
tests, zero journeys (the parent card banked tsc 0 + vitest 87 files / 746 tests at cbc9fd2c).

**Ledger repair carried in this lane:** main at 6d03797f had a `state/task-state.json` record for
`FIX-JA-SUP3-FULLWIDTH-001` with no `tasks/ROADMAP.yaml` entry — the only such record — so
`validate_handoff.py` failed at HEAD with `FAIL task-state: unknown task
FIX-JA-SUP3-FULLWIDTH-001`. Its ROADMAP registration (+ `optional_tasks` entry) is restored here,
transcribed from that card's own banked `gates.log`. Its `tasks/KANBAN.md` done-row is still
missing and deliberately NOT paraphrased by this lane — planner/that card's follow-up.

**Two operational pitfalls for the next capture-harness worker:**
- `OUT_DIR` on these capture scripts DEFAULTS TO ANOTHER CARD'S EVIDENCE DIR
  (`path-motion-capture.mjs` → `state/evidence/PATH-FEEL-MOTION-001`). Running a card's verbatim
  acceptance command overwrites the original card's `result.json` + PNGs. Always pass
  `OUT_DIR=state/evidence/<this card>/`.
- `CAPTURE_TAG` is honoured by some capture scripts and ignored by others
  (`grep -n CAPTURE_TAG scripts/path-motion-capture.mjs` = 0). Never infer from an env var in the
  card text that it does anything; read the script.

## Scope discipline

Only `scripts/path-motion-capture.mjs` changed (dev-only evidence tooling; not wired into
CI — ci.sh/ci.yml grep 0, which is exactly how this drifted silently). Zero product code,
zero languages/**, zero tests, zero journeys. SIM hook: harness card → ~/.hermes/sim/lts.md
entry appended.

Follow-up (NOT this lane, planner call): wiring the capture into CI or a scheduled tripwire
so harness-vs-seed drift goes loud, not quiet — that is the structural fix for "a month of
silent drift".
