# FIX-PATH-VISUAL-PIN-REPIN-001 — re-pin path-visual-capture + path-pin-consistency-capture to the current seed state

Board `t_6a7a05c3`, lane commit shape of FIX-PATH-MOTION-CAPTURE-REPIN-001 (its
technique is the template: measure with API+DOM probes on a fresh build, pin the
seed scene to `unit_path` ENGINE truth, accept the ortho row's own `sound`, and
bank the same-build pristine-RED vs re-pinned-GREEN pair). Dev-only capture
tooling: zero product code, zero `languages/**`, zero tests, zero journeys.

## The red (measured twice, byte-stable)

The parent tripwire (CHORE-CAPTURE-CI-TRIPWIRE-001) first ran at `0443200b`
2026-12-15 19:34: path-visual FAIL(6 checks < floor 17), path-pin-consistency
FAIL(8 < floor 10), path-motion PASS. This lane re-ran the SHIPPED runner at
origin/main `3759097c` with the PRISTINE harnesses and reproduced the identical
shape (`state/evidence/FIX-PATH-VISUAL-PIN-REPIN-001/tripwire-report-2026-12-15_201628-at-3759097c-pristine-red.md`):
path-visual `3 PASS / 3 FAIL, exit 1, vacuous`, path-pin-consistency
`7 PASS / 1 FAIL, exit 1, vacuous`, motion `17/17 PASS`. STATUS file read
`RED 2026-12-15_201628 3759097c`.

## Attribution (probe-measured, not recalled)

Three probe rounds against the tripwire's own isolated build (binary sha
`1a9c41dc…156f`, dist `worktree/apps/desktop/dist`) — probe scripts lived in
the lane's scratch dir; key artifacts banked under the card's evidence dir:

1. **Drill matcher drift — `cfaf1538` FIX-LETTER-DRILLS-001 (2026-11-27).**
   Both red harnesses match only `meta.reading`/`meta.symbol`. Probe phase A
   reproduced the red exactly: `ru.orth.cyrillic.t` and `ru.orth.cyrillic.n`
   return "no usable task" (the sound-mode prompt's choices are romanized — т
   renders as choice `t`), everything else flips; unit_path then never reports
   DONE → `{"done":[]}`, `bandDone:0`, and pin-consistency's pin falls to the
   first ladder row → `{"nodesAbovePin":0,"visibleAbove":0,"aboveDone":0}`.
   With the matcher extended to the ortho row's own `sound`, round 0 alone
   produced `a-o-m-t 4/4 done=true`, `k-e-n-s 3/4` — zero failures.
   (`cfaf1538` landed 13 days after pin-consistency's last green (2026-11-25
   `aadcda3c`) and 5 days after path-visual's last touch (2026-11-28
   `7e46c381`) — both silently drifted.)

