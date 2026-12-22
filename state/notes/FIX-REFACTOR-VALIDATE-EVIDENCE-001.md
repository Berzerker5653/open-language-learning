# FIX-REFACTOR-VALIDATE-EVIDENCE-001 — close the 3 evidence/ledger defects from REVIEW-REFACTOR-VALIDATE-TESTS-001 (contract)

Board: t_73b36783. Reviewer card: t_d643d04f (CHANGES-REQUESTED, verdicts in
`state/evidence/REVIEW-REFACTOR-VALIDATE-TESTS-001/verdicts.md`). Reviewed lane:
REFACTOR-VALIDATE-TESTS-001 (t_7b79f7e0, code `3020523c`, close `f0514430`, base `dede8884`).
Scope: DOCS/PROOF/LEDGER ONLY — zero product code, zero pack data.

## Defects and repairs (verbatim contract)

1. The shipped close prose claims "74/74 byte-identical segment multisets", but the lane's
   committed proof runner `state/evidence/REFACTOR-VALIDATE-TESTS-001/verify_split.py` re-run
   at `3020523c` prints 74 before / 61 after and VERDICT FAIL exit 1 (its line-19 matcher never
   matches the `pub fn` / `pub const` re-exported items). REPAIR: make the runner pub-aware —
   match `pub fn`/`pub const` starts and normalize exactly one leading `pub ` keyword on the
   item-declaration line (documented visibility change); report "byte-exact X + modulo-pub Y".
   Re-run green at the shipped tree (detached worktree at `3020523c`, which is byte-identical
   for `crates/langpack/tests/` to HEAD — 0 touching commits). Append a dated CORRECTION block
   to the immutable `gates.log` (earlier sections keep their wrong wording, visible above).
   Patch LIVE prose (task-state notes + KANBAN close row) to "61 byte-exact + 13 modulo the
   documented pub visibility keyword".
2. `after-tests.txt` banks 55 names (adds fixture builders `copy_tree`, `pack_with_unit`,
   `transfer_scenario`, not `#[test]` fns) vs the claimed 52; the 52/52 name-set claim itself
   HOLDS (reviewer-verified). REPAIR: regenerate the banked name artifact so it banks exactly
   the 52 `#[test]` names (diff against `before-tests.txt` empty); note in the same CORRECTION block.
3. `tools/validate_handoff.py --require-explicit-ledger-records` is RED at HEAD with both FAIL
   lines owned by the REFACTOR lane. REPAIR: (a) ROADMAP `read_first` repoint the deleted
   `crates/langpack/tests/validate.rs` → `crates/langpack/tests/validate_schema.rs`;
   (b) add the structured `evidence` array to the done task-state entry pointing at existing
   files (prose strings fail the validator). This makes the "FAIL set == base, the 2 REFACTOR-lane
   records" sentence disappear from every later lane's gate log.

## Gate integrity

- The runner fix is explicitly ordered by the reviewer verdict (the matcher bug is the defect);
  it normalizes ONLY the single added `pub ` keyword on the declaration line — every other byte
  stays under the byte-exact multiset check. No gate weakened beyond the card's named change.
- `gates.log` immutable: append-only CORRECTION block. `verify_split.py` and `after-tests.txt`
  edits are the card's named deliverables.
- Ledger edits touch only this card's records + the REFACTOR lane's records named above
  (patch-anchor rule; `git diff tasks/ROADMAP.yaml tasks/KANBAN.md state/task-state.json`
  must show no foreign hunk). `tasks/KANBAN.md` carries foreign uncommitted WIP at lane open —
  work the KANBAN edits via a HEAD worktree + `git update-index --cacheinfo` and mirror the
  hunks onto the dirty copy; never commit the foreign rows.

## Gates (this card)

- `python3 tools/validate_handoff.py --require-explicit-ledger-records` exit 0 at final tree
  under system python3 AND `.venv/bin/python`.
- fixed `verify_split.py` exit 0 run against a detached worktree at `3020523c`.
- `after-tests.txt` diff vs `before-tests.txt` empty; `wc -l` = 52.
- evidence: this dir `state/evidence/FIX-REFACTOR-VALIDATE-EVIDENCE-001/` (verify-split-rerun log,
  validate-handoff before/after logs, gates.log).
- SIM: harness/tooling change (proof runner + banked artifact) → one entry in `~/.hermes/sim/lts.md`.

## Resume recipe

Run 1: card-first ceremony committed (ROADMAP entry + optional_tasks pairing, task-state entry
status in_progress + active_task, KANBAN row, this contract). Remaining, in order: fix runner →
worktree at 3020523c → green rerun banked → regenerate after-tests.txt → CORRECTION block on the
lane gates.log → prose/ledger patches (task-state notes wording, KANBAN row wording, ROADMAP
read_first, task-state evidence array) → both-interpreter vh green → ledger close commit +
KANBAN CLOSED row (worktree procedure) → SIM entry → kanban_complete.
