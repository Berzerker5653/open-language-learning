# REVIEW-ARCH-HOTSPOT-2026-12-25

Two-axis (Pocock) review pairing of ARCH-HOTSPOT-2026-12-25 — the byte-exact
WRITE_COMMANDS journeys-pair fold. Board card `t_a004d5ed`, lane `lts`,
reviewer profile `default`. Reviewed lane: board `t_b738b9a5` (CLOSED
2026-12-25), base `cc9ae40a`, card-first ceremony `6b4d8d6d`, code `f0b4ecfe`
(journeys/harness.tsx + free-speaking.journey.tsx + free-writing.journey.tsx
ONLY, +29/-40), ledger close `ecd228f0`. Lane evidence dir
`state/evidence/ARCH-HOTSPOT-2026-12-25/` holds exactly 8 files
(churn-scan.txt, gates.log, guard-shapes.txt, proof-run.txt,
verify_write_commands_fold.py, vitest-base.log, vitest-post.log,
write_commands_sites.txt). HEAD of the standing review-debt queue recorded by
the newest closed review rows in tasks/KANBAN.md (`d2f36477`).

## Ledger deviation disclosure

The planner-stocked card body originally carried the "NO ROADMAP entry"
clause lineage; that clause is RETIRED — three consecutive reviews banked it
unsatisfiable with `validate_handoff --require-explicit-ledger-records`
(an id absent from ROADMAP fails, and `execution_scope.optional_tasks`
pairing presupposes the entry). This card follows the precedent reviewer-lane
shape `a4da8ba7`: ROADMAP entry + `optional_tasks` pairing + task-state
record + this notes contract + KANBAN row. Disclosed here and in the KANBAN
row.

## Reviewer contract (fix nothing; derive everything from commits + tree)

Reviewer rules: fix nothing in the lane; found defects spawn FIX cards via
kanban create (never edit the lane); verdicts bank under
`state/evidence/REVIEW-ARCH-HOTSPOT-2026-12-25/`. LANE-tier gates only (tsc,
vitest, eslint, prettier targeted at apps/desktop); NEVER weaken a test/gate.
Reviewer worktrees live under `~/.hermes/cache/scratch/rev-arch25/`
(`wt-tip` @ `f0b4ecfe`, `wt-base` @ `cc9ae40a`, `wt-close` @ `ecd228f0`); the
live tree is never built in. `node_modules` (root + apps/desktop) are
symlinked from the main tree (NEVER pnpm-install in a worktree —
FIX-PNPM-BIN-SHIM-POISON-GUARD-001 precedent); symlink fidelity is
conditioned on the `packages/` + `pnpm-lock.yaml` + `apps/desktop/package.json`
drift check over `cc9ae40a..f0b4ecfe` (and, for farm fidelity vs the live
tree, `cc9ae40a..HEAD`) being empty — measured 0 lines, `battery-drift-check.txt`.

### AXIS A (SPEC)

1. Duplication premise re-measured INDEPENDENTLY at base `cc9ae40a`: extract
   the `WRITE_COMMANDS` array literal from the `git show` blobs of BOTH
   journey files, compute length + sha256 under the lane's declared block
   normalization (span from the `const WRITE_COMMANDS = [` line through the
   `];` line inclusive, joined with newline + trailing newline), confirm
   byte-exact equality, sha prefix `a7b05b1a5e65163e`, 321 chars, and the
   declaration census (exactly 2 declaring files tree-wide at base —
   `git grep -F` at the base commit).
2. VERBATIM MOVE via an algorithm DIFFERENT from the lane's
   `verify_write_commands_fold.py` (which line-slices on startswith/`]` and
   compares raw bytes by sha256): the reviewer extracts the array literal by
   BRACKET-DEPTH scanning from the `WRITE_COMMANDS` binding occurrence (not
   line-prefix slicing), parses it at JSON level into the ordered list of
   string elements, asserts element-by-element equality (order AND every
   string literal) of the tip `journeys/harness.tsx` block against BOTH base
   copies, allowing ONLY the declared transform set (the `export ` prefix on
   the declaration line; the two per-file doc comments generalized into one —
   declaration-site prose, outside the compared span). Any residue outside
   the transform set is a deviation to name. Reviewer-side negative control:
   tamper one entry, the equality check must redden.
