# SPLIT-REACT-SURFACES-001 — React surface split + route view map + slice-hook ladder (review §5)

Board: lts / `t_6c94d62e` (recreated 2026-12-16 from archived `t_4e67bd35` — the
original carried `workspace_kind=scratch`, which would have handed the worker a
temp dir instead of the repo; zero comments on the original). Parent contract:
`state/notes/PROGRAM-REVIEW-2026-12-15.md` §5 + the sequencing note (Wave B).
Precedent discipline: APP-SPLIT-003A..K + SPLIT-RUST-LIBRS-001 — pure moves
with byte-identity proof for phase 1. The ladder's END-STATE is CHANGED per the
review: modules stop being `run*(deps)` pass-throughs and become slice hooks
that OWN their state.

## Goal

home.tsx measures 2,026 lines and holds 3 concepts (session+plan core, unit
path view, goal map). App.tsx measures 3,297 lines with 173 useState, a route
ternary at ~2521-3060, and 16 `*Deps` interfaces totaling 314 fields. Ladder:
phase 1 = pure split (001A, this run), phase 2 = route view map (001-B),
phase 3 = slice hooks (001-C).

## Measured baseline (base `384051c4`) — corrections to the card premises

Where the card premise and measurement disagree, the measurement wins; the
correction is recorded here (SPLIT-RUST-LIBRS-001 precedent):

| card/review claim | measured at base | disposition |
| --- | --- | --- |
| home.tsx 2,026 lines, 3 concepts | 2,026 lines ✓ | accurate |
| PathView 1244-1866 | PathView is 1244-1860; GoalMap's doc comment occupies 1862-1866 | carve ranges adjusted |
| App.tsx ternary 2685-3477 | route ternary now ~2521-3060 (file is 3,297 lines; `route === "hub"` starts 2521, last route branch `settings` at 2960, then practiceTarget/sessionBridge/practiceTarget/fallback arms to ~3060) | 001-B re-measures at its base |
| AudioNotice ×3, recordOn(route) ×7 copy-pastes | BOTH names return ZERO hits | the shared blocks exist but under different names/shapes (`Notice`×6 + `notice`×5 tokens in the ternary region); 001-B identifies them by measurement, never by the stale names |
| capture Deps 54 fields | CaptureWiringDeps = 46 fields | corrected |
| 11 `*Deps` interfaces / ~257 fields | 16 interfaces / 314 fields (per-interface: CaptureWiringDeps 46, OnboardingWiringDeps 38, MineWiringDeps 31, PracticeWiringDeps 27, ProgressWritingWiringDeps 27, SettingsAudioWiringDeps 24, PackWiringDeps 18, HomeWiringDeps 17, PlacementWiringDeps 16, KanjiWiringDeps 14, SettingsPrimeDeps 14, StoryWiringDeps 14, HistoryPopDeps 11, ScenarioWiringDeps 10, MinePreviewProbeDeps 3, ExplainDeps 4) | corrected |
| settings.tsx 690-line component | 1,152 lines | grown; 001-C re-measures |
| App.tsx 173 useState | 173 ✓ | accurate |
| free-writing 9 half-coupled useStates | FreeWritingPanel is presentational; the slice lives as App-level fw* state (fwPrompt/fwText/fwSubmitting/fwPromptError/fwOffset/fwResult/fwJournal/fwCheckError/fwJournalError/fwMeters…) | 001-C re-measures the exact set at its base |

## Phase 1 (001A — this run): home.tsx split

Carve ranges (base line numbers, boundary-verified against the file):

- `path-view.tsx` = 926-1860 (UnitPathNode doc comment through PathView's
  closing brace — one contiguous block: UnitPathNode/NextOffer/offerLabel/
  pathSections/pathOrderRank/PATH_FUTURE_WINDOW/pathTailCutoff/pathNodeState/
  PATH_KIND_NAMES/PathGlyph/PATH_SWAY_AMP_PX/PATH_ROW_PITCH_PX/pathSway/
  pathTypedLetterGlyph/PathLockGlyph/CapstoneResult/PathView).
