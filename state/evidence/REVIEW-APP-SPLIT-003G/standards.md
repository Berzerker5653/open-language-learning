# REVIEW-APP-SPLIT-003G — STANDARDS axis

Reviewed: code commit `15f925c2`, ledger commit `9abb07ed`, against AGENTS.md + CODING_STANDARDS.md (section B judgement list).

## Verdict: PASS

## Evidence

### Commit / ledger hygiene
- Separate code commit (`15f925c2`) and ledger commit (`9abb07ed`) — correct split.
- Ledger commit touches exactly: tasks/ROADMAP.yaml (new APP-SPLIT-003G entry + `execution_scope.optional_tasks` pairing), state/task-state.json (status done, attempts 1), tasks/KANBAN.md row, state/notes/APP-SPLIT-001.md ledger table row (3896, 15f925c2), state/evidence/APP-SPLIT-003G/gates.log.
- task-state evidence path `state/evidence/APP-SPLIT-003G/gates.log` is a real file on disk. Verified.
- Notes table row matches the card's numbers (4021 -> 3896) and the measured LOC.

### gates.log honesty (CODING_STANDARDS: "a commit message asserts only verifications that actually ran")
- gates.log records the FIRST RED run (2 failed / 733 passed — the two source-text pins) and the same-commit re-pin, rather than only the green run. Good evidence discipline.
- Test-tree sweep documented in the log; independently reproduced by this review (spec.md) — the log's claim "only the two files pin App.tsx text for this surface" is true.
- SIM rule applied correctly: pure product-code card (apps/ only) -> no sim entry. Verified the diff touches only apps/desktop/src.

### Gate tier
Lane tier (tsc + desktop vitest) is the correct tier for this repo per the 2026-11-19 owner directive (full workspace sweeps only at RCs). Reviewer independent re-run at HEAD: `npx tsc --noEmit` exit 0; `npx vitest run src/mywords-feel.test.tsx src/loading-feel.test.tsx` -> 2 files / 33 tests passed. (Full 85/735 not re-run: tree has drifted +6 App.tsx lines from later lanes; the implementer's full-suite log stands as the slice's evidence.)

### Section B judgement calls
- Tests assert behavior, not implementation trivia: the two source-text pins are pre-existing structural pins; the re-pin preserves the behavioral invariant (engine-id -> flashId; loading prime/finally) and strengthens it by asserting the delegation seam too. No weakening.
- Out-of-scope additions: none (see spec.md).
- No persisted-data, privacy, offline, a11y, or pack-schema surface touched — those checklist items are not engaged by a pure-move refactor.
- No history rewrite, no evidence-doc cleanup: prior 003A-F table rows untouched except the trailing prose line updating "003A-F shipped" -> "003A through 003G".
- Commit message scope: asserts tsc + vitest 85/735, which gates.log shows actually ran.

## Defects
None on this axis.

## Observations (non-defects)
- ST-O1: gates.log LOC "before 4021 (measured at work start; matches card)" is good practice — it distinguishes measured from claimed.
