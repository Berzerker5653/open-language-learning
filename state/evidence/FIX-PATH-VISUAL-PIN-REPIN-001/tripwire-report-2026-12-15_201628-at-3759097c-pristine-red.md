# LTS capture tripwire — 2026-12-15_201628

- repo: /home/hunter/game-dev/LTS
- ref: origin/main (sync=1)
- state dir: /home/hunter/.local/state/lts-capture-tripwire

## isolation: live data dir before

- `/home/hunter/.local/share/openlang` fingerprint: `33b2cd328891b67fa324b7e6bd5ffdb09cb2be34ee912b27b4fcdfc547a4ed24`
- `lts-serve.service` port: `17631` (state before: answering)
- harness port window `17900-17959` disjoint from it: `yes`

## build (clean worktree at origin/main)

- checked out `origin/main`
- worktree tracked files vs `origin/main`: clean
- built commit: `3759097c`

## pack media (gitignored bulk audio; same two calls ci.sh makes)

fetch-pack-audio: summary languages/ru-RU: rows checked=5892 files valid=5892 files restored=0 files already valid=5892 rows failing=0
- `languages/ru-RU`: media already valid in the worktree
- `pnpm install --frozen-lockfile`
Scope: all 7 workspace projects
✓ Lockfile passes supply-chain policies (verified 14d ago)
Lockfile is up to date, resolution step is skipped
Done in 16ms using pnpm v12.8.1
- `pnpm --filter @openlang/desktop build` (apps/desktop/dist)
$ vite build
vite v8.3.3 building client environment for production...
transforming...
✓ 75 modules transformed.
rendering chunks...
computing gzip size...
dist/index.html                   0.46 kB │ gzip:   0.29 kB
dist/assets/index-M2SQRimY.css   42.02 kB │ gzip:   8.90 kB
dist/assets/event-Cs4tbPx2.js     1.03 kB │ gzip:   0.54 kB
dist/assets/index-BIci6WiN.js   479.30 kB │ gzip: 140.32 kB

✓ built in 197ms
- `cargo build --bin lts-serve --features serve` (CARGO_TARGET_DIR=/home/hunter/.local/state/lts-capture-tripwire/cargo-target)
   Compiling lts-desktop v0.4.3-alpha.1 (/home/hunter/.local/state/lts-capture-tripwire/worktree/apps/desktop/src-tauri)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 4.96s

## harnesses (each in its own OUT_DIR, sequential: they share the 17900-17959 port window)

- env per harness: `LTS_DATA_DIR=/home/hunter/.local/state/lts-capture-tripwire/isolated-data` (harnesses override with their own mkdtemp), `SERVE_BIN=/home/hunter/.local/state/lts-capture-tripwire/cargo-target/debug/lts-serve`, `SERVE_DIST=/home/hunter/.local/state/lts-capture-tripwire/worktree/apps/desktop/dist`, `OUT_DIR=/home/hunter/.local/state/lts-capture-tripwire/runs/2026-12-15_201628/<harness>`
- harness OUT_DIR note: each script's built-in default is another card's evidence dir (path-motion -> `state/evidence/PATH-FEEL-MOTION-001`), so overriding OUT_DIR is mandatory, not cosmetic.

| harness | exit | PASS | FAIL | checks | min | verdict |
| --- | --- | --- | --- | --- | --- | --- |

### scripts/path-motion-capture.mjs

