# REVIEW-FIX-UX-PRON-EMPTY-STATE-ACCURACY-001 - takeover review record (run 797, 2026-12-27)

Takeover board `t_4cd56afb` of parked parent `t_4ed5fe3f` (runs 793/794 crashed on model
output-token exhaustion; no partial resume recipe existed, so nothing from the dead runs was
trusted or reused as proof - every claim was independently re-derived; the dead-run untracked
logs were superseded and removed per WIP triage, their claim shapes characterized in OBS-3).

Reviewed lane: board `t_6db3d93b`, FIX-UX-PRON-EMPTY-STATE-ACCURACY-001, CLOSED 2026-12-25.
base `c717ed4b`; ceremony `6f78db0c`; code `2f0aeb9e`; evidence `2fde3ea0`; ledger close `eb54437e`.

## VERDICTS

- AXIS A (SPEC): **APPROVED / PASS**
- AXIS B (STANDARDS): **APPROVED / PASS**
- Blocking defects: **0**
- FIX cards spawned: **0** (none warranted)
- Reviewer fixed nothing in the reviewed lane.

## AXIS A - SPEC (evidence: takeover-gates.log [1][2][3], takeover-a1-probe*, takeover-a4-red-proof.log)

A1. Base premise re-derived from git blobs (selectedPackInstalled derivation + early-return
guard in the pron wiring effect at c717ed4b; gate first-adder `6d952535` via
`git log -S --reverse`) AND by an independent reviewer probe (takeover-a1-probe.journey.tsx,
sha256 a03935bb...): at base the demo read fires 0/1/0 across absent/declares-none/unknown and
ALL THREE arms render the identical pack-blaming sentence (takeover-a1-probe-measure-base.log).
before-measure.log treated as a claim; independently reproduced in shape.

A2. Diff is exactly the two named files, +117/-5 (numstat 15/5 + 102/0). The App.tsx change is
confined to the `case "pronunciation":` render arm: a three-arm ternary - installed -> current
sentence VERBATIM; settled-installed-records-but-absent -> device copy with the Settings ->
Language packs pointer; unknown/unsettled -> abstention claiming nothing about the pack. The
contrast-read wiring effect is in no hunk: `pronunciation_demo` request gating is byte-unchanged
and measured still-0/1/0 at tip (takeover-a1-probe-measure-tip.log). No out-of-scope behavior edit.

A3. The three new pins do what the contract demands (queries through
`[aria-label="Pronunciation"]` -> `p.empty` scoped subtree, exact whole-string `toBe`; absent =
no-call + device sentence + no pack-blame; declares-none = one call + verbatim preservation;
unknown = no-call + abstention carrying neither the pack-blame nor the device claim). The
installed positive read still fires (asserted in the new pin and the legacy positive pin).
Journey diff is pure addition - no legacy pin deleted or weakened; full-suite delta is exactly
+3 tests in the same 91 files.

A4. Red proof independently reproduced (scratch worktree at c717ed4b with ONLY the journey file
from tip; dirty-file census proves the isolation): **2 failed | 6 passed (8)**, failing tests
exactly
  - "a pack absent from the installed records: the read never fires and the empty line blames the device, not the pack"
  - "unknown availability abstains: the empty line claims nothing about the pack";
passing at base = the 5 legacy kanji pins + the declares-none preservation pin (by construction).
Test-tree sweep for the old sentence and `explainPackAbsence`: every remaining occurrence
classified (fake-engine internal throw; legacy negative pin assertion - stays green and
meaningful; new preservation constant; shipped installed arm - by design; gitignored build
bundles - 0 tracked files; prose records - immutable history). `explainPackAbsence` pins in
App.test.tsx / app/error-message.test.ts byte-untouched (code commit is exactly 2 files).
Probe non-vacuity: cross-mode control runs go RED on both trees (2 failed | 1 passed each).

## AXIS B - STANDARDS (evidence: takeover-gates.log [4][5][6], takeover-validator-close.log, takeover-*.log)

B1. Epochs: board created 11:00:29 < ceremony 11:30:47 < code 11:32:48 < evidence/close 11:34:19
(same-second pair, topological order - OBS-1). All cited shas are ancestors of HEAD. 9/9
task-state evidence paths exist by exact name (8 dir files + notes contract - OBS-2).

B2. Foreign-line census of ceremony/evidence/close over ROADMAP/KANBAN/task-state: every deleted
line is the reviewed card's own slot (active_task/status/notes/updated_at flips, own KANBAN row).
Optional_tasks pairing present and consistent. `validate_handoff.py --require-explicit-ledger-records`
at the close sha under the repo venv: **PASSED, exit 0, 7836 data files**, with only the 7
pre-existing WARN lines named in every recent review bank (5 optional-tasks-without-record,
examples fixture, scope disclaimer) - pre-existing, not new defects.

B3. FE battery re-run claim-for-claim at tip and on an independently measured base, both in
scratch worktrees with both node_modules farms symlinked (drift-0 for packages/, pnpm-lock.yaml,
apps/desktop/package.json proven over base..tip AND base..HEAD before the runs; no pnpm install):
- base c717ed4b: vitest **91 files / 796 tests** all green; tsc 0; eslint --max-warnings 0 0;
  audit_learner_copy **0 findings**.
- tip 2f0aeb9e: vitest **91 files / 799 tests** all green; tsc 0; eslint 0; prettier --check on
  both touched files 0; audit_learner_copy **0 findings**.
Delta = exactly the 3 new pins; the lane's expected battery reproduced exactly; no drift.

B4. Closed APPROVED on both axes from the evidence above. Ledger (task-state/KANBAN/notes)
updated in the close commit from these measured results; no gate or count invented.

## OBS (non-blocking observations)

- OBS-1: evidence commit `2fde3ea0` and ledger close `eb54437e` share one second (11:34:19);
  ordering rests on commit topology, not wall clock. Cosmetic.
- OBS-2: the planner-stocked review-target line says "Lane evidence dir has exactly 9 files";
  MEASURED the dir holds 8 files - the 9th path in the lane's task-state evidence array is the
  notes contract in state/notes/. Lane bookkeeping is internally consistent; the card-body prose
  was imprecise.
- OBS-3: dead-run leftovers in this evidence dir (a1-base-premise.log, a1-base-premise-vitest.log,
  a4-red-proof-base.log) were falsified-as-claims per protocol: their claim shapes (0/1/0 calls,
  single base sentence, 2F|6P red proof) are independently reproduced by the takeover-* files.
  Superseded scratch, removed from the untracked tree by this takeover; no unique information lost.
- OBS-4: scratch-worktree full suites completed in ~10 s via warm shared transform caches through
  the symlinked node_modules. Measurement non-vacuity is self-proven (base vs tip report
  different totals; the red-proof run fails on the base tree). Environment note only.
- OBS-5 (positive): the lane's "measured first" posture verified end-to-end - before-measure.log
  and red-proof-base.log claims all reproduced by methods DIFFERENT from the lane's (reviewer-
  authored probe with ASCII-substring assertions and hub-state logging; independent red-proof
  worktree). The lane's measurement-driven decision (no product change to the read gate) is
  exactly what the blobs and probes show.
