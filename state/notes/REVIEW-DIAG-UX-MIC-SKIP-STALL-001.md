# REVIEW-DIAG-UX-MIC-SKIP-STALL-001 — review contract

Two-axis (Pocock) review pairing of DIAG-UX-MIC-SKIP-STALL-001 — the
repro-or-close diagnosis of the mic-step "Skip for now" sweep claim (lane board
t_4cf91425, CLOSED 2026-12-23 as NOT REPRODUCIBLE WITH EVIDENCE). Board card
t_3ef17b08. Reviewed artifacts: base `a35a50a1`, ceremony `3f824308`,
code `bd9b446e` (test-only), evidence `34b91f4f`. Next standing review-debt
item per the queue recorded by the newest closed review rows in tasks/KANBAN.md.

## Reviewer rules

- Fix nothing. Found defects spawn FIX cards (board), never edits to the lane.
- Verdicts bank under state/evidence/REVIEW-DIAG-UX-MIC-SKIP-STALL-001/.
- LANE-tier gates only (tsc/vitest/eslint/prettier/audit_learner_copy targeted
  at apps/desktop; no cargo workspace sweep; never weaken a test or gate).
- All reviewer probes and battery re-runs live in scratch worktrees under
  ~/.hermes/cache/scratch/rev-mic-skip/ (wt-tip @ bd9b446e + scratch probe;
  wt-base @ a35a50a1 for the independent base vitest). The live tree is never
  built in.

## Card-first ceremony disclosure (RETIRED "NO ROADMAP entry" clause)

The board card's own text records that the old NO-ROADMAP clause is RETIRED:
three consecutive reviews banked it unsatisfiable together with
validate_handoff --require-explicit-ledger-records (unknown task-state ids fail
the validator; active_task must name an in_progress ROADMAP task). Precedent
review lanes (a4da8ba7 shape) all ship ROADMAP entry + execution_scope
optional_tasks pairing. This card follows the precedent; disclosed deviation
from the retired clause, same as the three predecessor reviews.

## AXIS A (SPEC) — the negative verdict needs the strongest re-derivation

1. Re-derive the sweep claim independently from the raw committed sweep JSON
   bytes (sweep/c1920, c1366, chrome1920 step + attempts records) with a method
   DIFFERENT from the lane's generated matrix: direct pointer-based extraction
   of the step 12-mic-skip record and per-attempt schemas, plus a git provenance
   check of the ux_walk.mjs decision logic (the waitH1 null-on-timeout family).
   The lane's own sweep-artifact-matrix.json is NOT an input to this leg.
   Claim to re-derive: click 1 ADVANCED (ok:true hit "Skip for now", clicks 2-3
   "no visible match", hasH1 populated in the same record); the advanced:null
   reading came from a superseded driver revision whose successor changed the
   outcome test to any-h1-change.
2. Re-enumerate the Skip handler arms in the shipped code (onboarding.tsx wire
   -> App.tsx onSkipMic -> app/onboarding-slice.ts finishOnboarding) and confirm
   every failure arm advances or shows the banner, and that the one remaining
   silent arm (a never-settling local store call — catalog.rs finish_onboarding)
   has no busy/disabled affordance on the button while in flight.
3. Non-vacuity: re-run the HELD/RELEASED control (harness holdUntil/releaseHeld
   on complete_onboarding) in a scratch worktree — HELD must keep the mic step,
   the alert absent, and the button present; RELEASED must advance, decided by
   ANY heading change plus the button's own absence, no fixed expected title.
   Also re-run the committed journey itself at the shipped tree.
4. Zero out-of-scope additions: the code commit touches NO product file, and the
   shipped net (journey pin, no speculative product fix) is the right net for a
   repro-or-close card.

## AXIS B (STANDARDS)

- Commit separation card-first: ceremony 3f824308 < code bd9b446e < evidence
  34b91f4f, monotonic epochs, consecutive parents.
- Every evidence path referenced by the lane's task-state record exists on disk
  by exact name.
- Zero foreign ledger lines in the lane commits: git show each of the three
  commits against tasks/ROADMAP.yaml + state/task-state.json + tasks/KANBAN.md;
  every deleted/added ledger line belongs to this card.
- optional_tasks pairing present for DIAG-UX-MIC-SKIP-STALL-001.
- validate_handoff --require-explicit-ledger-records green at close (FAIL count
  reported before my commits and at close).
- Lane battery claims re-run claim-for-claim (tsc, full vitest totals base and
  after independently, eslint --max-warnings 0, prettier, audit_learner_copy)
  with full un-piped logs banked into this card's evidence dir.

## Verdict shape

Per axis PASS/FAIL with numbered findings; blocking defects -> FIX cards on the
board (never edits); non-blocking observations recorded as OBS rows in the
verdict file. Ledger close: task-state done with this card's evidence paths,
KANBAN row closed, verdicts committed as the evidence commit.