- `goal-map.tsx` = 812-924 (GoalDimension/GoalPrereq/GoalCard/STATE_LABELS/
  BAND_HEADERS/bandHeader) + 1862-2026 (GoalMap doc comment through
  GoalBandList at EOF).
- home.tsx keeps 1-810 (doc + edited import block + session/plan core:
  PlannedItem…ProgressView) and re-exports the moved surface.

Measured coupling (drives the import headers — measurement, not recall):

- `pathSections` reads `BAND_HEADERS` (base L1009); `PathView` reads
  `bandHeader` (L1450, L1533) → path-view.tsx imports
  `{ BAND_HEADERS, bandHeader } from "./goal-map"`. Both consts were PRIVATE
  in home.tsx; `BAND_HEADERS` and `STATE_LABELS` (also read by kept-core
  ProgressView, L797) gain the `export` keyword in goal-map.tsx — the ONLY two
  byte-identity deviations allowed in the carve.
- `GoalBandList` reads `modalityLabel` (×2) → goal-map.tsx imports
  `{ modalityLabel } from "./home"`. CIRCULAR home ↔ goal-map, but
  evaluation-safe: modalityLabel is a hoisted function declaration, and
  neither module calls across the cycle at top level (verified: goal-map's
  top level is declarations only).
- `GoalBandList` reads `DimProgress` → goal-map.tsx imports `./dim-progress`.
- PathView is the SOLE consumer of the react hooks in home.tsx (useEffect×6 /
  useRef×2 / useState×6 / CSSProperties×1 — kept core measures ZERO) →
  home.tsx drops its react import line entirely; `PackText`/`EmptyState`
  imports stay (8/3 kept-core uses).
- Kept core references to moved symbols: `bandHeader` (L329), `STATE_LABELS`
  (L797), `GoalCard` type (L694 CanDoSummary), `UnitPathNode`/`CapstoneResult`/
  `NextOffer` types + `offerLabel`/`PathView` (HomeProps/Home) → home.tsx
  imports `{ bandHeader, STATE_LABELS, type GoalCard } from "./goal-map"` and
  `{ offerLabel, PathView, type CapstoneResult, type NextOffer,
  type UnitPathNode } from "./path-view"`.

Re-export surface (`verbatimModuleSyntax: true` — interfaces go through
`export type {}`): every symbol previously exported from home.tsx stays
importable from `./home`. Measured external importers of moved symbols:
UnitPathNode (8 files), GoalCard (5), NextOffer (3), CapstoneResult (2),
GoalMap (2), PathView (2), bandHeader (2), PATH_FUTURE_WINDOW / pathNodeState /
pathSections / pathTailCutoff / pathTypedLetterGlyph (1 each). Previously
exported but externally unused symbols are re-exported anyway for exact
surface preservation: GoalDimension, GoalPrereq, offerLabel, PATH_KIND_NAMES,
PATH_SWAY_AMP_PX, PATH_ROW_PITCH_PX, pathSway. Private symbols (pathOrderRank,
PathGlyph, PathLockGlyph, GoalBandList) were never part of home's external
surface and are NOT re-exported; STATE_LABELS/BAND_HEADERS are exported from
goal-map.tsx for sibling-module + kept-core consumption only.

Proof (`state/evidence/SPLIT-REACT-SURFACES-001/verify_pure_move.py
<base-sha>`, exit 0 = proven):

1. per-cluster byte-identity: base home.tsx 812-924 + 1862-2026 vs goal-map.tsx
   body, and 926-1860 vs path-view.tsx body — allowed deviations ONLY the two
   `export ` keyword additions; module header + import blocks excluded;
2. removal exactness: every deleted byte range in home.tsx is one of the carved
   clusters plus their separator blank lines (811, 925, 1861) or the edited
   import lines (10, 12); nothing else deleted;
3. kept core 14-810 byte-identical; doc comment 1-8 byte-identical;
4. re-export surface: every symbol in the base home.tsx export list is still
   exported from head home.tsx (value vs type kind preserved).

