# APP-SPLIT-003K - eleventh budgeted pure-move wiring slice of App.tsx

Parent: APP-SPLIT-001 (parked; the 003 ladder carries the residual). Precedent: 003I (scenario family, proof 8/8 exact) and 003J (story/reader family, proof 7/7 exact, App.tsx 3592 -> 3521).

## Base measurement (planner pass 2026-12-15)
- App.tsx measures 3521 lines at b36f4889 (main).
- The 003I residual ranking (progress+writing 111, placement 102, settings/audio-device 95, pack/catalog 90, kanji 84, shadowing 57 movable statement lines) is ALREADY STALE - the code grew. RE-RANK AT YOUR OWN BASE by movable statement lines per family (make the ranking mechanical with the proven 003I/003J carve approach); pick the largest still-pure-move cluster. Do not trust these numbers.

## Contract (unchanged from 003J)
- Pure move only: moved bodies byte-identical modulo dedent(2) and the deps destructure; App.tsx keeps every hook and one delegating wrapper per handler.
- Deps/props bundle placed at the EARLIEST point where every referenced binding is in scope (TDZ rule from APP-SPLIT-003C).
- Type-only deps (as typeof X) must still be DESTRUCTURED with the cast kept plain; the eslint-disable-next-line rides INSIDE the destructure block above the flagged specifier (003J trap: a directive above the multi-line const is an unused directive; a typeof deps.X rewrite can push the statement past printWidth and break byte identity on re-wrap).
- Committed proof runner: state/evidence/APP-SPLIT-003K/verify_pure_move.py taking the base sha (exit 0 = proven); bank its output beside it. The destructure-drop scan runs relative to the body list, not absolute offsets, and must handle all three prettier destructure shapes (003I pitfall). Cross-check the committed script against one independent implementation or one hand-verified handler before trusting the proof.
- Gates (lane tier): npx tsc --noEmit; full desktop vitest run as ONE checkpoint; prettier fmt:check on touched files; validate_handoff --require-explicit-ledger-records.
- State in gates.log whether any journey actually drives the moved surface; several families have none - coverage then honestly rests on the proof + tsc.
- Ledger close: task-state flip, KANBAN next-order row, parent slice table note. No publish, no tag, no version bump.

## Budget
One 45-min run. Carve + proof FIRST, gates after; if it will not fit, bank the carve, write the numbered resume recipe into this file, block transient. 003J run 1 died at the cap re-deriving scope from prose.
