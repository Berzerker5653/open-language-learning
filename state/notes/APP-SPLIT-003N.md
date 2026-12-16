# APP-SPLIT-003N — fourteenth budgeted pure-move wiring slice of App.tsx

Parent: APP-SPLIT-001 (parked; the 003 ladder carries the residual). Precedent: 003L (progress+writing, 3461 -> 3401, review APPROVED-WITH-NOTES zero defects) and 003M (placement, 3401 -> 3339; kanji recorded as the next-slice runner-up, proven-pure expectation set there).

## Base measurement (worker run, board t_386ffe6e)
- App.tsx measures **3339 lines** at base 312b1356f54df181033d88dc5a9e6664954332b6 (main; equal to the 003M close figure — the commits after 329f1304 were ru pack data + scripts, never App.tsx).
- Family ranking RE-MEASURED at the worker base (mechanical function inventory; counting convention: non-blank non-comment body statement lines): **kanji 76** (openKanji 12, startKanji 19, chooseKanji 17, nextKanji 28) > switchLearning 88 (single-handler monolith) > shadowing 46 > openMode 32 (single) > session-bridge 25. Kanji picked per the pick-the-largest-still-pure-move-cohesive-family rule — exactly the 003M handoff's recorded next slice. (003M's figures for the same survivors — switchLearning 90, shadowing 49 — counted a few comment lines differently; the order is identical.)

## Contract (unchanged from 003I-003M)
- Pure move only: moved bodies byte-identical modulo dedent(2) and the deps destructure; App.tsx keeps every hook, all kanji state, and one delegating wrapper per handler.
- No intra-cluster calls (openMode's and JSX's call sites hit the kept wrappers) -> zero call-rewrite tolerance.
- The 003J typeof trap DID fire here, twice: `as typeof kanjiCards` in openKanji AND nextKanji. The type-only dep is DESTRUCTURED with the cast kept plain in both run functions; the eslint-disable-next-line rides INSIDE the destructure block above the kanjiCards specifier.
- 003C TDZ: kanjiWiringDeps built directly after the kanjiAvailable declaration (earliest all-in-scope point); no boot effect reads it.
- Committed proof runner: state/evidence/APP-SPLIT-003N/verify_pure_move.py taking the base sha (exit 0 = proven); output banked beside it. Destructure-drop scan relative to the body list, all three prettier shapes (003I pitfall). Cross-checked against one independent implementation (state/evidence/APP-SPLIT-003N/independent_check.py — per-line-strict dedent, verbatim contiguous substring, NO cast normalization; PASS).
- Test tree: no source-text pin names the kanji handler bodies (drill-feel pins only the kept App-side <StepDots kanjiStage> JSX); nothing deleted or re-pinned.
- Gates (lane tier): npx tsc --noEmit 0; eslint --max-warnings 0 on both touched files 0 (proves the directives load-bearing); prettier --check clean; full desktop vitest run as ONE checkpoint: 88 files / 756 tests, identical to baseline.
- Journey coverage: journeys/drill-dots.journey.tsx and journeys/kanji-decomp.journey.tsx genuinely DRIVE the moved drill (open -> character -> graded stages) through the live app.
- Result: App.tsx **3339 -> 3297 (-42)**; module 175 lines. Code cfdd2125. Proof exit 0, 4/4 byte-identical.
- Ledger close: task-state record, KANBAN done row, parent slice table row + residual re-rank (next cohesive family: shadowing 46; switchLearning 88 monolith remains carveable but cohesion must be re-decided at the next base). No publish, no tag, no version bump.
