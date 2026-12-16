# LTS capture tripwire — 2026-12-16_002907

- repo: /home/hunter/game-dev/LTS
- ref: origin/main (sync=1)
- state dir: /home/hunter/.local/state/lts-capture-tripwire

## isolation: live data dir before

- `/home/hunter/.local/share/openlang` fingerprint: `d1f54f849bccb80f6a5e15fe3290795859fa7c0073e12a0cc9c789ab1195e655`
- `lts-serve.service` port: `17631` (state before: answering)
- harness port window `17900-17959` disjoint from it: `yes`

## build (clean worktree at origin/main)

- checked out `origin/main`
- worktree tracked files vs `origin/main`: clean
- built commit: `e58e092f`

## pack media (gitignored bulk audio; same two calls ci.sh makes)

fetch-pack-audio: languages/ru-RU: ru.sent.cp.p34: byte length 169004 != manifest 128444 (media/ru.sent.cp.p34.wav)
fetch-pack-audio: languages/ru-RU: ru.sent.cp.p36: byte length 122924 != manifest 158444 (media/ru.sent.cp.p36.wav)
fetch-pack-audio: summary languages/ru-RU: rows checked=5892 files valid=5890 files restored=0 files already valid=5890 rows failing=2
- `languages/ru-RU`: media missing in the worktree — restoring from `/home/hunter/game-dev/LTS/languages/ru-RU/media` (CoW copy)
fetch-pack-audio: summary languages/ru-RU: rows checked=5892 files valid=5892 files restored=0 files already valid=5892 rows failing=0
fetch-pack-audio: summary languages/ru-RU: rows checked=5892 files valid=5892 files restored=0 files already valid=5892 rows failing=0
- `languages/ru-RU`: media valid (every manifest row hash/size verified)
- `pnpm install --frozen-lockfile`
Scope: all 7 workspace projects
✓ Lockfile passes supply-chain policies (verified 14d ago)
Lockfile is up to date, resolution step is skipped
Done in 20ms using pnpm v12.8.1
- `pnpm --filter @openlang/desktop build` (apps/desktop/dist)
$ vite build
vite v8.3.3 building client environment for production...
transforming...
✓ 76 modules transformed.
rendering chunks...
computing gzip size...
dist/index.html                   0.46 kB │ gzip:   0.29 kB
dist/assets/index-M2SQRimY.css   42.02 kB │ gzip:   8.90 kB
dist/assets/event-D0efPnRV.js     1.03 kB │ gzip:   0.54 kB
dist/assets/index-D_idnZE3.js   478.73 kB │ gzip: 140.34 kB

✓ built in 174ms
- `cargo build --bin lts-serve --features serve` (CARGO_TARGET_DIR=/home/hunter/.local/state/lts-capture-tripwire/cargo-target)
   Compiling lts-desktop v0.4.3-alpha.1 (/home/hunter/.local/state/lts-capture-tripwire/worktree/apps/desktop/src-tauri)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 6.20s

## harnesses (each in its own OUT_DIR, sequential: they share the 17900-17959 port window)

- env per harness: `LTS_DATA_DIR=/home/hunter/.local/state/lts-capture-tripwire/isolated-data` (harnesses override with their own mkdtemp), `SERVE_BIN=/home/hunter/.local/state/lts-capture-tripwire/cargo-target/debug/lts-serve`, `SERVE_DIST=/home/hunter/.local/state/lts-capture-tripwire/worktree/apps/desktop/dist`, `OUT_DIR=/home/hunter/.local/state/lts-capture-tripwire/runs/2026-12-16_002907/<harness>`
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
  PASS NODE TAP: release springs the ring back to full size — {"releasedScale":1.00314,"transform":"matrix(1.00314, 0, 0, 1.00314, 29, 0)"}
  PASS SECTION EXPAND: the opened band's nodes are mid-entrance right after the tap — {"mounted":true,"firstNodeAnim":"path-node-in","firstNodeOpacityMid":"0.591028"}
  PASS SECTION COLLAPSE: the list animates out (exit keyframe plays while still mounted) — {"mounted":true,"cls":"path-nodes path-nodes--closing","anim":"path-nodes-close","dur":"0.18s"}
  PASS SECTION COLLAPSE: the list unmounts after the exit plays (no stuck ghosts) — {"stillMounted":false}
  PASS REDUCED MOTION: arc fill transition collapses to ~0 — {"arcDur":"1e-05s"}
  PASS REDUCED MOTION: the pulse stops breathing (one iteration, ~0 duration) — {"haloDur":"1e-05s","haloIter":"1"}
  PASS REDUCED MOTION: the entrance cascade collapses to ~0 (content simply appears) — {"nodeDur":"1e-05s"}
