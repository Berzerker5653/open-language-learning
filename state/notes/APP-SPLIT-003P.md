# APP-SPLIT-003P — sixteenth measured pure-move wiring slice of App.tsx: MEASURED EXHAUSTION

Parent: APP-SPLIT-001 (parked; the 003 ladder carries the residual). Precedent: 003M (placement, 3401 -> 3339; code 329f1304), 003N (kanji, 3339 -> 3297; code cfdd2125), 003O (shadowing, 3097 -> 3071; code 6ed9deca — the ladder's last carve).

## Outcome

**No slice carved. The wiring ladder is measurably exhausted at this base.** The card's planner-decision clause (2026-12-19, slice-H precedent) names this as the valid outcome when re-measurement finds no other clean cohesive handler family: record the family inventory + why nothing qualifies, commit as the card's record, complete with a ladder-status report. No carve was forced; no scope was widened into the monolith. Product code is UNCHANGED by this card.

## Base measurement (worker run, board t_c719966d)

- Base `9f026fbcf3140080922025126e043f3e09a8a8f4` (main, clean tree at start). App.tsx measures **3071 lines** (`wc -l`) — identical to the 003O close figure. `git log` confirms `6ed9deca` (003O) is the last commit touching App.tsx; no lane landed on it since. Measure, never recall: the figure was re-measured, not trusted from the card body.
- Mechanical function inventory RE-RUN at this base with the 003O counting convention (non-blank non-comment body statement lines; committed script + banked output: `state/evidence/APP-SPLIT-003P/inventory.py` / `inventory.txt`). The 003O residual ranking reproduces EXACTLY: **switchLearning 88** (L1128-1219), **openMode 32** (L1534-1567), **session-bridge 24** = showSessionBridge 16 (L476-493) + cancelSessionBridge 6 (L452-459) + sessionBridgeLabel 2 (L461-464).

## Why nothing qualifies (every non-wrapper residual, classified)

The three ranked survivors are ruled out by the recorded planner decision (card body, 2026-12-19) — re-derived here only to confirm they still stand at this base:

1. **switchLearning 88** — single-handler monolith, NOT a cohesive family: resets ~40 setters across ten already-extracted families and calls four kept App functions (the K-01 rejection precedent in the sibling Rust ladder). The 003N deferral ("cohesion must be re-decided") was resolved by the planner: do NOT force it. Its nested `gen` local (L1137) is a pack-switch generation counter, not a family member.
2. **openMode 32** — a single router switch over `HubMode`; every case delegates to an existing kept wrapper. Not a handler family.
3. **session-bridge 24** — already dep-wired into the home-wiring bundle (`sessionWiringDeps: HomeWiringDeps` passes `showSessionBridge`/`cancelSessionBridge` through; verified at L1433-1451) and smaller than every other candidate. Planner decision: not carved.

Everything else in App.tsx at this base, classified mechanically (inventory output is the precise record):

- **renderRoute 739** (L2189-2961) — the JSX route table. A RENDERING surface, not a wiring/handler family; carving it is the SPLIT-REACT-SURFACES ladder's domain and would be a massive scope widening this card forbids.
- **IME/keyboard cluster** (activeKeyboard 6 + imeCandidates 12 + inAppInputOn 4 + activeKeyboardRef + onKey 11, effect-local) — derived memos (converter lookup, candidates factory), a derived boolean, a ref mirror, and an effect-local keydown listener. ZERO inv-calling handler functions: not a handler family under the ladder's convention (a set of state-sharing functions called from JSX handlers). Extracting it would be a render-derivation surface change, not a wiring move.
- **revealPracticeReading 13** (L1750-1764, READ-001) — the largest SINGLE-declaration residual: the one practice-family body never moved (003E moved open/choose/check/finish; this one stayed). A single function is not a family; it is smaller than the smallest ruled-out survivor (24); the ladder's pick rule ranks families, and a one-function carve is precisely the forced carve the card forbids. Recorded here as the largest single-declaration residual for any future planner decision. Its call site is renderRoute JSX (L2852); it reads practiceTarget/inv/profileId directly, not via practiceWiringDeps.
- **Small single-decl helpers** — applyPlan 5, prefersReducedMotion 5, markSettingsSaved 3 (shared settings-save path kept by 003K), playPracticeAudio 3, refreshAligner 2. Single helpers, not families.
- **Effect/lifecycle glue** — the boot smoke-handshake effect (`const inv = detectInvoke()` block, L833ff), the pron-demo effect (L1838ff), the history-nav install/sync effects, the route-glide effect (`measure` 9, L709-719). Not handler families.
- **Derived render values** — packUpdates (9-line join loop), wizardPacks, kanjiDecomposition, activeClaims/activeRecord, packDeclaresKanaKeyboard/packDeclaresRomanizationDisplay, micDetectUnavailableReason, routeHeading internals (nav/h1/item/cardShown).
- **Module-owned state, must NOT be re-carved** — the ~58 one-to-two-line delegating wrappers of the extracted families (003A-003O), the eleven `*WiringDeps` bundles (including the HomeWiringDeps-typed sessionWiringDeps), and the settings-slice / free-writing-slice destructures.

## Ladder status

- 16 slice cards shipped and done: APP-SPLIT-002 + 003A..003O (pure-move wiring extractions into apps/desktop/src/app/*.ts). 003P is the ladder's seventeenth card and closes as the measured-exhaustion record; it ships no carve.
- App.tsx: ~5300 -> **3071** lines across the ladder; every cohesive handler family now lives in a per-surface wiring module. The wiring ladder has no more families to move at this base.
- What remains large in App.tsx: renderRoute (739, JSX route table — SPLIT-REACT-SURFACES domain), the switchLearning monolith (needs a DECOMPOSITION decision, not a move — out of this ladder's pure-move contract), and the single-declaration residuals above.
- Next action belongs to the planner, not a worker: either stock a switchLearning decomposition/decision card or declare the App.tsx wiring ladder closed. Not in any current card's scope.

## Gates (honest statement)

- No product code changed -> the contract's lane gates (tsc / vitest / eslint / prettier) do not apply: they are mandatory "only if you carve a slice" (card body). Nothing was moved, so nothing needs proving byte-identical; the inventory script + output ARE the committed reproducible record of the measurement.
- `python3 tools/validate_handoff.py --require-explicit-ledger-records` run green at the ledger commit (recorded in `state/evidence/APP-SPLIT-003P/gates.log`).
- Journey-coverage question (contract item 5): N/A — no surface moved, so no journey drives a moved surface.
- No SIM entry (no harness/config/skills/tooling change). No publish, no tag, no version bump.