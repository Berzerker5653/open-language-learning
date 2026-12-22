# REVIEW-UX-MYWORDS-ENTER-SUBMIT-001 — method contract

Two-axis Pocock review pairing of UX-MYWORDS-ENTER-SUBMIT-001 (board
`t_1989bab8`, closed 2026-12-21; card-first `5e4b9afa`, code `94779b1a`,
base `5f6eb92a`, close `be4a304f`). This card discharges the OLDEST item of
the recorded review debt (board `t_53850f14`). The reviewer fixes NOTHING —
defects spawn FIX cards the planner stocks.

## Axis A — SPEC

The question: does `git show 94779b1a` do EXACTLY what the card asked —
Enter in the My Words add-a-word field submits the new word instead of being
a dead key — and nothing more, nothing less?

Method (different evidence source than the lane's self-report): re-read the
shipped diff line by line against the acceptance bullets in ROADMAP
(`UX-MYWORDS-ENTER-SUBMIT-001`) and the fix-shape contract in
`state/notes/UX-MYWORDS-ENTER-SUBMIT-001.md`, and re-derive the semantics
from the CURRENT tip source (both touched files proven unchanged since the
code commit via `git log 94779b1a..HEAD -- <files>`). Specifics adjudicated:

1. save path identity — Enter must call the same `p.onAdd` the button's
   onClick calls (identical prop ⇒ same path by construction);
2. empty-input/blank guard — the UX-ADDFORM-FEEDBACK-001 hint branch stays
   behavior-unchanged for blank Enters;
3. duplicate handling — inherited through the wiring: `runAddMine`
   (apps/desktop/src/app/mine-wiring.ts) keeps the original entry on
   `was_new == false` with a learner notice; the Enter path is the same
   callback, so duplicates behave exactly like the button (no new semantics
   the card did not ask for);
4. form reset/keep semantics — `runAddMine` clears all four draft fields
   after the add; that clearing is what makes the `e.repeat` guard
   load-bearing (unguarded auto-repeats would land on the blank branch and
   flash the hint under a fresh add);
5. the drive question — a component test must actually DRIVE Enter:
   `mywords-add-hint.test.tsx` dispatches real bubbling `keydown`
   KeyboardEvents on `#mine-surface`/`#mine-source`, which is the exact
   event path the React `onKeyDown` on the form container receives from a
   physical keyboard; `journeys/kana-kbd.journey.tsx` is the live-app twin
   for the kana-consumed Enter (never saves). A journey that saves a word
   by Enter does not exist (journeys click the Add button) — the card's
   finding condition ("if no test drives it") is not met, recorded as an
   observation;
6. guard load-bearing re-proven INDEPENDENTLY in a `--detach` worktree
   (live tree never mutated): drop each guard one at a time, expect exactly
   its own pin(s) red, plus a clean control and one probe the lane did NOT
   run (inverting the blank-field branch must redden the pre-existing hint
   pins). Restored files sha256-verified byte-identical.
7. whole-test-tree sweep (journeys included) for superseded Enter/hint/
   mine-add pins.

## Axis B — STANDARDS

AGENTS.md + CODING_STANDARDS.md section-B checklist walked against the diff;
commit hygiene measured from git (card-first ordering, code/ledger
separation, commit message asserting only verifications that ran); ledger
hygiene measured (task-state done record naming existing evidence, ROADMAP
optional_tasks pairing for `required_for_desktop_1_0: false`, KANBAN row);
lane gates RE-RUN BY THE REVIEWER AT THE TIP with full un-piped logs:
`npx tsc --noEmit`, full `npx vitest run` (apps/desktop),
`npx eslint --max-warnings 0` + `npx prettier --check` on the two touched
files, and `python3 tools/validate_handoff.py --require-explicit-ledger-records`
with the FAIL set compared against base (must add zero FAILs).

## Verdict home

`state/evidence/REVIEW-UX-MYWORDS-ENTER-SUBMIT-001/`: `verdicts.md`,
`review-record.jsonl`, gate/probe/sweep logs. Pure review card: zero product
code, zero reviewed-lane ledger lines touched.
