# FIX-CI-JS-DEPENDENCY-AUDIT-001 — close note (planner closure, 2026-12-17)

## Closure facts

- Code fix: `b5a7379c` "fix(deps,FIX-CI-JS-DEPENDENCY-AUDIT-001): clear the four
  pnpm advisories by bump — vite 8.3.8, ws 8.23.3, semver 7.8.6, minimatch
  11.0.13". Pushed to origin/main (ancestor-verified).
- CI acceptance MET: run 49983636399 @ b5a7379c completed/success; the security
  job's steps were ALL green — gitleaks, JS dependency audit, Rust advisory
  audit, SBOM — re-verified from the run source (per-step conclusions) on
  2026-12-17, per the handoff recorded in the evidence commit.
- Ledger close was deliberately deferred by the evidence commit `ae8c2a8b`
  ("orchestrator closes ledger inline when the tree is quiet"); the deferred
  SPLIT-RUST-LIBRS-001 worker card-first open closed at `eac87db2` (2026-12-16),
  so this closure lands on a quiet ledger tree (task-state/KANBAN/ROADMAP clean).

## Evidence file-name substitution (recorded, never invented)

The ROADMAP acceptance names
`state/evidence/FIX-CI-JS-DEPENDENCY-AUDIT-001/gates.log`; that file was never
created by the lane. The evidence was banked under these names in `ae8c2a8b`
instead: `ci-attribution-49983636399.txt` (run id + per-job attribution),
`ci-step-log-49977270933.txt`, `latent-steps.log`, `audit-before-local.log`,
`web-build.log`, `web-fmt-check.log`, `web-lint.log`, `web-test.log`,
`web-typecheck.log`, `why-resolutions.log`. The acceptance intent (run id +
per-job attribution banked in the card evidence dir, including the Rust advisory
audit and SBOM steps the fail-fast red had kept from executing) is satisfied by
`ci-attribution-49983636399.txt` + `latent-steps.log`. This note is the
ledger-visible record of the substitution; no gate claim is invented.

## Board card misplacement

The card's board record `t_e364caa7` lives on the WEBSITES board (no
idempotency key), not `lts`. It blocked with `gave_up` after two dispatcher
failures — both gateway-drain infra crashes (exit 130, "owner admission settled
interrupted" / "Kanban owner silent for 188s", 22:44-22:50 local), retries
exhausted (failure_limit 2). The code shipped and pushed regardless
(`b5a7379c`). A comment on `t_e364caa7` points at this close; the `lts` board
carries no card for this task (work complete — no re-dispatch, no new card).

## Separate new red (does NOT invalidate this closure)

Gitleaks went red at `b7b177a4` (run 49998664221, 2026-12-17 07:12Z):
"leaks found: 1060" across 1797 commits scanned, while the comparable scan at
`b5a7379c` (1780 commits, 4.52 GB) found none. The 17 commits in
`b5a7379c..b7b177a4` are the refactor-ladder batch (SPLIT-RUST-LIBRS-001 slice
A + evidence, REFACTOR-RUST-INFRA-001 S1, REFACTOR-PACK-VALIDATE-001,
SPLIT-REACT-SURFACES-001 001-B, ledger closes). The security job now
fail-fasts at the gitleaks step, so the JS dependency audit + Rust advisory
audit + SBOM steps are skipped on every run since — security coverage is blind
until this is triaged. This is a NEW issue for a FIX card (identify the finding
distribution first: download the job log, classify rule/file spread, then FP
allow-list with rationale vs real secret removal), outside this card's
acceptance window — this card's green was measured at the fix commit, before
the red appeared.