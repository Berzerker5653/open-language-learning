# FIX-M1-CANARY-LEDGER-PREREQ-001 — lane notes (ledger-repair contract)

Board `t_5894c4f6`, child of REVIEW-FIX-RU-LEX-FORMS-GAP-CLOSE-001 (`t_1963fb31`).
Filed by the reviewer when the two-axis review of FIX-RU-LEX-FORMS-GAP-CLOSE-001
found the out-of-scope pre-existing validate_handoff red at HEAD. Lane tier:
validate_handoff only (ledger-only lane — no cargo/tsc legs, no content/audio,
no GPU).

## Defect (measured by the reviewer, re-confirmed at run start)

`tools/validate_handoff.py --require-explicit-ledger-records` exits 1 at HEAD
`9aaecea0` with exactly one FAIL:

    FAIL task-state: FIX-M1-CANARY-P34-P36-001 has incomplete prerequisite FIX-M1-CONTENT-RU-001

Reviewer isolation (detached worktrees, direct exit codes): exit 0 at `684058c0`
(forms-gap ledger close), exit 1 INTRODUCED by canary close `b96dafdc`
(2026-12-16), exit 1 at `e1c36551`..HEAD, same single FAIL. The red poisons
every lane's gate battery; already flagged on `t_868ecd22` (comment 2026-12-16
16:50) and re-flagged by the GENERATOR-LEXEME-WALK lane — that card is DONE, so
no worker owned the fix until this card.

## Mechanism

tools/validate_handoff.py lines 399-402: every task-state entry whose status is
ready/in_progress/review/done/retryable must have all of its ROADMAP
`dependencies` at status done. FIX-M1-CANARY-P34-P36-001 closed `done` on the
owner's round-5 audio verdicts (p34-r5 GOOD no-comment @
2026-12-16T16:05:10-0700, verdicts.jsonl; p36 GOOD banked round-4), but its
ROADMAP entry still carried the planning edge `dependencies:
[FIX-M1-CONTENT-RU-001]`, and FIX-M1-CONTENT-RU-001 has been `blocked` since
2026-11-27 on an owner decision (accept the 123/150 sim as the content-lane
close with the >=150 pacing target on the engine lane, or re-scope; its content
work is at its proven ceiling per its gates.log CEILING CONCLUSION).

## Adjudication (the card's recommended default, applied verbatim; dated 2026-12-16)

DROP the stale edge: ROADMAP `dependencies: []` for FIX-M1-CANARY-P34-P36-001,
with the dated note at the edit site. Rationale: the owner-approved canary close
supersedes the planning/ordering edge. The edge was a planning artifact from
when the canary was expected to ride the content lane's close; the canary
instead closed on its own owner verdicts, and its shipped content-parity rows do
not depend on CONTENT-RU-001's remaining owner decision.

Load-bearing check (measured, not assumed):

- No other ROADMAP card lists FIX-M1-CANARY-P34-P36-001 as a dependency (grep at
  this HEAD) — dropping its outgoing edge orphans nothing downstream.
- The canary's close basis is the owner verdicts (verdicts.jsonl round-5 + the
  task-state done entry), not CONTENT-RU-001's completion.
- Removing an edge cannot create a cycle; the canary is
  required_for_desktop_1_0: false, so the REL-001 release-path gating is
  unaffected.

NOT done (the card's guardrails):

- No owner canary verdict reverted or rewritten.
- FIX-M1-CONTENT-RU-001 NOT reopened, NOT restatused — its blocked status and
  owner decision stay open for the planner/owner.
- No content, audio, manifest or code change anywhere.

The alternative branch (reconcile CONTENT-RU-001's status) requires owner input;
the card forbids guessing, and the measurement above shows the edge is not
load-bearing, so the default applies without owner input. Had the edge been
load-bearing, the card required blocking needs_input instead.

## What changed

- tasks/ROADMAP.yaml: canary card `dependencies: [FIX-M1-CONTENT-RU-001]` → `[]`
  with the dated inline note; new ROADMAP card for FIX-M1-CANARY-LEDGER-PREREQ-001
  (required_for_desktop_1_0: false) appended at the end of the tasks list and
  prepended into execution_scope.optional_tasks in the same commit.
- state/task-state.json: done entry for FIX-M1-CANARY-LEDGER-PREREQ-001
  (evidence = state/evidence/FIX-M1-CANARY-LEDGER-PREREQ-001/gates.log +
  adjudication.md); updated_at bumped. Canary and CONTENT-RU-001 entries
  untouched (byte-compare proof in gates.log).
- tasks/KANBAN.md: done row added.

## Gates (lane tier: validate_handoff only)

Before exit 1 (single FAIL, 14623 data files) / after exit 0 (HANDOFF VALIDATION
PASSED, working tree) / post-ledger-commit re-run of the committed tree (main
tree + detached worktree at the ledger sha). All recorded with direct exit codes
in state/evidence/FIX-M1-CANARY-LEDGER-PREREQ-001/gates.log.

Protected-path proof (acceptance 2): git diff of
state/evidence/FIX-M1-CANARY-P34-P36-001/verdicts.jsonl = empty; the
CONTENT-RU-001 task-state entry byte-identical before/after; the only deletion
lines in the ledger diff are the canary dependencies line + the updated_at line.