# REVIEW-ARCH-HOTSPOT-2026-12-24

Two-axis (Pocock) review pairing of ARCH-HOTSPOT-2026-12-24 — the
import-cycle disentangle fold. Board card `t_e6d44f51`, lane `lts`,
reviewer profile `default`. Reviewed lane: board `t_0c2ff9e5`
(CLOSED 2026-12-24), base `93a4abb6`, card-first ceremony `1127332f`,
code `faa2950e` (goal-map.tsx + home.tsx + modality-labels.ts ONLY,
+60/-45), ledger close `f4b4e848`. HEAD of the standing review-debt
queue recorded by the newest closed review rows in tasks/KANBAN.md.

## Ledger deviation disclosure

The planner-stocked card body originally carried the "NO ROADMAP entry"
clause lineage; that clause is RETIRED — three consecutive reviews banked
it unsatisfiable with `validate_handoff --require-explicit-ledger-records`
(an id absent from ROADMAP fails, and `execution_scope.optional_tasks`
pairing presupposes the entry). This card follows the precedent
reviewer-lane shape `a4da8ba7`: ROADMAP entry + `optional_tasks` pairing +
task-state record + this notes contract + KANBAN row. Disclosed here and
in the KANBAN row.

## Reviewer contract (fix nothing; derive everything from commits + tree)

Reviewer rules: fix nothing in the lane; found defects spawn FIX cards via
kanban create (never edit the lane); verdicts bank under
`state/evidence/REVIEW-ARCH-HOTSPOT-2026-12-24/`. LANE-tier gates only
(tsc, vitest, eslint, prettier targeted at apps/desktop); NEVER weaken a
test/gate. Reviewer worktrees live under
`~/.hermes/cache/scratch/rev-arch24/` (`wt-tip` @ `faa2950e`, `wt-base` @
`93a4abb6`); the live tree is never built in. `node_modules` are symlinked
from the main tree (NEVER pnpm-install in a worktree — FIX-PNPM-BIN-SHIM-
POISON-GUARD-001); symlink fidelity conditioned on the `packages/` +
`pnpm-lock.yaml` + `apps/desktop/package.json` drift check over
`93a4abb6..faa2950e` being empty.

### AXIS A (SPEC)

1. Independent import-graph re-derivation with a method DIFFERENT from the
   lane's `verify_disentangle.py` (working-tree os.walk + first-from-match
   parser + iterative Tarjan) and `dup_probe.py`: a reviewer scanner over
   all tracked `.ts`/`.tsx` modules read from GIT OBJECTS at the two
   commits (`git ls-tree` + `git cat-file`), regex census of
   import/export-from/bare/dynamic import clauses, extension AND index
   resolution, Kosaraju SCC (two-pass DFS over graph + reverse graph).
   Expected at base: exactly one SCC {goal-map, home, path-view} + exactly
   one mutual pair (goal-map <-> home); at tip: 0 mutual pairs, 0 SCCs >= 2.
2. Pure move proof: the 41-line closure (home.tsx base lines 164-204:
   RUNNABLE_MODALITIES + MODALITY_LABELS + modalityLabel) found
   byte-identical (sha256 of the two blocks) in modality-labels.ts;
   home.tsx at tip keeps exactly one compat re-export line, zero other
   residuals; `git diff 93a4abb6 faa2950e` per path: App.tsx and
   app/home-wiring.ts byte-unchanged.
3. Deviation-premise re-count at base: RUNNABLE_MODALITIES is spread by
   MODALITY_LABELS and consumed OUTSIDE home.tsx (enumerate sites), and
   home.tsx itself uses modalityLabel (the 12-23 census missed this) —
   hence a goal-map host would keep or re-create a cycle; the banked
   move-into-goal-map recipe measured infeasible.
4. Guard re-measure: re-run the committed
   `state/evidence/ARCH-HOTSPOT-2026-12-24/classify_guard_shapes.py` in
   the `faa2950e` worktree; census must match TOTAL 29 / shape
   24-3-1-1 and be shape-identical to the 12-21 bank
   (`state/evidence/ARCH-HOTSPOT-2026-12-21/guard-shapes.txt`);
   line-number-only drift acceptable, shape drift flips the LEAVE-IT
   adjudication into a defect.
5. One-fold ceiling: `faa2950e` touches only the three named files; the
   WRITE_COMMANDS journeys pair and the tree-walk helper pair are still
   present unfixed at tip.

### AXIS B (STANDARDS)

- Commit separation epochs: card-first `1127332f` < code `faa2950e` <
  ledger `f4b4e848`, plus board-card created_at precedes the ceremony.
- Every evidence path referenced by the lane's task-state record exists on
  disk by its exact name.
- Zero foreign ledger lines in the three lane commits (`git show` each —
  only this card's lines in tasks/ROADMAP.yaml, state/task-state.json,
  tasks/KANBAN.md).
- `optional_tasks` pairing present; `validate_handoff
  --require-explicit-ledger-records` green at `f4b4e848` (detached
  worktree) and on the review tree.
- Lane battery re-run claim-for-claim at tip with full un-piped logs banked
  into THIS card's evidence dir: tsc 0; full vitest 91 files / 795 tests
  against the reviewer's own base re-measurement at `93a4abb6` (expect
  identical 91/795); eslint --max-warnings 0 on the three touched files;
  prettier --check clean.

## Outcome protocol

Both axes PASS -> task-state done + KANBAN row CLOSED with the remaining
review-debt queue. Any blocking defect -> FIX follow-up cards
(kanban create, parents = this card), verdicts recorded `changes-requested`
where warranted. Reviewer fixes nothing.
