# APP-SPLIT-001 — split the 5305-line App.tsx (code quality)

Source: 2026-11-25 repo hygiene audit: apps/desktop/src/App.tsx is ~5305 lines (orchestrator + JSX hotspot), the largest file in the web app. Its responsibilities mix: serve-mode probe wiring, onboarding/AppShell wiring, pack state, Today header, navigate/history, settings integration, journey harness wiring, and inline surface-wire decisions.

Scope (code quality, zero behavior change):
- Extract cohesive per-surface helpers/components into focused modules under apps/desktop/src/ (e.g. app/home-wiring, app/serve-probe, app/navigation-wiring, ...), keeping tsc + vitest green and behavioral output identical.
- No feature change, no re-pin of behavior, no gate edits; do not touch a file owned by an in-flight lane (git status before staging).

Acceptance:
- App.tsx is materially smaller (target ≤ ~1500 lines; goal stated against measured line counts before commit).
- tsc clean; full desktop suite green; validate_handoff green.
- Evidence: state/evidence/APP-SPLIT-001/gates.log with before/after LOC + lane gates.

Not in scope: settings.tsx / home.tsx (adjacent, separate candidates if the owner wants another split), any pack changes.

## RUN 1 — HANDOFF / resume recipe (2026-11-25, honest partial)

**What shipped:** the pure module-scope helpers extracted to
`apps/desktop/src/app/primitives.ts` (Invoke, after, detectInvoke,
NO_ACTIVE_PACK, explainPackAbsence, loadSessionPack, activePackNote,
serveDegradedBadge, packRequest, packAttemptRequest, SESSION_BRIDGE_MS,
EMPTY_PLAN, toWav16, toB64, SessionPack type) + `app/placement-coverage.tsx`
(PlacementCoverageNote). App.tsx re-exports the sibling imports tests use.
Gates green: `npx tsc --noEmit` PASS, `npx vitest run` 77 files / 694 tests PASS.
Evidence: state/evidence/APP-SPLIT-001/gates.log.

**What is NOT done (goal unmet):** App.tsx is 5158 lines, NOT <= ~1500.
The residual is a single stateful `App()` component (~5000 lines: ~90 hooks,
~300 closures, ~450 lines of smoke-walkthrough useEffect, large JSX return).
Splitting it safely needs the following recipe (one card, not this one):

1. Budgeted extraction of one surface subtree at a time (e.g. journey/walkthrough
   smoke handshake, then per-surface panels already stubbed in App.tsx):
   pass the slice's state + setters as a props object into a focused component;
   keep App.tsx owning the hooks. Zero behavior change: pure moves.
2. Keep `progressStages`/`walkthroughRan` in App.tsx module scope (the
   headless smoke handshake imports nothing from outside — verified).
3. Re-run `npx tsc --noEmit` + `npx vitest run` after EACH extraction; do not
   stack extractions before a green checkpoint.
4. After each extraction the "app/" module must expose the same named exports
   + types; do not change call-site signatures.
5. Re-pin any test that asserted the OLD module location (grep the test tree
   for `from "./App"` before each move — sibling tests import helpers from
   "./App", hence the re-export shim).

**If the goal can't be met in one 45-min card:** split the work into one card
per surface (walkthrough-handshake, settings wiring, Today header/home wiring,
session/history wiring) rather than expanding this card.

## RUN 2 — serve-probe slice (2026-11-26)

Pure move of the serve-mode probe slice into `apps/desktop/src/app/serve-probe.ts`
as `useServeProbe(inv)` (pairing probe, engine-progress listener,
/api/capabilities report → serveNotice/serveBadge/serveMicNamesAvailable).
App.tsx 4758 -> 4650 lines (5336 -> 4650 total). Gates: tsc clean; vitest 77
files / 694 tests; validate_handoff PASSED. Code 75ba816c.
**Goal (<= ~1500) still NOT met** — residual is one ~4650-line stateful App()
(~90 hooks). Remaining budgeted slices (candidates): session/history wiring,
settings/import wiring, pack/session/claims refresh wiring, home header/Today
wiring. Each: one slice, one green checkpoint (tsc + vitest), commit per slice.
Do NOT stack slices before a green checkpoint; keep App.tsx owning every hook.

## LEDGER — slice shas and App.tsx LOC after each green checkpoint

