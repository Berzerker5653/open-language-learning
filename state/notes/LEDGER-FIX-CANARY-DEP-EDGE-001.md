# LEDGER-FIX-CANARY-DEP-EDGE-001 — decision record (duplicate close, 2026-12-16)

## Why this card exists

Board card t_2883089a was opened by the FIX-RU-LEX-GENERATOR-LEXEME-WALK-001 lane
(t_00449661) carrying the single pre-existing validate_handoff FAIL at HEAD:

    FAIL task-state: FIX-M1-CANARY-P34-P36-001 has incomplete prerequisite FIX-M1-CONTENT-RU-001

The FAIL was stale ledger bookkeeping: the DONE canary card FIX-M1-CANARY-P34-P36-001
(owner audio verdicts, close b96dafdc) still listed blocked FIX-M1-CONTENT-RU-001
(blocked since 2026-11-27 on an owner decision) as a ROADMAP dependency.

## Decision (recorded per the card's requirement)

Option (a) — the stale planning edge on the DONE canary card is historical
sequencing bookkeeping and is dropped; the owner-approved round-5 canary close
supersedes it. Option (b) (repair FIX-M1-CONTENT-RU-001 itself) was NOT taken:
its blocker is an owner decision that is not this lane's to clear. Option (c)
was observed: the validator was never weakened or skipped — the FAIL was honest
bookkeeping and was repaired, not silenced.

## Why this card closes without a second repair

Before this card ran, the sibling card FIX-M1-CANARY-LEDGER-PREREQ-001
(board t_5894c4f6, child of t_1963fb31) had already shipped exactly the
option-(a) repair:

- ledger f5902053 — `dependencies: [FIX-M1-CONTENT-RU-001] -> []` on the
  canary entry with a dated inline note; task-state done; KANBAN done row;
  ROADMAP card + optional_tasks pairing.
- evidence 77a190c1 — post-ledger validator proof, committed tree green.

Both shas are ancestors of HEAD and on origin/main (measured 2026-12-16 with
`git merge-base --is-ancestor`). This card therefore performed the dedup
verification instead of re-repairing: validate_handoff re-measured at HEAD
35ae0451 — working tree under both interpreters and a detached
committed-tree worktree, all exit 0 with zero FAIL lines (numbers banked in
state/evidence/LEDGER-FIX-CANARY-DEP-EDGE-001/gates.log).

## Protected paths (untouched by this card)

- state/evidence/FIX-M1-CANARY-P34-P36-001/verdicts.jsonl — untouched.
- FIX-M1-CONTENT-RU-001 task-state entry — untouched (blocked status stays).
- tools/validate_handoff.py — untouched.
- Sibling dirty WIP (scripts/ux-live-walk.py, state/evidence/WORD-TIMING-001/*,
  state/evidence/ADVERSARIAL-UX-2026-12-15/) — untouched and unstaged.

## Ledger record for this card

ROADMAP entry (required_for_desktop_1_0 false, paired into
execution_scope.optional_tasks) + task-state done entry + KANBAN done row +
this notes contract, in a single chore(ledger) commit.