# APP-SPLIT-003J — tenth budgeted pure-move wiring slice out of App.tsx

Contract for the next slice of the parked parent `APP-SPLIT-001` (board `t_eaf1b4d4`,
status triage, attempts capped 2 — **do NOT promote or rerun the parent**; the 003 slice
ladder is the sanctioned progression: 003A-I landed nine pure moves, App.tsx
5336 -> 3592). Parent contract and per-slice sha table: `state/notes/APP-SPLIT-001.md`.

## Measurement at card creation (2026-12-14 ~17:50 MST, HEAD 076b23d9)

- `apps/desktop/src/App.tsx` = **3592 lines** (parent residual goal: <= ~1500, still far).
- **Pick by measurement, never from this prose.** Re-measure the largest still-pure-move
  wiring cluster inside `App()` — a group of `useCallback`/handler definitions that share
  one surface concern and touch no other cluster's state. The 003I lane ranked the
  residuals by movable statement lines at its own base and shipped the winner
  (scenario, 122): story/reader 112, progress+writing 111, placement 102,
  settings/audio-device 95, pack/catalog 90, kanji 84, shadowing 57. That ranking is
  **stale** — product lanes grow App.tsx between slices; rank again and take the largest
  cluster that is genuinely pure-move today.
- The remaining JSX body of `App()` is NOT a candidate — wiring only, mirroring 003H
  (`apps/desktop/src/app/onboarding-wiring.ts`) and 003I (`app/scenario-wiring.ts`).
- Watch the 003C pitfall: if the slice's bundle is consumed by a mount-time async effect,
  place the deps/props bundle at the EARLIEST point where every referenced binding is in
  scope, not next to the JSX return, or the journey tests die with a TDZ
  `Cannot access 'x' before initialization`.

## Scope (pure move, zero behavior change)

- Extract ONE measured wiring cluster into `apps/desktop/src/app/<surface>-wiring.ts(x)`
  behind a named `XxxWiringDeps` type; `App.tsx` keeps every hook and state slot plus one
  delegating wrapper per moved handler.
- Carve the moved bodies out mechanically (script), not by hand transcription, and prove
  byte-identity modulo the dedent + deps destructure with a committed proof runner
  (`verify_pure_move.py <base-sha>`, exit 0 = proven) banked in the evidence dir — the
  003I precedent. Two known proof-tool traps: the destructure-drop loop must scan relative
  to the body list (absolute offsets break on multi-line signatures), and prettier formats
  a long `const {…} = deps;` three ways — match all three or the scan runs off the list.
- If any test pins the source text of a moved handler, re-pin it in the SAME commit;
  never weaken a pin. Sweep the whole test tree (`.journeys/` included) for selectors of a
  surface you replace, and delete no shared helper with the block.

## Acceptance

1. `npx tsc --noEmit` clean and the full desktop vitest suite green (ONE checkpoint per
   slice, never stacked). No cargo gates — no Rust touched. Also run prettier + eslint
   clean, per the repo web job.
2. App.tsx LOC reduced by the slice; before/after counts and the byte-identity proof
   output in `state/evidence/APP-SPLIT-003J/gates.log`, proof script committed beside it.
3. `python3 tools/validate_handoff.py --require-explicit-ledger-records` green; ledger
   close (task-state flip + KANBAN row + the parent's slice table in
   `state/notes/APP-SPLIT-001.md` gains the 003J row). **No publish, no tag, no version
   bump.**
