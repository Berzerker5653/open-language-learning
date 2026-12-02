# STANDARDS axis — UX-ADDFORM-FEEDBACK-001 (code b017c514, ledger reg 99ceba89)

Reviewed 2026-12-01 by board t_b527c61f against AGENTS.md and the
CODING_STANDARDS.md reviewer checklist.

## Verdict: PASS (one minor defect)

## A. Machine gates — named, independently re-run by the reviewer

| Gate | Lane claim (gates.log) | Reviewer re-run |
| --- | --- | --- |
| `tsc --noEmit` | clean | clean (TSC-OK, this review) |
| scoped vitest (6 add-form-adjacent files) | 6 files / 43 tests passed | 6 files / 43 tests passed (this review; words.tsx byte-identical to the commit's lineage — `git diff HEAD -- apps/` empty) |
| red-at-HEAD discipline | new test 3 failed / 1 passed at 15ef3f82 (ancestor verified), green after | `vitest-red-at-head.log` present, failure assertions match the contract transitions |
| `prettier --check` / `eslint` on touched files | clean | not re-run (lane log; no red-flagged output) |
| `tools/audit_learner_copy.py` | 0 findings | 0 findings (this review) |
| Ledger: `validate_handoff.py` | not run by this lane | not re-run — see S-note below |

## B. Judgement calls

- **Commit/ledger hygiene — met.** Contract registration is its own commit
  (99ceba89: notes + ROADMAP only, no product code). The fix commit b017c514
  carries its own close-out ledger lines (`state/task-state.json`,
  `tasks/KANBAN.md`) — verified ledger-only, no product code smuggled into
  ledger paths. ROADMAP registration includes read_first + acceptance and the
  execution_scope list. KANBAN.md row updated (CLOSED 2026-12-01, board
  t_ccd87c1c). task-state evidence paths (`state/notes/UX-ADDFORM-FEEDBACK-001.md`,
  `state/evidence/UX-ADDFORM-FEEDBACK-001/gates.log`) are real committed files.
- **Commit message honesty — met.** Asserts only verifications that ran; the
  4th test being a no-op guard green even unpatched is disclosed in gates.log
  rather than hidden.
- **Out-of-scope additions — met.** The UX-JARGON-SWEEP-001 copy WIP found in
  the tree was honestly carved out (gates.log scope note) and verified absent
  from the commit; it landed later in its own lane commit e38ee4ec. The only
  extra behavior is the disclosure-toggle hint reset — in-spirit hygiene, not a
  smuggled feature.
- **A11y semantics land with the component — met.** `role="status"` hint
  rendered in-place next to the required input; `aria-describedby` attached to
  the input only while the hint exists (no dangling reference). Not bolted on.
- **Tests assert behavior, not trivia — met.** Hint text, aria-describedby
  value, `btn.disabled`, and `addCalls` through a draft-holding host mirroring
  App wiring.
- **Scope-trust / evidence integrity — met.** No history rewrites; evidence
  appended, not edited.

## Observations (not defects of this card)

- The ADVERSARIAL-UX-2026-11-29/30 evidence dirs and harness scripts remain
  untracked pass-session WIP; gates.log declares this honestly. The finding's
  raw audit JSON is therefore not yet in repo history — ownership belongs to
  the nightly-pass session, not this lane.
- `validate_handoff.py --require-explicit-ledger-records` was not recorded in
  this lane's gates.log. The task-state entry is well-formed and evidence
  paths resolve; noted for the schemas CI job rather than as a lane defect.

## Defects

- **S-D1 (minor, test-tree sweep completeness):** the IME guard
  (`!e.nativeEvent.isComposing`) is a contract-named behavior ("IME-confirm
  Enters are not submit attempts") but no test pins it — an Enter keydown with
  `isComposing: true` on an empty-surface form must NOT reveal the hint, and
  nothing asserts that. Verified feasible: happy-dom honors `isComposing` in
  `KeyboardEvent` init (reviewer probe, 1 passed). Fix: one additional test in
  `apps/desktop/src/mywords-add-hint.test.tsx`.
