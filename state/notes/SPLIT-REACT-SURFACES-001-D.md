# SPLIT-REACT-SURFACES-001-D — settings-wiring residual: measure, then proven move or measured exhaustion

Parent ladder: SPLIT-REACT-SURFACES-001 (`state/notes/SPLIT-REACT-SURFACES-001.md`,
the 001-C close record banks this residual). Board: lts / `t_43be8b79`. P2.
Precedents: 001-C slices 1-2 (state-owning slice shape), APP-SPLIT-003P +
SPLIT-RUST-LIBRS-001 K (measured-exhaustion closes), REVIEW-SPLIT-REACT-
SURFACES-001-C (blessed settings-slice boundary — do not re-open).

## Decision (2026-12-21, measured at base 36b1cabe; full census in state/evidence/SPLIT-REACT-SURFACES-001-D/gates.log + measure-d.txt)

EXECUTE the clean move, scoped to the ONE cohesive group the measurement
supports: the profile-restore flow.

- `app/profile-restore-slice.ts` — `useProfileRestoreSlice(deps)`, deps exactly
  `{ setSettingsError, setProfiles }` (2 fields; detectInvoke() local per the T3
  precedent). OWNS the 3 restore useStates (restorePath/restoreChecked/
  restoreOutcome + setters, moved verbatim with their R06 comments) and the two
  restore runner bodies (runRestorePreview → profileRestorePreview,
  runRestoreConfirm → profileRestoreConfirm; bodies verbatim, transforms T2/T3
  declared in the proof runner).
- App.tsx: -3 useState decls, -4 settingsWiringDeps entries (36→32), JSX
  rewires to the slice returns, import drops the two runners.
- settings-wiring.tsx: loses the two restore runners + the 4 restore fields of
  SettingsWiringDeps (22 own → 18 own). Keeps prime/export/delete/switch.

Ruled out for THIS card (measured, recorded in gates.log Section 2): a full
export/restore/delete/switch lifecycle slice (would own 4 state, borrow 21+
setters — pass-through antipattern; re-opens the blessed settings-slice
boundary), SettingsWiringDeps shrink (zero dead fields — every field is in a
runner read-set), delete/switch moves (dominated by the 16-field session-reset
family — App-core state; planner decision domain), export move (state already
slice-owned; no state to move). The remaining residual's next action is a
PLANNER decision, per the 003P next-action clause: either a decomposition card
for the session-reset/switchLearning monolith class or a ladder-closed record.

## Acceptance contract (this card)

1. Measurement banked BEFORE the decision: gates.log + measure_surface_d.py +
   measure-d.txt at base 36b1cabe. DONE (Section 1 precedes Section 2).
2. The move is a proven move: committed proof runner
   `state/evidence/SPLIT-REACT-SURFACES-001-D/verify_pure_move_d.py <base>`
   exit 0 at the code commit, checking: the 3 useState decls + their comments
   byte-identical in the slice; the two bodies byte-identical under the declared
   transforms; settings-wiring removals exact (no other line lost); bundle
   literal set-diff = exactly the 4 restore entries; interface member diff =
   the same 4; JSX prop wiring diff enumerated.
3. NEGATIVE CONTROL: one moved line mutated in a scratch worktree → the proof
   runner exits 1 (recorded in gates.log).
4. FE lane tier at the code commit: `npx tsc --noEmit`, full `npx vitest run`
   (apps/desktop; base totals zero regressions), eslint --max-warnings 0 +
   prettier --check on the touched files. NEVER weaken a test; no test is
   expected to need re-pinning (component props unchanged; the journey drives
   the real App).
5. Coverage honesty: journeys/export-restore.journey.tsx drives export →
   restore-check → restore-confirm → switch live (exact invoke-args assertions)
   — the moved runners ARE journey-covered. profile_delete has NO journey
   (harness has no profile_delete case — recorded; the delete/switch bodies are
   NOT moved by this card, so nothing newly uncovered ships).
6. No learner-visible behavior change: the journey's rendered-text assertions
   are the behavioral oracle; tsc pins the types; the proof pins the bytes.
7. Ledger closes card-first: ROADMAP entry + optional_tasks pairing +
   task-state record + this note, `validate_handoff.py
   --require-explicit-ledger-records` exit 0, code and ledger as separate
   commits, KANBAN row closed with the shas.

## Resume recipe (if a run dies mid-move)

1. `git log --oneline -5 && git status --short` — if the slice file + App/
   settings-wiring edits are uncommitted together, that is THIS card's WIP:
   gate (tsc + vitest) → commit → proof → close. Never revert blind.
2. Base sha for the proof = the commit immediately before the code commit.
3. The carve is small enough to do by hand + tsc + proof runner; the transform
   list (T2 destructure prologue, T3 detectInvoke local) is in the proof runner.
4. Gates per above; then ledger close (task-state done + notes close record +
   append gates.log) and kanban complete naming the shas.

## Close record (2026-12-21, board t_43be8b79)

SHIPPED as a proven move. Ledger open 1a2f6c03, code c22487a2, base 36b1cabe.

- `apps/desktop/src/app/profile-restore-slice.ts` (86 lines):
  useProfileRestoreSlice — deps exactly {setSettingsError, setProfiles}; owns
  the restorePath/restoreChecked/restoreOutcome trio + the two runner bodies
  (profileRestorePreview/profileRestoreConfirm).
- App.tsx: -3 useStates (138→135), settingsWiringDeps 36→32 entries, JSX
  rewired to the slice; settings-wiring.tsx 239→199 (keeps prime/export/
  delete/switch; SettingsWiringDeps 22 own→18 own).
- Proof: verify_pure_move_d.py 1a2f6c03 → 22/22 exit 0 at the tree and at the
  commit; negative controls ×2 (moved-body mutation, owned-state mutation)
  both exit 1 on the right check. Full gates green at the committed tree
  (tsc 0; vitest 88/785 — base totals measured identical in a detached
  worktree; eslint --max-warnings 0; prettier). Zero test files touched; the
  export-restore journey drives both moved runners live. Full record:
  state/evidence/SPLIT-REACT-SURFACES-001-D/gates.log Sections 3-6.
- The rest of the banked residual (export/delete/switch + settingsSwitchArmed)
  closed as measured exhaustion per the card's honest-close clause — census +
  per-family rulings in gates.log Section 2. NEXT ACTION IS THE PLANNER'S, not
  a worker promise: a decomposition card for the session-reset/switchLearning
  monolith class, or a ladder-closed record for the settings-wiring surface.