```

- exit `0`, checks `17` (PASS `17` / FAIL `0`), floor `17` → **PASS**
- artifacts: `/home/hunter/.local/state/lts-capture-tripwire/runs/2026-12-16_002907/path-motion-capture` (result.json + PNGs), console log `/home/hunter/.local/state/lts-capture-tripwire/runs/2026-12-16_002907/path-motion-capture.log`

### scripts/path-visual-capture.mjs

```
  PASS a fully-drilled letter unit is DONE on the API — {"done":["ru.unit.on-ramp.cyrillic-a-o-m-t"]}
  PASS a three-of-four unit is IN PROGRESS with an honest partial fill — [{"unit":"ru.unit.on-ramp.cyrillic-k-e-n-s","refs_done":3,"refs_total":4},{"unit":"ru.unit.on-ramp.cyrillic-stress-review","refs_done":7,"refs_total":36}]
  PASS the pin sits on a unit the learner started (never past real progress) — [{"unit":"ru.unit.on-ramp.cyrillic-k-e-n-s","in_progress":true,"refs_done":3,"refs_total":4},{"unit":"ru.unit.on-ramp.cyrillic-r-v-u-kh","in_progress":false,"refs_done":0,"refs_total":4},{"unit":"ru.unit.on-ramp.cyrillic-b-p-d-g","in_progress":false,"refs_done":0,"refs_total":7},{"unit":"ru.unit.on-ramp.cyrillic-stress-review","in_progress":true,"refs_done":7,"refs_total":36}]
  PASS units ahead of the visited pair stay locked — {"lockedSample":["ru.unit.on-ramp.greetings-01","ru.unit.on-ramp.greetings-02"]}
  PASS the pinned section counts at least one proven-done unit (no 0-done-past-a-pin) — {"pinBand":"on-ramp","bandDone":1}
  PASS home reached a stable pack-loaded state before measurement (no load flicker) — {"healthyStreak":3}
  PASS every open-section node renders a ring — {"ringCount":12}
  PASS the track WINDS: ring centers sway across the column (flat list would be 0) — {"xSpreadPx":58}
  PASS some current node's ring is FILLED to an honest fraction (never empty past real work) — {"currentFills":["0.75","0.00","0.00","0.19"]}
  PASS started-but-unproven work is visible (in-progress node or a filled pin ring) — {"inProgressCount":0,"inProgressLabel":null}
  PASS locked nodes carry a drawn lock glyph — {"lockedWithGlyph":2}
  PASS the open section is a banner with a friendly name and CEFR subtitle — "Getting started / Pre-A1"
  PASS the section counter counts PROVEN-DONE only (matches the API's done nodes) — {"domCounter":"","apiBandDone":1,"bandUnitsApi":21,"bandRowsRendered":12,"tailPresent":true,"tailStatedHidden":"9","tailText":"+ 9 later units in Getting started"}
  PASS no ring box overlaps any node label at 390px (measured rects at every rendered node) — {"ringCount":12,"labelCount":14,"overlapCount":0,"sample":[]}
  PASS the ring column contains the whole sway wave: ≥1px ring→label clearance on every node — {"minClearancePx":3}
  PASS at most ONE 'You are here' caption renders even when several units are current — {"domPins":1,"pinUnits":["ru.unit.on-ramp.cyrillic-k-e-n-s"],"apiCurrent":["ru.unit.on-ramp.cyrillic-k-e-n-s","ru.unit.on-ramp.cyrillic-r-v-u-kh","ru.unit.on-ramp.cyrillic-b-p-d-g","ru.unit.on-ramp.cyrillic-stress-review"]}
  PASS the single caption really renders when the API marks a unit current — {"domPins":1,"apiCurrentCount":4}
  PASS every dashed stub points AT its neighbour ring (no stray branches off checkmarks) — {"stubCount":22,"worstDeg":0,"offenders":[]}
```

- exit `0`, checks `18` (PASS `18` / FAIL `0`), floor `17` → **PASS**
- artifacts: `/home/hunter/.local/state/lts-capture-tripwire/runs/2026-12-16_002907/path-visual-capture` (result.json + PNGs), console log `/home/hunter/.local/state/lts-capture-tripwire/runs/2026-12-16_002907/path-visual-capture.log`

### scripts/path-pin-consistency-capture.mjs

```
  PASS the scene seeded: one DONE unit and one honest IN PROGRESS unit — {"done":["ru.unit.on-ramp.cyrillic-a-o-m-t","ru.unit.on-ramp.cyrillic-k-e-n-s"],"inProgress":[{"unit":"ru.unit.on-ramp.cyrillic-stress-review","refs_done":9,"refs_total":36}]}
  PASS the pin rule has an answer for this scene — {"wantPin":"ru.unit.on-ramp.cyrillic-stress-review"}
  PASS home reached a stable pack-loaded state before measurement (no load flicker) — {"healthyStreak":3}
  PASS exactly ONE 'You are here' pin exists on the track — {"pinCount":1,"pinUnit":"ru.unit.on-ramp.cyrillic-stress-review","engineCurrent":["ru.unit.on-ramp.cyrillic-r-v-u-kh","ru.unit.on-ramp.cyrillic-b-p-d-g","ru.unit.on-ramp.cyrillic-stress-review"]}
  PASS the pin marks WHERE THE LEARNER IS — the rule's unit, not the plan's suggestion — {"domPin":"ru.unit.on-ramp.cyrillic-stress-review","ruleExpected":"ru.unit.on-ramp.cyrillic-stress-review","engineCurrent":["ru.unit.on-ramp.cyrillic-r-v-u-kh","ru.unit.on-ramp.cyrillic-b-p-d-g","ru.unit.on-ramp.cyrillic-stress-review"]}
  PASS the next-up affordance matches the rule: chip iff the offer names ANOTHER unit than the pin — {"chipPresent":true,"chipExpected":true,"offerUnit":"ru.unit.on-ramp.cyrillic-r-v-u-kh","pinUnit":"ru.unit.on-ramp.cyrillic-stress-review","chipText":"Next up: Printed Cyrillic: Р р, В в, У у, Х х · ~3 min"}
  PASS the next-up chip lives in the header strip, ABOVE the track — {"chipAboveTrack":true}
  PASS the chip never doubles as a track pin — {"pinUnit":"ru.unit.on-ramp.cyrillic-stress-review","offerUnit":"ru.unit.on-ramp.cyrillic-r-v-u-kh"}
  PASS the load scroll lands a little BEFORE the pin: pin in view, not glued to the top — {"pinTop":393,"pinInView":true}
  PASS context above the pin stays visible after the load scroll — {"nodesAbovePin":9,"visibleAbove":6,"aboveDone":2}
```

- exit `0`, checks `10` (PASS `10` / FAIL `0`), floor `10` → **PASS**
- artifacts: `/home/hunter/.local/state/lts-capture-tripwire/runs/2026-12-16_002907/path-pin-consistency-capture` (result.json + PNGs), console log `/home/hunter/.local/state/lts-capture-tripwire/runs/2026-12-16_002907/path-pin-consistency-capture.log`

| harness | exit | PASS | FAIL | checks | min | verdict |
| --- | --- | --- | --- | --- | --- | --- |
| scripts/path-motion-capture.mjs | 0 | 17 | 0 | 17 | 17 | PASS |
| scripts/path-visual-capture.mjs | 0 | 18 | 0 | 18 | 17 | PASS |
| scripts/path-pin-consistency-capture.mjs | 0 | 10 | 0 | 10 | 10 | PASS |

## isolation: after

- `/home/hunter/.local/share/openlang` fingerprint: `d1f54f849bccb80f6a5e15fe3290795859fa7c0073e12a0cc9c789ab1195e655`
- live data dir unmodified: **yes**
- `lts-serve.service` port 17631 after the run: answering (before: answering)
- harnesses ran with `LTS_DATA_DIR=/home/hunter/.local/state/lts-capture-tripwire/isolated-data`, `SERVE_BIN=/home/hunter/.local/state/lts-capture-tripwire/cargo-target/debug/lts-serve`, `SERVE_DIST=/home/hunter/.local/state/lts-capture-tripwire/worktree/apps/desktop/dist`

**TRIPWIRE GREEN** — all 3 capture harnesses passed their own assertions and their check-count floors.

report: `/home/hunter/.local/state/lts-capture-tripwire/runs/2026-12-16_002907/report.md`
