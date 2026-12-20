# FIX-DICT-PRON-BTNROW-DEDUPE-001 — implementation contract + props audit

Origin: ARCH-HOTSPOT-2026-12-19 residual 1 (12-15 residual #5): dictation.tsx and
pronunciation.tsx hand-roll near-identical recording button-rows; the shared
RecordButtonRow extraction was left undone because it needed a props audit of the
stop-label variants. Board card `t_f7ba0d4d` (key `lts-FIX-DICT-PRON-BTNROW-DEDUPE-001`).

Base: `37fbaf4e` (tree clean; line numbers below are at this base).

## Props audit (measured at this base, before any edit)

### Sites

| file | lines | shape |
| --- | --- | --- |
| `apps/desktop/src/dictation.tsx` | 184-202 | group + recording-conditional primary + quiet play button |
| `apps/desktop/src/pronunciation.tsx` | 164-174 | group + recording-conditional primary, NO play button |
| `apps/desktop/src/free-speaking.tsx` | 113-130 | identical to dictation (the measured third site) |

### Per-axis diff (the contract: every variant difference becomes an explicit prop)

| axis | dictation.tsx | pronunciation.tsx | free-speaking.tsx | resolution |
| --- | --- | --- | --- | --- |
| group wrapper | `<div role="group" aria-label="Recording" className="btn-row">` | identical | identical | invariant — stays in the component (measured identical at all three sites, so no wrapper prop) |
| primary button | `type="button" className="btn btn--primary"` | identical | identical | invariant |
| record-state label | `Record attempt` | `Record attempt` | `Record attempt` | **`recordLabel` prop (required)** — the audit finds no live variant between the two named screens, but the label is copy, so the component never bakes it; it also lets the practice.tsx variant fold in later without touching the component |
| recording-state label | `Stop and check` | `Stop and check` | `Stop and check` | **`stopLabel` prop (required)** — same reasoning; this is the "stop-label variants" axis the residual flagged: measured, identical at the folded sites, different ONLY at the non-folded site below |
| state conditional | `recording ? stop : record` | identical | identical | invariant — this is state, not a per-screen variant |
| handlers | `() => props.onRecord()` / `() => props.onStop()` | identical arrows | bare refs `p.onRecord` / `p.onStop` (behaviorally equal: no handler takes arguments) | **`onRecord` / `onStop` props** — call sites pass the arrow shape |
| extra quiet button | PRESENT: `btn btn--quiet`, text `Hear your attempt` | ABSENT (its play controls live in the separate `aria-label="Playback"` group, which is NOT a duplicate and is not folded) | PRESENT, byte-identical to dictation | **optional `playAttempt` prop** — presence is data at the call site; no screen identity inside the component |
| play-button disabled | `disabled={!hasAttempt}` | n/a | `disabled={!p.hasAttempt}` | **`playAttempt.disabled`** — call site computes `!hasAttempt`; component passes the boolean through unchanged |
| play-button name/aria | accessible name from text, no aria-label | n/a | identical | **`playAttempt.label` prop** |

### Measured NON-duplicates (contract: no other call sites unless identical)

- `apps/desktop/src/practice.tsx` 171-188 renders the same group shape but differs on
  EVERY label axis (`Stop` / `Record yourself` / `Hear your recording`) and its
  handlers are optional-chained (`p.onStop?.()`). Not identical to the folded shape —
  **deliberately not folded.** The prop design above accommodates a future fold
  without a component change.
- The remaining `aria-label="Recording"` scan hits are only these four files
  (grep `aria-label="Recording"` in `apps/desktop/src`, non-test): the three folded
  sites + practice.tsx.

## Decision — ONE shared component

`apps/desktop/src/feedback.tsx` gains `RecordButtonRow` beside `ErrorAlert` /
`NoticeLine` (the 2026-12-19 NoticeLine extraction `2903a505` is the precedent:
small named component in the existing shared home for such fragments). No named
alias is needed: no existing import name must survive — none of the three screens
imported a recording-row component before; free-speaking.tsx already imports
`ErrorAlert` from `./feedback`, so its import statement just gains one name.

```tsx
export interface RecordButtonRowProps {
  recording: boolean;
  recordLabel: string;
  stopLabel: string;
  onRecord: () => void;
  onStop: () => void;
  playAttempt?: { label: string; onPlay: () => void; disabled: boolean };
}
```

**No-fork proof:** the component contains exactly two conditionals — (a) the
`recording` state branch, which is identical at every call site, and (b) render-if-
present for the optional `playAttempt` button. Neither branches on screen identity,
label contents, or any per-site fact; every per-site fact is a prop.

## Rendered-markup identity (before/after diff is empty modulo component boundaries)

The component emits the identical elements, attributes, and child order at each
site: same `<div role="group" aria-label="Recording" className="btn-row">`, same
conditional primary button with the same trimmed text (JSX trims
`␤ Record attempt ␤` to the text node `Record attempt`; `{label}` produces the same
single text node), same optional quiet button with the same `disabled` value. The
`onClick={() => props.onX()}` → `onClick={() => onX()}` wrapper move is
behavior-preserving (handlers take no arguments; free-speaking's bare refs become
arrows with identical call semantics).

## Test audit (zero assertions weakened; zero pins deleted)

- `dictation.test.tsx` pins: contains `Stop and check`, not-contains `Record
  attempt` in the recording state (static-markup shape). Passes unchanged — same text.
- `pronunciation.test.tsx` pins: contains `Record attempt` (idle), contains `Stop
  and check` / not-contains `Record attempt` (recording), plus playback labels
  (untouched surface). Passes unchanged.
- `free-speaking.test.tsx`: does not pin row text. Passes unchanged.
- `journeys/free-speaking.journey.tsx` and `journeys/no-speech-model.journey.tsx`
  drive the live DOM through the same accessible names — DOM unchanged, no re-pin.
No test file is edited by this card.

## Gates (LANE tier, FE only — no Rust touched)

1. `npx tsc --noEmit`
2. `npx eslint <touched files> --max-warnings 0` (repo config)
3. `npx prettier --check <touched files>`
4. `npx vitest run` in apps/desktop AND packages/ui AND packages/shared
5. `python3 tools/validate_handoff.py --require-explicit-ledger-records`

Exits + counts: `state/evidence/FIX-DICT-PRON-BTNROW-DEDUPE-001/gates.log`.

## Ledger close

task-state flip to done naming the evidence dir; KANBAN row closed; ledger and code
as SEPARATE commits. Pure product code (apps/ only) — no sim-changelog entry.