```
  PASS the scene seeded: one DONE unit and one honest IN PROGRESS unit — {"fully":{"done":true,"refs":"4/4"},"partial":{"done":false,"refs":"3/4"},"rounds":1}
  PASS RING FILL: the arc eases to a new proven fraction (stroke-dasharray transition, ~300ms) — {"arcTransition":"stroke-dasharray, stroke","arcDuration":"0.3s, 0.2s"}
  PASS a current node exists in the opened band (pulse host present) — {"currentPresent":true}
  PASS CURRENT-NODE PULSE: the current ring wears a breathing halo that iterates forever — {"haloName":"path-current-pulse","haloDuration":"2.4s","haloIterations":"infinite"}
  PASS NODE TAP: the ring has a transform transition so the press springs (not snaps) — {"ringTransition":"transform"}
  PASS SECTION EXPAND: nodes carry a keyframe entrance (rise + fade) — [{"name":"path-node-in","delay":"0s","duration":"0.24s"},{"name":"path-node-in","delay":"0.03s","duration":"0.24s"},{"name":"path-node-in","delay":"0.06s","duration":"0.24s"},{"name":"path-node-in","delay":"0.09s","duration":"0.24s"},{"name":"path-node-in","delay":"0.12s","duration":"0.24s"}]
  PASS SECTION EXPAND: the entrance cascades (delay grows along the track) — {"delays":[0,0.03,0.06,0.09,0.12]}
  PASS the done check pops in (marker keyframe present) — {"markerName":"path-marker-pop","markerDuration":"0.26s"}
  PASS section toggles have a press transition (tap affordance, 120ms family) — {"toggleTransition":"transform, background-color, border-color"}
  PASS NODE TAP: pressing the row scales the ring down (press state lands under a real CDP touch tap) — {"pressedClass":true,"pressedScale":0.9,"transform":"matrix(0.9, 0, 0, 0.9, 29, 0)","targetState":"current"}
  PASS NODE TAP: release springs the ring back to full size — {"releasedScale":1.00313,"transform":"matrix(1.00313, 0, 0, 1.00313, 29, 0)"}
  PASS SECTION EXPAND: the opened band's nodes are mid-entrance right after the tap — {"mounted":true,"firstNodeAnim":"path-node-in","firstNodeOpacityMid":"0.590989"}
  PASS SECTION COLLAPSE: the list animates out (exit keyframe plays while still mounted) — {"mounted":true,"cls":"path-nodes path-nodes--closing","anim":"path-nodes-close","dur":"0.18s"}
  PASS SECTION COLLAPSE: the list unmounts after the exit plays (no stuck ghosts) — {"stillMounted":false}
  PASS REDUCED MOTION: arc fill transition collapses to ~0 — {"arcDur":"1e-05s"}
  PASS REDUCED MOTION: the pulse stops breathing (one iteration, ~0 duration) — {"haloDur":"1e-05s","haloIter":"1"}
  PASS REDUCED MOTION: the entrance cascade collapses to ~0 (content simply appears) — {"nodeDur":"1e-05s"}
```

- exit `0`, checks `17` (PASS `17` / FAIL `0`), floor `17` → **PASS**
- artifacts: `/home/hunter/.local/state/lts-capture-tripwire/runs/2026-12-15_201628/path-motion-capture` (result.json + PNGs), console log `/home/hunter/.local/state/lts-capture-tripwire/runs/2026-12-15_201628/path-motion-capture.log`

### scripts/path-visual-capture.mjs

```
  FAIL a fully-drilled letter unit is DONE on the API — {"done":[]}
  PASS a three-of-four unit is IN PROGRESS with an honest partial fill — [{"unit":"ru.unit.on-ramp.cyrillic-a-o-m-t","refs_done":3,"refs_total":4},{"unit":"ru.unit.on-ramp.cyrillic-k-e-n-s","refs_done":3,"refs_total":4},{"unit":"ru.unit.on-ramp.cyrillic-stress-review","refs_done":6,"refs_total":36}]
  PASS the pin sits on a unit the learner started (never past real progress) — [{"unit":"ru.unit.on-ramp.cyrillic-a-o-m-t","in_progress":true,"refs_done":3,"refs_total":4},{"unit":"ru.unit.on-ramp.cyrillic-k-e-n-s","in_progress":true,"refs_done":3,"refs_total":4},{"unit":"ru.unit.on-ramp.cyrillic-r-v-u-kh","in_progress":false,"refs_done":0,"refs_total":4},{"unit":"ru.unit.on-ramp.cyrillic-b-p-d-g","in_progress":false,"refs_done":0,"refs_total":7},{"unit":"ru.unit.on-ramp.cyrillic-stress-review","in_progress":true,"refs_done":6,"refs_total":36}]
  PASS units ahead of the visited pair stay locked — {"lockedSample":["ru.unit.on-ramp.greetings-01","ru.unit.on-ramp.greetings-02"]}
  FAIL the pinned section counts at least one proven-done unit (no 0-done-past-a-pin) — {"pinBand":"on-ramp","bandDone":0}
  FAIL home reached a stable pack-loaded state before measurement (no load flicker) — {"healthyStreak":0}
  capture failed: navigation error: home never settled into a pack-loaded state
```

- exit `1`, checks `6` (PASS `3` / FAIL `3`), floor `17` → **FAIL(exit 1; vacuous: 6 checks < floor 17)**
- harness error field: `navigation error: home never settled into a pack-loaded state`
- failing lines:

```
- FAIL a fully-drilled letter unit is DONE on the API — {"done":[]}
- FAIL the pinned section counts at least one proven-done unit (no 0-done-past-a-pin) — {"pinBand":"on-ramp","bandDone":0}
- FAIL home reached a stable pack-loaded state before measurement (no load flicker) — {"healthyStreak":0}
- capture failed: navigation error: home never settled into a pack-loaded state
```
- artifacts: `/home/hunter/.local/state/lts-capture-tripwire/runs/2026-12-15_201628/path-visual-capture` (result.json + PNGs), console log `/home/hunter/.local/state/lts-capture-tripwire/runs/2026-12-15_201628/path-visual-capture.log`

