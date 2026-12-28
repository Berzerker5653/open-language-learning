# REVIEW-FIX-UX-PRON-EMPTY-STATE-ACCURACY-001

Two-axis (Pocock) review pairing of FIX-UX-PRON-EMPTY-STATE-ACCURACY-001 —
the Pronunciation empty-state accuracy lane.
Board card `t_4ed5fe3f`, lane `lts`, reviewer profile `default`.
Reviewed lane: board `t_6db3d93b` (CLOSED 2026-12-25), base `c717ed4b`,
card-first ceremony `6f78db0c`, code `2f0aeb9e` (exactly
`apps/desktop/src/App.tsx` and
`apps/desktop/src/journeys/kanji-availability.journey.tsx`, +117/-5),
evidence `2fde3ea0`, ledger close `eb54437e`. The reviewed lane evidence
directory holds eight files; its task-state evidence array has nine paths
because it also names the lane notes contract. HEAD of the standing
review-debt queue recorded by the newest closed review rows in
`tasks/KANBAN.md`.

## Ledger deviation disclosure

The planner-stocked body’s old “NO ROADMAP entry” clause is RETIRED: it is
unsatisfiable with `validate_handoff --require-explicit-ledger-records`.
This card follows precedent reviewer-lane shape `a4da8ba7`: ROADMAP entry +
`execution_scope.optional_tasks` pairing + task-state record + this notes
contract + the already-stocked KANBAN row (updated, not duplicated).

## Reviewer contract (fix nothing; derive everything from commits + tree)

Reviewer rules: fix nothing in the closed lane; found defects spawn FIX cards
through kanban create (never edit the lane); verdicts bank under
`state/evidence/REVIEW-FIX-UX-PRON-EMPTY-STATE-ACCURACY-001/`. LANE-tier FE
gates only (tsc, full desktop vitest, eslint, prettier targeted at the two
touched files, and `tools/audit_learner_copy.py`); NEVER a cargo or
release-tier sweep and NEVER weaken a test/gate. Reviewer worktrees live under
`~/.hermes/cache/scratch/rev-pron-empty/`. The live tree is never built in.
`node_modules` (root + apps/desktop) are symlinked from the main tree (NEVER
pnpm-install in a worktree — FIX-PNPM-BIN-SHIM-POISON-GUARD-001 precedent);
symlink fidelity is conditioned on empty drift for `packages/`,
`pnpm-lock.yaml`, and `apps/desktop/package.json` over
`c717ed4b..2f0aeb9e` and `c717ed4b..HEAD`.

### AXIS A (SPEC)

1. Re-derive the base premise from git blobs and an independent scratch probe,
   not from lane prose: at `c717ed4b`, leg 1 was already gated since
   `6d952535`; installed+declares-none reads fire `pronunciation_demo`, an
   unknown installed read does not, and absent/not-on-device/unknown all render
   the same pack-blaming sentence. Treat `before-measure.log` as a claim to
   falsify, not as proof.
2. Prove the shipped commit diff is limited to the two named files and
   implements three truthful empty-state arms: installed pack keeps the current
   sentence verbatim; not-on-device gets device copy with a Settings pointer;
   unknown or unsettled abstains instead of blaming the pack. Confirm
   `pronunciation_demo` request gating remains unchanged and no out-of-scope
   behavior edit exists.
3. Prove the pins: three new journey pins cover absent (no
   `pronunciation_demo` call + device sentence), installed declares-none (one
   call + original sentence preserved), and unknown (no call + abstention
   copy). Queries must target interactive elements or scoped subtrees, not
   `body.innerText`. The positive installed read still fires. No legacy pin is
   deleted or weakened.
4. Independently reproduce the base red proof in a scratch worktree: expected
   2 failed | 6 passed, with only the absent and unknown new pins failing;
   declares-none plus the five legacy pins pass. Enumerate the failing test
   names. Sweep the whole test tree for the old sentence and
   `explainPackAbsence`; classify any remaining occurrence before judging.

### AXIS B (STANDARDS)