2. **path-visual `{"healthyStreak":0}` — `install_catalog_pack` version float
   × `6c84d2f6`-era DISCLOSURE-RELOCATION-001 (2026-11-29).** NOT a missing
   nav guard (the card body's claim; `homeHealthy()` exists in all three
   scripts — the card's own correction comment is right). `homeHealthy()`
   demanded the literal string `Russian Reference Pack` in `body.innerText`.
   Since DISCLOSURE-RELOCATION-001 removed the pack posture line from Today by
   design (home.tsx comment: "Today claims nothing about the pack"), that
   string reaches the DOM **only** via the pack-UPDATE banner, which renders
   when the installed version != the catalogue pin. Measured side-by-side on
   one binary: catalog-installed profile (pack **0.5.6**, == catalogue pin
   0.5.6) renders the fully loaded path (12 `[data-unit]` rows) with **zero**
   DOM text nodes containing the string — `elements with pack string: []` —
   while repo-installed 0.5.7 shows it only because 0.5.7 > 0.5.6. So
   healthyStreak=0 was a proxy dead-on-arrival inside a fully healthy home:
   the nav guard reporting a false alarm, not a product flicker.

3. **pin-consistency floor — the chip branch went unexercisable with the
   harness's original scene on today's engine.** With the ORIGINAL card scene
   honestly seeded on today's engine (first unit DONE, second 3/4), the
   engine's `current_offer` names the SAME half-drilled unit the pin rule
   picks (both `cyrillic-k-e-n-s`) → `chipPresent:false` → the two chip
   conditionals never run → 8 checks < floor 10 → `FAIL(vacuous)` BY DESIGN
   even though every executed check passes (`aboveDone:1` now, and the
   original FAIL line "context above the pin…" flips green with real done
   work above the pin). The chip legitimately exists only when offer != pin;
   today that means **review work in progress while the plan offers fresh
   introduction material**. Probe scene 2 measured exactly that with the
   chip branch live: two letter units engine-DONE + the on-ramp review unit
   at ≥1 proven ref → pin = review unit (first in-progress in ladder order,
   DOM pin agrees), offer = `introduction r-v-u-kh` ≠ pin, `chipPresent:true`
   ("Next up: Printed Cyrillic: Р р, В в, У у, Х х · ~3 min"),
   `nodesAbovePin:9 visibleAbove:6 aboveDone:2`. This is also precisely the
   scene the banked green (PATH-PIN-CONSISTENCY-001 `result.json`: pin on
   the review unit, 19 nodes above, chip naming r-v-u-kh) gated — the
   harness had drifted away from its own card's proven scene.

## What each re-pin does (no assertion weakened; check names byte-identical)

`scripts/path-visual-capture.mjs`
- install: `install_catalog_pack` → `install_pack` (the repo pack this harness
  runs next to — the tripwire gates the build under test, and the published
  catalogue floats independently: measured 0.5.6 vs repo 0.5.7 on 2026-12-15;
  motion and pin-consistency already install the repo pack).
- drill matcher: `[meta.reading, meta.symbol]` → also `meta.sound` (same
  fail-safe argument as path-motion's re-pin: only the ref's OWN sound grades
  correct; a row without a sound stays unmatched).
- seeding: one-pass drill-each-ref → bounded rounds until **unit_path itself**
  reports target0 DONE and target1 an honest partial.
- `homeHealthy()`: dropped the dead `'Russian Reference Pack'` text proxy
  (justification above — after DISCLOSURE-RELOCATION-001 the check's name,
  "stable pack-loaded state (no load flicker)", is the contract), and ADDED
  the transient `'Switching languages'` rejection the old proxy never caught.
  Net on the flicker promise: stricter, not weaker.
- section-counter check: re-pinned for **TODAY-SLIM-001** (`455ea8c7`,
  2026-11-29 — "a band states its progress ONCE"). With units hidden
  behind the counted tail (`.path-later-units`, "+ N later units") the
  header's `.path-section-count` MUST NOT render (home.tsx gates it on
  `laterUnits === 0`); the pre-Nov-29 harness read it as always-present,
  measured `{"domCounter":"","apiBandDone":1}` at the same-build green
  run. The owner property the check guards — a section never states a
  wrong or doubled done-count — is now asserted per scene with the branch
  chosen by API truth (no either-way escape): tail scene → no done-count
  exists AND the tail's `data-hidden` equals the API's units-not-shown
  for the band; all-visible scene → counter equals the API's proven-done
  nodes. Not a product defect: the counter's removal IS the shipped
  owner decision, cited; the harness encoded the pre-decision DOM.

`scripts/path-pin-consistency-capture.mjs`
- drill matcher + engine-truth seeding loop: identical shape to path-visual.
- check 1 "the scene seeded: one DONE unit and one honest IN PROGRESS unit":
  pass condition moved from the harness's own drill tally (an INFERRED green —
  it PASSED at the tripwire red while the API showed zero DONE units) to
  engine truth via `result.api.done/inProgress`. Strengthening, same name.
- scene: two leading letter units drilled DONE + the on-ramp review unit
  (`ru.unit.on-ramp.cyrillic-stress-review`, pinned by id with a loud throw if
  the pack renames it) started to an honest partial — the measured
  pin-vs-offer divergence that makes the card's chip branch run (attribution:
  section 3 above; today's `current_offer` semantics come in at TODAY-FIRSTSCREEN-001
  `6c84d2f6` (2026-11-23), and a comment-only correction belongs there rather
  than a causal claim: what this lane MEASURED is the offer/pin convergence,
  whose first-attributable product change is 6c84d2f6's plan surface; the
  letter-drill part of the red is cfaf1538).