### scripts/path-pin-consistency-capture.mjs

```
  PASS the scene seeded: one DONE unit and one honest IN PROGRESS unit — {"drilledFully":9,"drilledPartial":8}
  PASS the pin rule has an answer for this scene — {"wantPin":"ru.unit.on-ramp.cyrillic-a-o-m-t"}
  PASS home reached a stable pack-loaded state before measurement (no load flicker) — {"healthyStreak":3}
  PASS exactly ONE 'You are here' pin exists on the track — {"pinCount":1,"pinUnit":"ru.unit.on-ramp.cyrillic-a-o-m-t","engineCurrent":["ru.unit.on-ramp.cyrillic-a-o-m-t","ru.unit.on-ramp.cyrillic-k-e-n-s","ru.unit.on-ramp.cyrillic-r-v-u-kh","ru.unit.on-ramp.cyrillic-b-p-d-g","ru.unit.on-ramp.cyrillic-stress-review"]}
  PASS the pin marks WHERE THE LEARNER IS — the rule's unit, not the plan's suggestion — {"domPin":"ru.unit.on-ramp.cyrillic-a-o-m-t","ruleExpected":"ru.unit.on-ramp.cyrillic-a-o-m-t","engineCurrent":["ru.unit.on-ramp.cyrillic-a-o-m-t","ru.unit.on-ramp.cyrillic-k-e-n-s","ru.unit.on-ramp.cyrillic-r-v-u-kh","ru.unit.on-ramp.cyrillic-b-p-d-g","ru.unit.on-ramp.cyrillic-stress-review"]}
  PASS the next-up affordance matches the rule: chip iff the offer names ANOTHER unit than the pin — {"chipPresent":false,"chipExpected":false,"offerUnit":"ru.unit.on-ramp.cyrillic-a-o-m-t","pinUnit":"ru.unit.on-ramp.cyrillic-a-o-m-t","chipText":null}
  PASS the load scroll lands a little BEFORE the pin: pin in view, not glued to the top — {"pinTop":394,"pinInView":true}
  FAIL context above the pin stays visible after the load scroll — {"nodesAbovePin":0,"visibleAbove":0,"aboveDone":0}
```

- exit `1`, checks `8` (PASS `7` / FAIL `1`), floor `10` → **FAIL(exit 1; vacuous: 8 checks < floor 10)**
- failing lines:

```
- FAIL context above the pin stays visible after the load scroll — {"nodesAbovePin":0,"visibleAbove":0,"aboveDone":0}
```
- artifacts: `/home/hunter/.local/state/lts-capture-tripwire/runs/2026-12-15_201628/path-pin-consistency-capture` (result.json + PNGs), console log `/home/hunter/.local/state/lts-capture-tripwire/runs/2026-12-15_201628/path-pin-consistency-capture.log`

| harness | exit | PASS | FAIL | checks | min | verdict |
| --- | --- | --- | --- | --- | --- | --- |
| scripts/path-motion-capture.mjs | 0 | 17 | 0 | 17 | 17 | PASS |
| scripts/path-visual-capture.mjs | 1 | 3 | 3 | 6 | 17 | FAIL(exit 1; vacuous: 6 checks < floor 17) |
| scripts/path-pin-consistency-capture.mjs | 1 | 7 | 1 | 8 | 10 | FAIL(exit 1; vacuous: 8 checks < floor 10) |

## isolation: after

- `/home/hunter/.local/share/openlang` fingerprint: `33b2cd328891b67fa324b7e6bd5ffdb09cb2be34ee912b27b4fcdfc547a4ed24`
- live data dir unmodified: **yes**
- `lts-serve.service` port 17631 after the run: answering (before: answering)
- harnesses ran with `LTS_DATA_DIR=/home/hunter/.local/state/lts-capture-tripwire/isolated-data`, `SERVE_BIN=/home/hunter/.local/state/lts-capture-tripwire/cargo-target/debug/lts-serve`, `SERVE_DIST=/home/hunter/.local/state/lts-capture-tripwire/worktree/apps/desktop/dist`

**TRIPWIRE RED** — see the failing lines above. Attribute and open a fix card in the shape of state/evidence/FIX-PATH-MOTION-CAPTURE-REPIN-001/gates.log; do NOT weaken a harness assertion to get green.

report: `/home/hunter/.local/state/lts-capture-tripwire/runs/2026-12-15_201628/report.md`