3. No behavior change: the 4 `includes(c.cmd)` usage sites (2 per journey)
   byte-untouched per-path `git diff cc9ae40a..f0b4ecfe`, both journeys
   import the constant from `./harness` at tip, exactly 1 declaration tree-
   wide at tip, and the code commit's deleted-line set contains zero
   assertion tokens (`expect`/`assert`/`it(`/`test(`/`describe(`/`.to…`).
4. Guard re-measure: re-run the committed
   `state/evidence/ARCH-HOTSPOT-2026-12-21/classify_guard_shapes.py` verbatim
   in the `f0b4ecfe` worktree; compare TOTAL + per-site shape census against
   the lane bank (TOTAL 29, shape 24-3-1-1) and the 12-21/12-23/12-24 banks.
   Line-number-only drift acceptable when attributed to the named merged
   lanes (`92c40b47`/`18da5f2c`/`6d952535` in App.tsx, `c7387f18` in
   onboarding-slice); SHAPE drift flips the LEAVE-IT adjudication into a
   defect.
5. One-fold ceiling AT THE CODE COMMIT: `f0b4ecfe` touches exactly the three
   named files, and the `childNodes`/`collectButtons` tree-walk pair is still
   present and unfixed AT `f0b4ecfe`. The later fold `9510b950`
   (FIX-TEST-TREEWALK-DEDUPE-001) postdates this card — neither charged to
   nor credited to the lane.

### AXIS B (STANDARDS)

- Commit separation epochs: board-card creation (board db `t_b738b9a5`
  created_at) < ceremony `6b4d8d6d` < code `f0b4ecfe` < ledger `ecd228f0`.
- Every evidence path in the lane's task-state record EXISTS by exact name
  (the 8 evidence files + the notes contract) in the close tree.
- Zero foreign ledger lines in `6b4d8d6d` and `ecd228f0` (per-commit deleted-
  line census over tasks/ROADMAP.yaml, state/task-state.json, tasks/KANBAN.md
  — only this card's lines may change).
- `execution_scope.optional_tasks` pairing present in the `ecd228f0` tree.
- `validate_handoff --require-explicit-ledger-records` green at `ecd228f0`
  with the repo venv (pre-existing WARNs named, not counted as clean) and on
  the review tree.
- Battery re-run claim-for-claim at `f0b4ecfe` in the scratch worktree with
  BOTH node_modules symlink farms: tsc --noEmit 0, full desktop vitest
  against the reviewer's own independent base re-measurement at `cc9ae40a`
  (expect identical 91 files / 796 tests on both sides), eslint
  --max-warnings 0 on the three touched files, prettier --check on the three
  touched files, full un-piped logs banked.
- Evidence-completeness adjudication: the negative control (single-entry
  tamper) is CLAIMED in the lane's gates.log S4 / proof-run.txt; decide
  whether that record suffices by repo standards and bank the call as OBS or
  DEFECT (the reviewer re-runs the arm independently regardless).

### Evidence plan (committed under this card's dir)

`verdicts.md`, `a1-duplication-premise.txt`,
`a2-independent-move-proof.py` + `a2-move-proof.log`,
`a3-no-behavior-change.txt`, `a4-guard-shapes-tip-f0b4ecfe.txt`,
`b-epochs-evidence-paths.txt`, `b-foreign-line-census.txt`,
`b-validate-at-ecd228f0.log`, `b-validate-at-review-tree.log`,
`battery-drift-check.txt`, `verify-tsc-tip.log`,
`verify-vitest-tip-f0b4ecfe.log`, `verify-tsc-base-cc9ae40a.log`,
`verify-vitest-base-cc9ae40a.log`, `verify-eslint-tip.log`,
`verify-prettier-tip.log`.
