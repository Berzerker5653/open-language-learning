# REVIEW-ARCH-HOTSPOT-2026-12-27 — review contract

Board: t_cf56a49e (lts, priority 9, planner stock 2026-12-28 01:15, step 4b)
Kind: two-axis Pocock review pairing; review-debt queue head (recorded by the
REVIEW-ARCH-HOTSPOT-2026-12-26 close 8eb3a263; no queue items remain after it).
Reviewer fixes NOTHING in the reviewed lane; found defects spawn FIX cards.

Reviewed lane: board t_e20082ab, ARCH-HOTSPOT-2026-12-27, CLOSED 2026-12-27.
Ceremony epoch bda552f3 (planner pass — the ROADMAP/task-state/KANBAN rows for
the lane landed in the pass that stocked it), base 03335654,
code 52009046 (13:59:37), evidence f56c27be (14:06:51), ledger close 64f6ebf1
(14:10:08). Code scope claim under review: exactly 3 files —
apps/desktop/src/a11y.test.tsx, apps/desktop/src/scenario-test-fixture.ts,
apps/desktop/src/scenario.test.tsx; +28/-27; the fold moves the 11-line inert
ScenarioPanelProps pair into the shared scenario-test-fixture.ts.

## Ceremony deviation disclosure (precedent a4da8ba7)

- The retired NO-ROADMAP clause is unsatisfiable with validate_handoff, so this
  review card ships its ROADMAP entry + execution_scope.optional_tasks pairing
  per precedent a4da8ba7 (same as REVIEW-ARCH-HOTSPOT-2026-12-26).
- The planner-stocked KANBAN row was ALREADY stamped with board id t_cf56a49e
  by the 2026-12-28 01:15 planner pass; the worker does not re-stamp it, it
  updates the row to the CLOSED verdict at close time.

## AXIS A — SPEC (independent)

A1. Re-derive the duplication premise from git blobs at 03335654 with the
    reviewer's OWN declaration-shaped census (type-annotated props-object
    declarations extracted by bracket-depth literal parse across
    apps/desktop/src test files; criterion stated in the evidence log), not a
    naive tree-wide grep and not the lane prose.
A2. Prove the fold is a pure move with an algorithm DIFFERENT from the lane's
    state/evidence/ARCH-HOTSPOT-2026-12-27/verify_scenario_fixture_fold.py
    (which reads the tip from the WORKING TREE and normalizes 11 declared core
    lines). Reviewer method: blob-vs-blob (git show base:path vs git show
    tip:path, sha-pinned), bracket-depth object-literal parser (the lane used
    "first line equal to };" scanning), per-key effective-props equivalence —
    call-site arg literal merged with fixture return literal under the fixture
    spread order ({...props, ...defaults}) — key sets and value texts identical
    per call site; exhaustive classification of EVERY changed line in each test
    file into the declared transform classes (import swap, declaration-head,
    11 inert-line deletions, closer); exactly 3 files touched, +28/-27.
A3. Non-vacuity: one reviewer tamper on a fixture default must redden the
    reviewer proof AND name the broken key; reproduce the lane verifier green
    at tip and red under one tamper (patched-copy REPO constant in a scratch
    worktree), with the live main-tree file blob sha verified unchanged.
A4. One-fold ceiling: exactly one shared-fixture fold in the diff; every other
    duplication the A1 census sees at tip is banked-unfixed (sites.txt names
    them), not silently folded.

## AXIS B — STANDARDS

B1. Epochs bda552f3 < 52009046 < f56c27be < 64f6ebf1 monotonic; every sha an
    ancestor of HEAD (already measured 2026-12-28 01:2x); all 14 evidence
    paths exist by exact name in the close tree; churn-scan.txt size named
    honestly (449,383 bytes measured at HEAD, committed blob identical check).
B2. Deleted-line census over the ceremony/evidence/close diffs for
    tasks/ROADMAP.yaml, tasks/KANBAN.md, state/task-state.json: deleted lines
    are only this card's own slots. optional_tasks pairing yaml-verified.
    validate_handoff --require-explicit-ledger-records with the repo venv at
    the close sha (detached worktree) and on the review tree; 7 pre-existing
    WARNs named, not converted.
B3. Drift proof first: packages/, pnpm-lock.yaml, apps/desktop/package.json
    empty over base..tip and base..HEAD. Then in scratch worktrees with BOTH
    node_modules symlink farms (repo root + apps/desktop): tsc --noEmit;
    FULL desktop vitest at tip AND at an independent base re-measurement
    (lane claims 91 files / 799 tests zero delta — investigate any drift);
    eslint --max-warnings 0 on the 3 files; prettier --check on the 3 files;
    tools/audit_learner_copy.py. Full un-piped logs banked.
B4. Verdicts APPROVED or changes-requested per axis, blocking-defect count,
    FIX card ids if any, OBS list, shipped shas, evidence paths.

## Gate budget

FE lane tier only (no cargo, no release sweep). Budget ~45 min; if exhausted,
numbered resume recipe here + block "partial - resume recipe committed".