## Phase 2 (001-B): route view map — recipe

FIRST extract the shared blocks by MEASUREMENT (the card's AudioNotice/
recordOn names are stale — zero hits; locate the actual copy-pasted notice/
record shapes inside the ternary region and fold them into capture-wiring or a
shared wrapper module), THEN the route ternary (~2521-3060 at base) becomes a
route→component map or switch with per-route wrapper modules. Not a pure move:
per-route wrappers may restructure props, but rendered output stays pinned —
a11y.test.tsx + session-chrome.test.tsx + the full vitest suite are the safety
net. Re-measure the ternary bounds and the shared-block shapes at the worker's
own base.

## Phase 2 (001-B) run log — base `e0e5c633` (board t_3b6624fa, run 660)

### Measured baseline at e0e5c633 (re-measured; supersedes the card line refs)

- App.tsx: 3,297 lines. Route ternary region: 2521 (`{route === "hub" ? (`)
  through 3269 (closing `      )}`). 14 route arms in ternary order: hub 2521,
  pronunciation 2529, dictation 2564, free-speaking 2591, free-writing 2613,
  shadowing 2627, reading 2652, words 2676, placement 2722, kanji 2775,
  progress 2842, writing 2891, scenarios 2943, settings 2960. State arms:
  `practiceTarget && practiceTask` 3049, `sessionBridge` 3197,
  `practiceTarget` 3221, fallback `<Home>` 3237-3268.
