# REVIEW-FIX-TEST-TREEWALK-DEDUPE-001

Two-axis (Pocock) review pairing of FIX-TEST-TREEWALK-DEDUPE-001 — the
byte-identical `childNodes` / `collectButtons` React-tree-walk helper fold.
Board card `t_016e1c77`, lane `lts`, reviewer profile `default`.
Reviewed lane: board `t_5a53126c` (CLOSED 2026-12-25), base `f56d4795`,
card-first ceremony `7beb74e6`, code `9510b950` (exactly
`apps/desktop/src/home.test.tsx`, `apps/desktop/src/onboarding.test.tsx`, and
new `apps/desktop/src/test-tree-walk.ts`, +42/-42), evidence `dfee3bab`,
ledger close `c717ed4b`. Lane evidence dir
`state/evidence/FIX-TEST-TREEWALK-DEDUPE-001/` holds seven evidence files.
HEAD of the standing review-debt queue recorded by the newest closed review
rows in `tasks/KANBAN.md`.

## Ledger deviation disclosure

The planner-stocked body’s old “NO ROADMAP entry” clause is RETIRED: it is
unsatisfiable with `validate_handoff --require-explicit-ledger-records`.
This card follows precedent reviewer-lane shape `a4da8ba7`: ROADMAP entry +
`execution_scope.optional_tasks` pairing + task-state record + this notes
contract + the already-stocked KANBAN row (updated, not duplicated).

## Reviewer contract (fix nothing; derive everything from commits + tree)

Reviewer rules: fix nothing in the closed lane; found defects spawn FIX cards
through kanban create (never edit the lane); verdicts bank under
`state/evidence/REVIEW-FIX-TEST-TREEWALK-DEDUPE-001/`. LANE-tier gates only
(tsc, vitest, eslint, prettier targeted at apps/desktop); NEVER a full cargo
workspace sweep and NEVER weaken a test/gate. Reviewer worktrees live under
`~/.hermes/cache/scratch/rev-treewalk/`; the live tree is never built in.
`node_modules` (root + apps/desktop) are symlinked from the main tree (NEVER
pnpm-install in a worktree — FIX-PNPM-BIN-SHIM-POISON-GUARD-001 precedent);
symlink fidelity is conditioned on empty drift for `packages/`,
`pnpm-lock.yaml`, and `apps/desktop/package.json` over `f56d4795..9510b950`
and `f56d4795..HEAD`.

### AXIS A (SPEC)

1. Re-measure the duplication premise INDEPENDENTLY at base `f56d4795` from
   git blobs with a method different from the lane’s
   `verify_treewalk_fold.py`: confirm `onboarding.test.tsx:62-80` and
   `home.test.tsx:353-371`, per-line two-space dedent, normalized byte
   identity, lengths, and a tree-wide declaration census of exactly two
   declaring files. The lane script is evidence to inspect, not reviewer
   proof.
2. Prove the VERBATIM MOVE with a different algorithm (string/comment-aware
   brace-depth extraction plus token-level comparison, not the lane’s
   line-span SHA/per-line-dedent check) against BOTH base copies and the tip
   module. Allow ONLY home-copy dedent-by-2 and the `export ` prefix on each
   declaration; name any other body, parameter, name, comment-inside-span,
   or usage deviation. Run a one-token body-mutation negative control in a
   scratch worktree and prove it reddens.
3. Prove zero behavior/test-assertion change: exactly the three named files
   change; test files change only imports plus local helper deletion; React
   import narrowing is allowed only with zero remaining `isElement` /
   `ReactNode` uses; every `it()`/`expect` and both `buttonLabeled` call
   sites remain intact; exactly one declaration remains tree-wide; both test
   files import the shared module and usage sites remain intact.
4. Prove test-only reachability: zero importers outside the two test files;
   neither test file has importers; both capture-harness vite builds stay
   green and neither bundle contains a module-unique token.

### AXIS B (STANDARDS)

- Commit separation: board-card creation < ceremony `7beb74e6` < code
  `9510b950` < evidence `dfee3bab` < ledger close `c717ed4b`.
- Every evidence path in the lane task-state record exists in the close tree
  by exact name (seven evidence files + notes contract).
- Zero foreign ledger lines in ceremony, evidence, and close commits for
  `tasks/ROADMAP.yaml`, `state/task-state.json`, and `tasks/KANBAN.md`.
- `execution_scope.optional_tasks` pairing present in the close tree;
  `validate_handoff --require-explicit-ledger-records` green at `c717ed4b`
  with the repo venv, with pre-existing WARNs named rather than counted clean.
- Re-run the lane battery claim-for-claim at `9510b950` in a scratch worktree
  with BOTH node_modules symlink farms: tsc --noEmit 0; FULL desktop vitest
  against the reviewer’s independent base re-measurement at `f56d4795`
  (expect identical 91 files / 796 tests); eslint --max-warnings 0;
  prettier --check on touched files; both capture-harness builds. Bank full
  un-piped logs in this card’s evidence dir.
- Close honestly: verdicts under this card’s evidence dir, task-state done,
  KANBAN row closed; found defects filed as FIX cards; reviewer fixes nothing.

### Evidence plan

`verdicts.md`, `a1-independent-premise.txt`,
`a2-independent-move-proof.py` + `a2-move-proof.log`,
`a3-no-behavior-change.txt`, `a4-test-only-imports.txt`,
`b-epochs-evidence-paths.txt`, `b-foreign-line-census.txt`,
`battery-drift-check.txt`, `b-validate-at-c717ed4b.log`,
`b-validate-at-review-tree.log`, `verify-tsc-base.log`,
`verify-vitest-base.log`, `verify-tsc-tip.log`, `verify-vitest-tip.log`,
`verify-eslint-tip.log`, `verify-prettier-tip.log`, and
`verify-harness-builds.log`.
