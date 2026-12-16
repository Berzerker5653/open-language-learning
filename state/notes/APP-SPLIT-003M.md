# APP-SPLIT-003M - thirteenth budgeted pure-move wiring slice of App.tsx

Parent: APP-SPLIT-001 (parked; the 003 ladder carries the residual). Precedent: 003K (settings/audio-device, 3521 -> 3477, review approved) and 003L (progress+writing, 3461 -> 3401, review APPROVED-WITH-NOTES zero defects; placement recorded as the next-slice runner-up).

## Base measurement (worker run, board t_7e3b17cd)
- App.tsx measures **3401 lines** at base 9c0d9f26353c63d348cb0374b31fe5d97543a470 (main; equal to the 003L close figure - no growth between).
- Family ranking RE-MEASURED at the worker base (mechanical function inventory): **placement 96** (openPlacement 49, answerPlacement 19, nextPlacement 28) > switchLearning 90 (single-handler monolith) > kanji 76 > shadowing 49 > openMode 32 (single) > session-bridge 25. Placement picked per the pick-the-largest-still-pure-move rule - matching the 003L handoff's recorded runner-up figure exactly.

## Contract (unchanged from 003I-003L)
- Pure move only: moved bodies byte-identical modulo dedent(2) and the deps destructure; App.tsx keeps every hook, all placement state, and one delegating wrapper per handler.
- No intra-cluster calls expected (openMode's and JSX's call sites hit the kept wrappers) -> zero call-rewrite tolerance.
- The 003J typeof trap IS expected here: `as typeof placementItems` in openPlacement. The type-only dep must still be DESTRUCTURED with the cast kept plain; the eslint-disable-next-line rides INSIDE the destructure block above the flagged specifier.
- Committed proof runner: state/evidence/APP-SPLIT-003M/verify_pure_move.py taking the base sha (exit 0 = proven); bank its output beside it. Destructure-drop scan relative to the body list, all three prettier shapes (003I pitfall). Cross-check against one independent implementation before trusting the proof.
- Test tree: `loading-feel.test.tsx` pins the openPlacement body's single-flight flag by source regex - expect it RED at the first checkpoint; re-pin to the 003K wrapper-plus-new-location shape in the same commit, same strength.
- Gates (lane tier): npx tsc --noEmit; full desktop vitest run as ONE checkpoint; eslint --max-warnings 0 + prettier --check on touched files; validate_handoff --require-explicit-ledger-records at the ledger commit.
- State in gates.log whether a journey drives the moved surface (expectation: journeys/ru-placement.journey.tsx does).
- Ledger close: task-state record, KANBAN next-order row, parent slice table row. No publish, no tag, no version bump.

## Budget
One 45-min run. Carve + proof FIRST, gates after; if it will not fit, bank the carve, write the numbered resume recipe into this file, block transient.