- `homeHealthy()`: identical proxy re-pin as path-visual.

**Check-name diff vs HEAD (programmatic):** path-visual 18→18,
path-pin-consistency 10→10, removed=[], added=[], identical order. Numeric
literal deltas trace entirely to comment prose (dates, card ids) and the
seed-round bound — no threshold, width, or geometry constant moved
(`state/evidence/FIX-PATH-VISUAL-PIN-REPIN-001/check-name-diff.txt`,
`numeric-delta.txt`).

## Same-build proof pair

- Pristine RED: shipped runner, SYNC=1, `3759097c`, report banked
  (`tripwire-report-2026-12-15_201628-at-3759097c-pristine-red.md`).
- Re-pinned GREEN: same run dir WITHOUT sync (no rebuild) — same binary
  (sha256 re-verified post-run) and same dist asset manifest — with the two
  edited harnesses copied into the worktree. Result: banked under this card's
  OUT_DIR as `result.json` (path-visual), `result-pin-consistency.json`
  (pin-consistency) + per-harness logs; see `gates.log`.
- Final proof (MEASURED, done): shipped runner with `sync=1` at the pushed
  origin/main `d6712644`, full rebuild + clean-tree assertion —
  path-motion **17/17**, path-visual **18/18**, path-pin-consistency **10/10**,
  every harness exit 0, `grep -c "^  FAIL"` over the three console logs = 0/0/0,
  **runner exit 0**, STATUS file flipped from
  `RED 2026-12-15_201628 3759097c` to **`OK 2026-12-15_203633 d6712644`**.
  Report `tripwire-report-2026-12-15_203633-at-d6712644-FINAL-GREEN.md`,
  console `final-green-run-console.log`, both `result.json`s + PNGs banked as
  `result-*-FINAL-GREEN.json` / `FINAL-GREEN-*-*.png`. Because `d6712644`
  touches only the two harness `.mjs` files (`crates/` and `apps/desktop/`
  diffs are empty), this run's binary and dist are built from identical inputs
  to the proof pair above — the green gates the same product build.
- Iteration honestly kept: the first same-build green attempt measured
  path-visual **17/18** (pin-consistency already 10/10) because the
  section-counter check was still reading the pre-TODAY-SLIM-001 DOM. That
  red-in-progress run is banked
  (`tripwire-report-2026-12-15_202110-at-3759097c-localgreen-pin10-visual17of18.md`,
  `path-visual-invocation2-17of18.log`) so the D5 re-pin is evidenced, not
  asserted.

## Deviations / follow-ups

- Deviation from the card body: the body's attribution claimed the reds "carry
  ZERO of the … home-navigation-guard logic". Measured: `homeHealthy()` exists
  in all three scripts (4 hits each) and NEITHER red harness presses a track
  row (no `Input.dispatchTouchEvent` in either file), so the control-free
  press-target class does not apply here. The real third cause is the
  healthyStreak text proxy (section 2). The card's own 19:49 correction
  comment anticipated exactly this.
- **Latent red owned by nobody:** `scripts/path-motion-capture.mjs` (untouched
  per the Do-NOT list) still gates on the `'Russian Reference Pack'` innerText
  string inside its own `homeHealthy()`. It passes today ONLY because repo
  0.5.7 > catalogue 0.5.6. When RU 0.5.7 publishes and the catalogue re-pins,
  the update banner disappears and path-motion will go red with a healthy
  home. A future card should apply this lane's proxy re-pin to path-motion.
  (Recorded for the planner; NOT executed here.)
- Vacuous-default risk (inherited note from the motion card): floors
  (17/17/10) are banked-green counts; a scene that structurally cannot run
  some conditional checks trips the floor by design rather than silently
  shrinking — this lane met that rule head-on (section 3) and fixed the scene
  instead of lowering a floor.
