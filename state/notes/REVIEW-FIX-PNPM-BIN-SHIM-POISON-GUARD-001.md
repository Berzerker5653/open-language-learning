# REVIEW-FIX-PNPM-BIN-SHIM-POISON-GUARD-001 — implementation contract

Board: t_ac968556
Parent: FIX-PNPM-BIN-SHIM-POISON-GUARD-001
Reviewed implementation: 975e2ff4 against base 20949910
Recorded evidence/addendum: 51fc26c1 and 4d747090

Deviation: this review card was planner-stocked from the standing review-debt queue. Its ROADMAP entry, execution_scope.optional_tasks pairing, task-state entry, notes file, and KANBAN row are the card-first ceremony.

Read first:
- state/notes/FIX-PNPM-BIN-SHIM-POISON-GUARD-001.md
- state/evidence/FIX-PNPM-BIN-SHIM-POISON-GUARD-001/gates.log
- state/evidence/FIX-PNPM-BIN-SHIM-POISON-GUARD-001/ci-step-table-51950233539.txt
- tasks/KANBAN.md row FIX-PNPM-BIN-SHIM-POISON-GUARD-001

Review contract:
1. Independently census the actual implementation diff and evidence files. Ledger prose and claimed file counts are hypotheses to verify.
2. AXIS A SPEC: judge whether the diff does exactly what the parent card asked, nothing more and nothing less. Flag out-of-scope additions and omissions.
3. Check the CI step-table claim against the committed step inventory. Distinguish enumerated steps from executed steps; a green job conclusion alone does not prove execution.
4. AXIS B STANDARDS: judge repo conventions, commit and ledger hygiene, evidence paths, validator pairing, and gate integrity.
5. The reviewer fixes nothing. Do not edit product code. Any found defect must spawn a FIX follow-up card.
6. Run only the relevant FE/review lane-tier gates. No cargo workspace sweep and no release-tier sweep. Load references/reviewer-probe-harness.md before writing any scratch probe.

Acceptance:
- Both axes have explicit verdicts with measured diff/evidence census.
- Verdicts and any probe evidence are committed under state/evidence/REVIEW-FIX-PNPM-BIN-SHIM-POISON-GUARD-001/.
- This card's task-state, ROADMAP, and KANBAN records are closed honestly.
- kanban_complete names the actual evidence and ledger commit shas plus gates.
- If budget is exhausted, a numbered resume recipe is committed and the card blocks with exactly: partial - resume recipe committed.
