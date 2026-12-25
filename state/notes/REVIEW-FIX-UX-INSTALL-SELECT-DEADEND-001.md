# REVIEW-FIX-UX-INSTALL-SELECT-DEADEND-001 — contract

Two-axis (Pocock) review pairing for FIX-UX-INSTALL-SELECT-DEADEND-001
(board t_56e883f1) — the oldest standing review-debt item (named in the debt
lines of REVIEW-FIX-ASR-LANE-RUNBOOK-MCGATE-001 and
REVIEW-UX-WIREID-SPEECH-MODEL-PROSE-001, and carried in the remaining-debt
lists of the 2026-12-23/24 review closes). Reviewer rules: fix nothing;
verdicts to `state/evidence/REVIEW-FIX-UX-INSTALL-SELECT-DEADEND-001/`;
found defects file FIX follow-up cards.

## Reviewed artifacts (frozen)

- lane board t_56e883f1 (done); ceremony `43b909b6` -> code+test `c7387f18`
  -> evidence `2be5ce56` -> ledger close `d95c618f`; base = code parent
  `43b909b6` (product tree = sweep-archive `39d64595`); redo-clean checkout
  point `37a5cc14` (post-phantom).
- Contract: `install(id)` selects the pack on every confirmed install —
  fresh-success branch AND the dup-install already-on-device branch — reusing
  locatePackOnboarding's mark-Installed-AND-select rule; picker copy untouched.

## AXIS A method contract

The diff must equal the contract (both branches select, rule REUSED not
duplicated, no copy drift, no out-of-scope additions). The premise must be
re-derived at base with methods DIFFERENT from the lane's interactive-element
asserts: (1) STATIC byte-slice of onboarding-slice.ts (indexOf extraction,
no render) — install-body selection count and branch placement vs the
locatePackOnboarding rule source; (2) BEHAVIORAL navigation OUTCOME — where
the wizard lands after Install+Continue (h1 heading + `#packs-continue-note`
presence), never a disabled/checked property. Non-vacuity: the same probe
file runs in both modes in both trees; wrong-mode runs must redden.
Lane's red proof re-run at the reviewer's base worktree must match
name-for-name. No journey or pin weakened; deleted-assertion set empty or
fully accounted (whole base..tip diff).

## AXIS B method contract

Epochs: sweep-archive < ceremony < code < evidence < ledger close. Commit
separation. optional_tasks pairing. Evidence paths exist at tip. Zero foreign
ledger lines in the lane commits (deleted-line ownership).
`validate_handoff --require-explicit-ledger-records` PASS at tip. Reviewer
machine pass at tip in a detached worktree with the full node_modules symlink
farm (repo-root AND apps/desktop AND packages/*), `packages/` +
`pnpm-lock.yaml` drift base..tip proven empty first, full un-piped logs:
tsc, full vitest, eslint --max-warnings 0, prettier, audit_learner_copy.

## SPECIAL CHECK (phantom)

The lane disclosed ~1.5h executed against a phantom repo view (origin
Grimmerium/openlanguage-trainer) before redo-clean at `37a5cc14`. Byte-level
proof required that nothing phantom-derived survived: the foreign strings
appear ONLY in disclosure prose, the cited phantom-era shas resolve as
NON-EXISTENT in the object DB, the evidence dir carries no stray/foreign
paths, and every sha-like token in lane evidence resolves (or is a disclosed
phantom id / a measured cron job id).

## Verdict

APPROVED both axes. AXIS A SPEC PASS + AXIS B STANDARDS PASS, 0 blocking
defects, 0 FIX cards, 4 OBS. Full verdicts:
`state/evidence/REVIEW-FIX-UX-INSTALL-SELECT-DEADEND-001/verdicts.md`.
Oldest standing review-debt item DISCHARGED. Reviewer fixed nothing.

## Delivered (2026-12-24)

Trail: ledger ceremony `8f2ea35d` -> evidence + close (this-row commit).
Reviewer machine pass at tip `d95c618f` (detached worktree, full symlink
farm, packages/+lock drift proven empty): tsc 0, full vitest 89f/787t exit 0
(exact match to the lane), eslint/prettier whole-repo 0, audit 0 findings,
validate_handoff PASS. Premise re-derived at base with two different method
families (static byte-slice + navigation outcome), 4/4 probe runs with both
wrong-mode controls red, lane red proof re-run name-for-name. Special phantom
check clean byte-level. SIM: one sim-log entry (review-pairing precedent per
REVIEW-FIX-ASR-LANE-RUNBOOK-MCGATE-001 / REVIEW-FIX-WIREID-ENGINE-ERROR-PROSE-001).

