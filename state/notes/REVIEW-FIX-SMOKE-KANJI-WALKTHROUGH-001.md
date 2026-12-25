# REVIEW-FIX-SMOKE-KANJI-WALKTHROUGH-001 — review contract

Two-axis (Pocock) review pairing of FIX-SMOKE-KANJI-WALKTHROUGH-001 (board
`t_65a06500`; ceremony `62a19c54`, code `92c40b47` + `18da5f2c`, ledger close
`6d6543c5`, base = `92c40b47^` = `62a19c54`). Board card `t_0c0d2476`.

Reviewer rules: fix nothing; verdicts to `state/evidence/REVIEW-FIX-SMOKE-KANJI-WALKTHROUGH-001/`;
found defects spawn FIX cards (never edit the lane).

## AXIS A (SPEC) plan

- Combined code diff (`92c40b47` + `18da5f2c`) vs the card's asks: gate re-arm
  on BOTH landing paths (install-record AND onboarding step=="done"), foreign-
  instance refusal in the smoke, BOTH hub arms drilled live with a hard marker
  gate; nothing more (no out-of-scope product changes), nothing less (both
  arms actually drilled, not one).
- Re-derive the defect premise at base with methods DIFFERENT from the lane's
  live-smoke evidence: engine-side Rust derivation (`kanji_available_at`
  refusal + who writes the active pack) + FE structural derivation (probe
  effect deps at base) + base-tier vitest (the suite is blind to the class).
- Judge the final two-commit pair for coherence (scope discovery mid-lane is
  allowed; arm 1 was measured insufficient by the lane's own smoke-run2).

## AXIS B (STANDARDS) plan

- Card-first epochs via DAG topology (ceremony < code1 < code2 < ledger close).
- Commit separation code vs evidence vs ledger (deviations recorded).
- Every evidence path in the task-state record exists by exact name.
- Zero foreign ledger lines: `git show` ceremony + close — only this card's
  lines + the active_task flip in tasks/ROADMAP.yaml + state/task-state.json.
- `scripts/smoke-desktop.sh` read FULL at the shipped tip — no smoke check
  weakened or deleted; the foreign-instance refusal must still fail loudly on
  a real failure.
- `validate_handoff --require-explicit-ledger-records` re-run at the close sha.
- Reviewer battery re-run at the shipped tip `18da5f2c` in a detached worktree
  (node_modules symlink farm; packages/+pnpm-lock drift base..tip proven
  empty): tsc, full vitest apps/desktop, eslint touched FE files, prettier
  touched parseable files, `bash -n scripts/smoke-desktop.sh`.
- Independent live re-verification of the CI arbiter claim (run 51734416058
  head_sha + conclusion straight from the GitHub API).