| slice | module | App.tsx after | code sha |
| --- | --- | --- | --- |
| session/history wiring (APP-SPLIT-003A) | `app/history-wiring.tsx` | **4591** (4650 -> 4591) | 88ce090e |
| settings/import wiring (APP-SPLIT-003B) | `app/settings-wiring.tsx` | **4509** (4594 -> 4509; wc -l at the 003A base read 4594) | bc0307cb |
| pack/session/claims refresh wiring (APP-SPLIT-003C) | `app/pack-wiring.ts` | **4448** (4509 -> 4448) | 96a3cc1c |
| home header/Today wiring (APP-SPLIT-003D) | `app/home-wiring.ts` | **4259** (4448 -> 4259) | ba713af4 |
| practice wiring (APP-SPLIT-003E) | `app/practice-wiring.ts` | **4210** (4314 -> 4210; wc -l at the 003E base read 4314 — G4-EXPLAIN-001 grew App.tsx 4259 -> 4314 after 003D) | faa66d00 |
| audio capture & scoring wiring (APP-SPLIT-003F) | `app/capture-wiring.ts` | **4020** (4526 -> 4020; wc -l at the 003F base read 4526 — product lanes grew App.tsx 4210 -> 4529 after 003E, ARCH-HOTSPOT 0150f827 brought it to 4526) | 28aa93a9 |
| Mine / error-review wiring (APP-SPLIT-003G) | `app/mine-wiring.ts` | **3896** (4021 -> 3896) | 15f925c2 |
| onboarding/profile/speech-model wiring (APP-SPLIT-003H) | `app/onboarding-wiring.ts` | **3659** (3902 -> 3659) | 2cbb3dad |
| scenario session wiring (APP-SPLIT-003I) | `app/scenario-wiring.ts` | **3592** (3658 -> 3592; the 003I close recorded this table row's data in its own notes/KANBAN ledger but skipped this table — backfilled by the 003J close) | 9a46faf7 |
| story/reader wiring (APP-SPLIT-003J) | `app/story-wiring.ts` | **3521** (3592 -> 3521; App.tsx byte-unchanged from the 003I code commit to the 003J base 9da48d8d) | 4f516103 |
| settings/audio-device wiring (APP-SPLIT-003K) | `app/settings-audio-wiring.ts` | **3477** (3521 -> 3477; 14 handlers moved, pickMicrophoneSetting stayed inline — prettier-impossible to dedent byte-identically) | 989c8493 |
| progress+writing wiring (APP-SPLIT-003L) | `app/progress-writing-wiring.ts` | **3401** (3461 -> 3401; openProgress/openWriting/showWritingHint/submitWriting moved; zero call-rewrite tolerance — no intra-cluster calls) | 1aa8113d |
| placement wiring (APP-SPLIT-003M) | `app/placement-wiring.ts` | **3339** (3401 -> 3339; openPlacement/answerPlacement/nextPlacement moved; zero call-rewrite tolerance — no intra-cluster calls; the 003J typeof trap fired once and rode the in-block eslint-disable) | 329f1304 |
| kanji wiring (APP-SPLIT-003N) | `app/kanji-wiring.ts` | **3297** (3339 -> 3297; openKanji/startKanji/chooseKanji/nextKanji moved; zero call-rewrite tolerance — no intra-cluster calls; the 003J typeof trap fired twice — kanjiCards type-only in both runOpenKanji and runNextKanji — and rode the in-block eslint-disable) | cfdd2125 |
| shadowing wiring (APP-SPLIT-003O) | `app/shadow-wiring.ts` | **3071** (3097 -> 3071; the 3297 -> 3097 delta is SPLIT-REACT-SURFACES-001 001-C + ARCH-HOTSPOT-2026-12-19, never App.tsx slicing; releaseShadowClip/openShadowing/shadowClipUrl/playShadowModel/playShadowWord moved; THREE fixed intra-cluster call rewrites; the 003J typeof trap did NOT fire — verified no `as typeof` casts in the base bytes; shadowClipUrl keeps no wrapper — intra-cluster only) | 6ed9deca |
| measured exhaustion (APP-SPLIT-003P) | — no carve — | **3071** (unchanged at base `9f026fbc`; family inventory re-run reproduces the 003O ranking exactly — switchLearning 88 monolith not forced per planner decision, openMode 32 single router switch, session-bridge 24 already dep-wired; no other cohesive handler family exists — full classification in `state/notes/APP-SPLIT-003P.md`) | — record-only card, no code commit — |

Slices 003A through 003O are shipped (all recorded in the table above).
APP-SPLIT-003P (the seventeenth card, 2026-12-19) shipped NO carve: it closed
as the measured-exhaustion record — the family inventory re-run at its base
9f026fbc (App.tsx 3071, unchanged since the 003O close) reproduces the 003O
ranking exactly, every other non-wrapper residual was classified and ruled
out, and the planner-decision clause names the exhaustion report the valid
outcome (contract: state/notes/APP-SPLIT-003P.md).
Remaining residual (re-ranked at the 003O base d9b0292a, RE-MEASURED at the
003P base 9f026fbc — the ranking reproduces exactly; counting convention:
non-blank non-comment body statement lines): switchLearning 88 is the largest
single handler (a monolith, not a family — the 003N and 003O closes deferred
it pending a cohesion re-decision; the 2026-12-19 planner decision resolved
it: do NOT force it; it resets ~40 setters across ten already-extracted
families), openMode 32 (single router switch), session-bridge 24 (already
dep-wired into the home-wiring bundle); plus renderRoute (739 — the JSX route
table, SPLIT-REACT-SURFACES domain), the navigate/history effect wiring and
the remaining JSX surfaces. Shadowing (49 across 5 decls — the last cohesive
family at the 003N base) shipped in APP-SPLIT-003O. The wiring ladder is
measurably exhausted at 3071 lines: no clean cohesive handler family remains.
Next action belongs to the planner: a switchLearning decomposition/decision
card, or a ladder-closure declaration. Not in any current card's scope.

## CLOSED 2026-12-16 (administrative, orchestrator) — ladder complete
- 15 slice cards shipped and done: APP-SPLIT-002 + 003A..003N (pure-move wiring extractions into apps/desktop/src/app/*.ts).
- Every slice passed its in-lane mechanical battery (byte-identity proof runner vs base sha + tsc + full desktop vitest + eslint/prettier + validate_handoff).
- The three slices that shipped without a dedicated review card (003F, 003I, 003N) received retrospective two-axis reviews on 2026-12-16 — ALL APPROVE, zero defects, no FIX cards: ~/lts-review-appsplit003f-2026-12-16.md (561/561 lines byte-identical at ZERO tolerance), ~/lts-review-appsplit003i-2026-12-16.md (independent different-algorithm proof), ~/lts-review-appsplit003n-2026-12-16.md (byte-identity proven by THREE independent algorithms agreeing, 76/76 body lines EXACT).
- Measured end-state at HEAD 8e93e18f: App.tsx ~5300 -> 3297 lines; handler families live in per-surface wiring modules.
- Residual candidates remain open only by owner intent (planner do-not-dispatch stands). required_for_desktop_1_0: false — 1.0 gate unaffected.