- route union (App.tsx 276-291): 15 values; the ternary arms 13 — `"practice"`
  has NO route arm and falls through to the state arms (the nav's Today tab).
- Shared blocks MEASURED inside the region (the card's placeholder names had
  zero hits; these are the real copy-pasted shapes):

| shape | count | sites (absolute lines) |
| --- | --- | --- |
| `{audioMsg && <p role="status" className="notice">{audioMsg}</p>}` | 3 | 2531-2535 pronunciation, 2566-2570 dictation, 2593-2597 free-speaking |
| `onRecord={() => { captureRouteRef.current = R; recordAttempt(); }}` | 4 | 2546-2549 pronunciation, 2579-2582 dictation, 2604-2607 free-speaking, 3165-3168 practice-speaking |
| capture prop bundle `recording`/`hasAttempt`/`onRecord`/`onStop`/`onPlayAttempt` | 4 full-bundle sites | the 3 panels above + the practice arm 3163-3173 |
| nav Practice-tab 11-term `route === … \|\| …` chain | 1 | 2452-2466 |

  NOT folded (measured different shapes, no duplication): shadowing passes
  `audioMsg`/`recording`/`attemptUrl`/`playTime`/`playing` as panel PROPS
  (the panel renders its own notice), its `onRecord={recordAttempt}` is bare
  (no captureRouteRef stamp — stamping it would change stopAndCheck's
  analyzer routing), and its onPlayAttempt is an if-form. The 4 single-route
  nav aria-current checks (practice/words/progress/settings) are distinct
  buttons, not a copy-paste. `tab: route === "practice" ? "" : route` (2245)
  is a one-line label mapping, not a block.

### Design decisions (worker, recorded per decision-ownership)

1. **Record closures fold into capture-wiring.ts** (the card's first-choice
   home): `useCaptureWiring` gains `recordOn(route)` — a closure factory that
   stamps `captureRouteRef.current` then calls `recordAttempt()` — and
   `captureAttemptProps(route)` returning the full 5-prop bundle
   (`recording`, `hasAttempt`, `onRecord`, `onStop`, `onPlayAttempt`). The
   route stamp moves inside the module that OWNS the ref. The 4 sites spread
   `{...captureAttemptProps("<route>")}`. Allowed deviation: the 3 panels'
   ternary-form `onPlayAttempt` normalizes to the practice arm's if-form
   (semantically identical — React ignores handler return values).
2. **Notice block + nav route set fold into a new shared wrapper module**
   `app/route-chrome.tsx`: `AudioNotice({ message })` renders the pinned
   `role="status" className="notice"` paragraph (null when no message — the
   `audioMsg &&` guard becomes an internal falsy check, same output), and
   `PRACTICE_MODE_ROUTES` (the 11-route Set behind the Practice nav tab).
3. **Ternary → `renderRoute()` switch** (the card's "or switch" branch): a
   `function renderRoute()` declared inside App before the JSX return,
   `switch (route)` for the 14 route arms (arm bodies moved VERBATIM), then
   the 4 state arms as sequential `if` returns preserving ternary order —
   route arms keep precedence over the state arms exactly as the ternary
   ordered them, so rendered output is pinned by a11y/session-chrome tests +
   journeys. Call site: `{renderRoute()}`.
   **Per-route wrapper modules deferred, deliberately:** each arm reads 5-50
   App-local bindings; wrapper modules this run would mean 14 new Deps
   interfaces — the exact pass-through proliferation review §5 complains
   about. 001-C's slice hooks (which OWN state) are the right home for
   per-route module boundaries; building throwaway prop plumbing now would
   be re-worked there. The switch removes the nested-ternary structure the
   review targeted; the 45-min budget governs the rest.
4. `captureRouteRef` leaves App's destructure once all 4 stamps ride
   recordOn (the hook keeps returning it — the wiring module's own surface).

## Phase 3 (001-C): slice-hook ladder — recipe

One surface per slice, NOT byte-identical, guarded by the full vitest suite
(57 test files) + journeys (31 journey files). Order per the card:
useFreeWritingSlice first (the App-level fw* state set), then capture-wiring
absorbs its own attemptUrl/recording/clipPlaying, then onboarding, then
settings. Target: every `*Deps` interface under ~10 fields (measured today:
CaptureWiringDeps 46, OnboardingWiringDeps 38, MineWiringDeps 31…); the ~55
pass-through wrapper fns and the 10 per-render deps literals disappear with
their surfaces. 001-C DEPENDS ON 001-B (both touch App.tsx + capture-wiring.ts
— wave-grouping sequential rule: same file set, never parallel).

## Phase 3 (001-C) run log — base `b7b177a4` (board t_c32d4ce1, run 661)

### Measured baseline at b7b177a4 (re-measured; supersedes the card line refs)

- App.tsx: 3,296 lines, 173 useState (001-B net -1). fw* set = exactly the
  10 useStates at L379-390 (fwPrompt/fwPromptError/fwOffset/fwText/fwResult/
  fwSubmitting/fwJournal/fwCheckError/fwJournalError/fwMeters) — the card's
  list is accurate, no hidden eleventh.
- `*Deps` field counts under the contract's ORIGINAL convention = top-level
  interface fields only (nested object-typed fields — e.g. CaptureWiringDeps'
  `pronDemo` 8 — are not counted; a raw regex over-counts them, which is how
  the card's "54" arose). At this base: 16 interfaces / 315 top-level fields
  (parent base 314 + 001-B's `recording`). Per interface: CaptureWiringDeps
  **47** (card premise 54 stale; the note's 46 superseded by 001-B),
  OnboardingWiringDeps 38, MineWiringDeps 31, PracticeWiringDeps 27,
  ProgressWritingWiringDeps 27, SettingsAudioWiringDeps 24, PackWiringDeps
  18, HomeWiringDeps 17, PlacementWiringDeps 16, KanjiWiringDeps 14,
  SettingsPrimeDeps 14, StoryWiringDeps 14, HistoryPopDeps 11,
  ScenarioWiringDeps 10, ExplainDeps 4, MinePreviewProbeDeps 3.
- settings.tsx: 1,152 lines (card's re-measure confirmed).
- fw wiring coupling (measured, drives slice 1): the fw* setters ride into
  `useCaptureWiring`'s deps literal (App L2150-2185: 4 reads + 9 writes = 13
  fields); `setFwMeters` additionally rides `progressWritingWiringDeps`
  (App L951). FreeWritingPanel props App L2506-2518; WritingMetersStrip
  App L2788; `void openFreeWriting()` App L1702. The 6 free-writing function
  bodies live at capture-wiring L430-523 (WRITE-PRACTICE-001 comment
  included) and ALL call `detectInvoke()` LOCALLY — the slice's external
  deps reduce to profileId/selectedPack/setRoute. NAME TRAP (measured):
  `newFreePrompt`/`fetchFreePrompt` are FREE-SPEAKING's next-prompt pair
  (read freeOffset/freePrompt) — they stay in capture-wiring; only the
  writing functions move.

### Slice 1 design decisions (worker, recorded per decision-ownership)

1. New module `apps/desktop/src/app/free-writing-slice.ts` exporting
   `useFreeWritingSlice(deps: FreeWritingSliceDeps)`. Deps = 3 fields
   (profileId, selectedPack, setRoute typed as capture-wiring's existing
   setRoute dep). The slice OWNS the 10 fw* useStates (moved verbatim from
   App L379-390) — the end-state change: the module is no longer a run*(deps)
   pass-through, it owns its state.
2. Moved VERBATIM (bodies byte-identical, not restructured):
   openFreeWriting, newWritingPrompt, fetchWritingPrompt, fetchWritingJournal,
   fetchWritingMeters, submitFreeWriting (capture-wiring L436-523 incl. the
   WRITE-PRACTICE-001 doc comment). capture-wiring keeps its free-speaking
   pair (trap above) and drops: the 13 fw deps fields (47→34 top-level),
   the 13 destructure lines, the 6 functions, the 3 return-object names
   (openFreeWriting/newWritingPrompt/submitFreeWriting), and the four
   ../free-writing type imports (measured zero remaining uses there).
3. Slice return surface (measured minimal): the 9 state reads App still
   renders (fwPrompt/fwPromptError/fwText/fwResult/fwSubmitting/fwCheckError/
   fwJournal/fwJournalError/fwMeters) + setFwText (panel onChange L2510) +
   setFwMeters (progressWritingWiringDeps L951 — the literal line survives
   textually, now fed by the slice) + the 3 public fns. fwOffset + the other
   7 setters stay INTERNAL (measured: no reader outside the moved code).
4. Hook placement = immediately after the `inv` useMemo (App L942 region),
   BEFORE progressWritingWiringDeps (L947) — the 003C TDZ rule: that bundle
   reads the slice's setFwMeters, so the slice must be constructed first;
   the slice's own deps (setRoute L277, selectedPack L306, profileId L320)
   are in scope well before. Call sites of the moved fns are event handlers
   / panel props only (L1702, L2511-2512) — no boot effect reads them.
5. App.tsx edits: 10 useStates deleted; slice destructure added at (4);
   useCaptureWiring destructure loses the 3 fn names (newFreePrompt stays);
   deps literal loses the 13 fw lines; import for ./app/free-writing-slice
   added. FreeWritingPanel props, WritingMetersStrip, L1702 unchanged (same
   names in App scope). Rendered output pinned by the full suite + the
   free-writing journey (measured: drives the live DOM, no useCaptureWiring
   mocks; free-writing.test.tsx carries no wiring-shape pins — nothing to
   re-pin).
6. NOT byte-identical (card-classified phase 3): function bodies move
   verbatim but the module boundary is new; safety net = full vitest (88
   files) + journeys (31) + tsc + eslint + prettier.

### Slice 2 recipe (capture absorbs attemptUrl/recording/clipPlaying) — measured at b7b177a4

- Move the 3 useStates (App L391 recording, L392 attemptUrl, L404 clipPlaying)
  + the revokeObjectURL cleanup effect (L405-411, R14 comment) INTO
  capture-wiring.ts; it already writes all 3 via deps (setClipPlaying in
  playBlobUrl's settle, setRecording in recordAttempt/stopAndCheck + the
  cancel effect L745, setAttemptUrl in the record path) and reads
  recording/attemptUrl in the analyzer paths.
- Deps lost: recording, attemptUrl, setClipPlaying, setRecording,
  setAttemptUrl (5 fields; 34→29 top-level). Return surface gains the 3
  reads; App destructures them from useCaptureWiring (call site L2137
  precedes every JSX read at L2527-2537 + L3035).
- CAUTION (measured): the revoke effect must ride WITH the state (moved
  state without its cleanup effect leaks object URLs); keep the R14 comment.
  setClipPlaying is also written via playBlobUrl's settle() — internal after
  the move.

### Slices 3-4 recipe (onboarding 38, settings 24+14)

Same shape as slice 1, in the card's order: the wiring module's Deps shrink
to genuine cross-slice inputs (inv/profileId/route/setters the surface does
not own), the surface's useState set moves into the module, and the App-side
deps literal + hoisted wrapper fns disappear with it. Re-measure each
surface's coupling at the worker's own base before carving — the card's
field counts have already drifted twice (CaptureWiringDeps 54→46→47).

### Slice 1 + 2 run record (run 661, 2026-12-17)

Shipped: open `76ac175d`, code 1 `e30882ef` (slice 1), code 2 `61398a2d`
(slice 2). Both carves ran through mechanical scripts with boundary
assertions; moved bodies verbatim (slice 1: App L376-390 + cw L430-523;
slice 2: the 3 capture useStates + R14 effect + F-07 comment — comments
travel with their state). Trajectory (measured): CaptureWiringDeps 47
→ 34 → 29 top-level fields; App.tsx 3,296 → 3,269 lines;
useState 173 → 160; free-writing-slice.ts 160 lines. Gates at each
code commit's tree state (no pipes): full vitest 88 files/756 tests green
BOTH times (base totals — zero regressions); tsc --noEmit exit 0 — slice 1
proven live by negative control (probe TS2322 → exit 1, clean → 0);
eslint --max-warnings 0 + prettier green on touched files. Script-bug
record: the slice-1 App pass had a back-jump (`i=9` instead of `i=49`) that
hung the kernel at the 300s cap — post-kill tree verification showed the
slice module written + cw rewritten + App untouched (no half-edited file);
the App pass re-ran clean.

Remaining: slice 3 (onboarding — OnboardingWiringDeps 38) + slice 4
(settings — SettingsAudioWiringDeps 24 + SettingsPrimeDeps 14).

## RESUME POINT (run 2 frozen contract)

> CONSUMED 2026-12-17 by runs 662-663: slice 3 = 663105db, slice 4 =
> d00f3967 (settings audio family); see Close record (001-C) at the file end.

1. `git log --oneline -5 && git status --short` — this card's WIP is
   COMMITTED (open 76ac175d, code e30882ef + 61398a2d); a dirty tree here
   belongs to another lane — comment, never touch it.
2. Slice 3: re-measure onboarding-wiring.ts (539 lines at b7b177a4) +
   OnboardingWiringDeps (38 top-level fields) + the App onboarding deps
   literal; move the onboarding useState set + handler bodies into a slice
   hook per the slice-1 shape (deps shrink to cross-slice inputs; TDZ rule:
   build the hook before any bundle/effect that reads its returns).
3. Slice 4: same for settings — settings.tsx (1,152 lines at b7b177a4),
   settings-audio-wiring.ts (24 fields) + settings-wiring.tsx
   SettingsPrimeDeps (14 fields).
4. Gates per slice (FE lane tier): tsc --noEmit + full vitest + prettier +
   eslint --max-warnings 0 on touched files. Evidence: APPEND sections to
   slice-c.log + gates.log (immutable records — never truncate).
5. Close: ledger close commit + task-state flip (the SPLIT-REACT-SURFACES-001
   entry is still the 001A record) + KANBAN row; planner pairs
   REVIEW-SPLIT-REACT-SURFACES-001-C per the two-axis pattern.

## Hard rules (every phase)

- Phase 1: pure moves + re-exports only; NO behavior change, NO signature
  changes; byte-identity proof per slice.
- Shared tree: stage explicit paths only; NEVER `git add -A`; first action of
  every run `git log --oneline -5 && git status --short`.
- Gates per slice (FE lane tier): `npx tsc --noEmit` + `npx vitest run` (full)
  + prettier + eslint green on the touched files (apps/desktop).
- Evidence: `state/evidence/SPLIT-REACT-SURFACES-001/slice-<letter>.log` +
  `gates.log` + the committed proof runner.
- Review pairing: every code-changing close gets one `REVIEW-<CARD>` two-axis
  card (planner step 4b) — axis (a) spec, axis (b) standards.

## Gates (001A)

1. `npx tsc --noEmit` (apps/desktop)
2. `npx vitest run` (apps/desktop) — full suite: 57 test files + 31 journeys
3. `npx prettier --check` on the touched files
4. `npx eslint` on the touched files
5. `python3 state/evidence/SPLIT-REACT-SURFACES-001/verify_pure_move.py <base-sha>` → exit 0
6. `python3 tools/validate_handoff.py --require-explicit-ledger-records` → exit 0

## Close record (001-B — 2026-12-17, board t_3b6624fa, run 660)

Shipped: open `1cb96c1d`, code `c1a28742`. Shared blocks extracted BY
MEASUREMENT (notice block ×3 + record closures ×4 + capture prop bundle ×4
sites + nav 11-term route chain ×1) into capture-wiring.ts (`CaptureRoute` /
`recordOn` / `captureAttemptProps`; deps +1 read field `recording`) + new
`app/route-chrome.tsx` (`AudioNotice` / `PRACTICE_MODE_ROUTES`). Route ternary
(2521-3269 at base: 14 route arms + 4 state arms) → `renderRoute()` switch —
bodies moved verbatim by the mechanical runner, ternary order preserved, call
site at the same DOM position. Per-route wrapper modules deliberately deferred
to 001-C (rationale in the phase-2 run log above). NOT a pure move (card-
classified): rendered output stays pinned — vitest 88 files / 756 tests green
(base totals, zero regressions), tsc --noEmit + eslint --max-warnings 0 +
prettier green at the final tree state (re-measured without pipes). Evidence:
`state/evidence/SPLIT-REACT-SURFACES-001/slice-b.log` + `gates.log`.
Corrections recorded in-run: route-arm count is 14 (hub + 13 separators), not
13 as first drafted; the transform emitter's off-by-one (each arm body
swallowed the next separator) was caught by tsc at emission and repaired with
an asserted 17-line drop (slice-b.log).

Ladder continues: 001-C (slice hooks — board `t_c32d4ce1`, depends on this
card; same App.tsx/capture-wiring file set). Planner pairs
REVIEW-SPLIT-REACT-SURFACES-001-B per the two-axis pattern.

## Resume recipe (if a run dies mid-carve)

1. `git status --short` — home.tsx/path-view.tsx/goal-map.tsx WIP is THIS
   card's carve: finish → gate → commit it; never revert it blind.
2. The carve + proof scripts live in `state/evidence/SPLIT-REACT-SURFACES-001/`.
3. Base sha for the proof = the commit before the code commit
   (`git log --oneline -5`).

## Close record (001A — 2026-12-17, board t_6c94d62e, run 659)

Shipped and closed as a proven pure move: open `8e0f4201`, code `2d6655d5`.
home.tsx 2,026 → 841 lines; path-view.tsx 945 (base 926-1860) + goal-map.tsx
290 (base 812-924 + 1862-2026) carved by the committed carve script with 19
boundary assertions; home.tsx re-exports preserve all 42 previous exports
with kinds (verbatimModuleSyntax: interfaces via `export type`).

Proof: `verify_pure_move.py 8e0f4201` → 9/9 checks PASS, exit 0 — cluster
bodies byte-identical modulo the two sanctioned `export` keywords, doc lines
1-8 + core 14-810 byte-identical, import removals exact, 25 declaration
removal checks, export surface complete. NEGATIVE CONTROL recorded: one-byte
corruption (pathSway → pathSwayX) → proof exit 1; deterministic re-carve →
green (the proof can fail).

Test-tree sweep (the moved-surface pin class): exactly one text-scan pin
(progress-feel.test.tsx DimProgress) went red on the first full run
(1 failed / 755 passed); re-pinned to goal-map.tsx in the same commit,
invariant unchanged, superseded pin documented in the test comment,
negative pins kept and strengthened → 756/756.

Gates (re-run at the final tree state): tsc --noEmit exit 0; vitest run
88 files / 756 tests; prettier --check clean; eslint clean. Evidence:
`state/evidence/SPLIT-REACT-SURFACES-001/` (carve_slice_a.py,
verify_pure_move.py, slice-a.log, gates.log).

Ladder continues: 001-B (route view map — shared-block extraction by
measurement first; the card's AudioNotice/recordOn names are stale) and
001-C (slice hooks; depends on 001-B — shared App.tsx/capture-wiring file
set, wave-grouping sequential rule). Recipes above. Planner pairs each
close with one REVIEW card per the two-axis pattern.

## Close record (001-C — 2026-12-17, board t_c32d4ce1, runs 661-663)

Shipped: open 76ac175d; code e30882ef + 61398a2d (slices 1-2, run 661),
663105db (slice 3, run 662), d00f3967 (slice 4, run 663). The
card's four-surface order delivered — every surface's module now OWNS
its state (the end-state change):

- slice 1: useFreeWritingSlice (app/free-writing-slice.ts, 160 lines)
  owns the 10 fw* useStates + 6 handler bodies; FreeWritingSliceDeps 3.
- slice 2: capture-wiring owns recording/attemptUrl/clipPlaying + the
  R14 revoke effect; CaptureWiringDeps 47 -> 34 -> 29.
- slice 3: useOnboardingSlice (app/onboarding-slice.ts, 546 lines)
  replaces onboarding-wiring.ts (deleted); owns the 10
  speech/mic/profileName useStates + handler bodies; OnboardingWiringDeps
  38 -> OnboardingSliceDeps 26.
- slice 4: useSettingsSlice (app/settings-slice.ts, 324 lines)
  replaces settings-audio-wiring.ts (deleted) + absorbs the App-inline
  pickMicrophoneSetting/saveSetting family; owns the 12 settings/audio
  useStates + 15 handlers; SettingsAudioWiringDeps 24 ->
  SettingsSliceDeps 10.

NOT byte-identical (card-classified phase 3): safety net = the full
suite — vitest 88 files/756 tests green at every code commit (base
totals, zero regressions), tsc --noEmit (slice 1 proven live by
negative control), eslint --max-warnings 0, prettier green at each
commit's tree state. App.tsx 3,296 (b7b177a4) -> 3,065 (d00f3967).

Residual (measured at d00f3967; planner triage, 001-D candidate): the
settings surface's settings-wiring.tsx (239 lines — SettingsPrimeDeps
14 + SettingsWiringDeps extending it) is the boot-prime +
export/restore/delete/switch family, NOT a useStates-move slice: its
interface hierarchy serves five cross-family call sites and its fields
are borrowed setters/handlers the settings slice now returns. The
frozen run-2 recipe listed it under slice 4 ("24+14"); run 663
measured the entanglement and recorded it here instead of carving
under budget pressure. The other surfaces' *Deps (Mine 31, Practice
27, ProgressWriting 27, Pack 18, Home 17, Placement 16, Kanji 14,
Story 14, HistoryPop 11, Scenario 10) are later ladder rungs, outside
this card's four-surface order.

Run hygiene: run 662 died at the iteration cap mid-slice-4 leaving the
settings WIP in the tree (intact — the scratch revert scripts were
never applied); run 663 verified, gated, committed (d00f3967) and
closed. Review pairing: planner pairs REVIEW-SPLIT-REACT-SURFACES-001-C
per the two-axis pattern (step 4b) — the worker context's board CLI is
mutation-blocked ("delegate_task child contexts cannot mutate Kanban
tasks or boards"), so pairing cannot happen from inside the run.