- Verify commit epochs: board creation < ceremony `6f78db0c` < code `2f0aeb9e`
  < evidence `2fde3ea0` < close `eb54437e`; verify every cited sha is an
  ancestor of HEAD and every task-state evidence path exists by its exact name
  (nine expected, including the notes contract).
- Census the ceremony, evidence, and close diffs for zero foreign ledger lines
  in `tasks/ROADMAP.yaml`, `tasks/KANBAN.md`, and `state/task-state.json`;
  verify the optional_tasks pairing and
  `validate_handoff --require-explicit-ledger-records` at the close sha using
  the repo venv. Name any pre-existing WARN without converting it into a new
  defect.
- Re-run the FE battery claim-for-claim at `2f0aeb9e` in scratch worktrees with
  BOTH `apps/desktop/node_modules` and repo-root `node_modules` symlinked.
  First prove `packages/`, `pnpm-lock.yaml`, and
  `apps/desktop/package.json` drift is empty over `c717ed4b..2f0aeb9e` and
  `c717ed4b..HEAD`. Re-measure an independent base at `c717ed4b`. Bank
  unpiped full logs for tsc --noEmit, full desktop vitest, eslint
  --max-warnings 0, prettier checks on touched files, and
  `tools/audit_learner_copy.py`. Expected battery: base 91 files/796 tests;
  tip 91 files/799 tests; delta exactly the 3 new pins;
  `audit_learner_copy` 0 findings. Investigate any count or failure-set drift
  instead of forcing the expected numbers.
- Close honestly with APPROVED or changes-requested verdicts on both axes,
  blocking-defect count, FIX card ids if any, OBS list, shipped shas, and
  evidence paths. Update task-state, KANBAN, and the board result from the
  actual commits; never invent a gate or count.

### Evidence plan

`verdicts.md`, `review-record.jsonl`, `a1-base-premise.log`,
`a2-scope-and-arms.log`, `a3-pins-and-census.log`, `a4-red-proof-base.log`,
`a4-red-proof-names.log`, `b-epochs-evidence-paths.log`,
`b-foreign-line-census.log`, `b-validate-at-close.log`,
`battery-drift-check.log`, `verify-tsc-base.log`, `verify-vitest-base.log`,
`verify-tsc-tip.log`, `verify-vitest-tip.log`, `verify-eslint-tip.log`, `verify-prettier-tip.log`, `verify-audit-learner-copy.log`, and any probe or
scratch-log files needed to make the verdict reproducible.

## Takeover addendum (2026-12-27, board `t_4cd56afb`, run 797)

Lineage: this contract and the whole card-first ceremony (ROADMAP entry + optional_tasks
pairing + task-state record + KANBAN row) were committed by run 793 at `d1f367e1` immediately
before its output-token crash; the takeover executes the frozen contract on a fresh budget and
does not re-derive scope. Deviation from the evidence plan above: the takeover banks under a
`takeover-` prefix instead of the planned names (verdict doc = `takeover-review-record.md`,
controller log = `takeover-gates.log`, battery logs = `takeover-{vitest,tsc,eslint}-{base,tip}.log`,
`takeover-prettier-tip.log`, `takeover-audit-learner-copy-{base,tip}.log`, probe =
`takeover-a1-probe.journey.tsx` with measurement banks `takeover-a1-probe-measure-{base,tip}.log`
and four run/control vitest logs, red proof = `takeover-a4-red-proof.log`, validator =
`takeover-validator-close.log`, identity = `takeover-sha256.txt`). The dead runs' untracked
a1/a4 leftovers were independently falsified (claims reproduced in shape) and removed as
superseded scratch; nothing from them was trusted as proof.

Verdicts shipped: AXIS A SPEC PASS + AXIS B STANDARDS PASS, 0 blocking defects, 0 FIX cards,
5 non-blocking OBS (see the review record). Independent base 91 files/796 tests, tip 91/799
(delta exactly the 3 new pins), tsc/eslint/prettier/audit all green on both trees, red proof
2 failed | 6 passed with the failing set exactly the two new-behavior arms, validator PASS at
the close sha with only the 7 pre-existing WARNs. Reviewer fixed nothing. No SIM entry
(ledger/evidence-only).
