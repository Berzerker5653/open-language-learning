# APP-SPLIT-003I — ninth budgeted pure-move wiring slice out of App.tsx

Contract for the next slice of the parked parent APP-SPLIT-001 (board `t_eaf1b4d4`,
status triage, attempts 2 — do NOT promote or rerun the parent; the 003 slice ladder is
the sanctioned progression: 003A-H landed eight slices, App.tsx 5336 -> 3658).

## Measurement at card creation (2026-12-14 ~11:13 MST, HEAD d6d6a291)

- `apps/desktop/src/App.tsx` = **3658 lines** (parent residual goal: <= ~1500).
- Pick-by-measurement, never from this prose: re-measure the largest still-pure-move
  wiring cluster inside `App()` — a group of `useCallback`/handler definitions that
  share one surface concern and touch no other cluster's state. Surface families left
  after 003A-H (verify against the file, do not assume): reader/word-card wiring,
  path/plan navigation wiring, audio/playback wiring, catalog/update-banner wiring.
- The remaining JSX body of `App()` is NOT a candidate — wiring only, mirroring
  003H (`apps/desktop/src/app/onboarding-wiring.ts`).

## Scope (pure move, zero behavior change)

- Extract ONE measured wiring cluster into `apps/desktop/src/app/<surface>-wiring.ts(x)`.
- `App.tsx` keeps every hook; moved bodies byte-identical modulo the deps plumbing.
- If any test pins the source text of a moved handler (the 003H loading-feel pin
  precedent), re-pin it in the SAME commit; never weaken a pin.

## Acceptance

1. `npx tsc --noEmit` clean and the full desktop vitest suite green (one checkpoint per
   slice, never stacked). No cargo gates — no Rust touched.
2. App.tsx LOC reduced by the slice; before/after counts in
   `state/evidence/APP-SPLIT-003I/gates.log`.
3. `python3 tools/validate_handoff.py --require-explicit-ledger-records` green; ledger
   close (task-state flip + KANBAN row). No publish, no tag, no version bump.
