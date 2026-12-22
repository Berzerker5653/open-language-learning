# REVIEW-REFACTOR-VALIDATE-TESTS-001

Two-axis (Pocock SPEC + STANDARDS) review pairing of
REFACTOR-VALIDATE-TESTS-001 (board `t_7b79f7e0`; ledger-open `b52c09d2`, code
`3020523c`, base `dede8884`, close `f0514430`). Board card `t_d643d04f`, lane
`lts`, worker profile `default`. Reviewer role: verdicts and proofs only - this
lane fixes ZERO product code and ZERO ledger lines of the reviewed lane.

## What gets re-derived (self-report is not evidence)

The lane claimed: the 1163-line `crates/langpack/tests/validate.rs` (52 tests)
split as a PURE MOVE into `validate_schema.rs` (14) / `validate_ids.rs` (23) /
`validate_gates.rs` (4) / `validate_graph.rs` (4) / `validate_media.rs` (1) /
`validate_audit_lexicon.rs` (1) / `validate_shipped_packs.rs` (5); families
assigned by which src check module emits the asserted diagnostic (map banked
pre-move in `state/evidence/REFACTOR-VALIDATE-TESTS-001/family-map.txt`);
shared fixture builders moved ONCE to `tests/common/mod.rs`, family-private
builders stayed with their family, pre-existing `copy_dir`/`copy_tree`
near-duplication kept verbatim both; 52 test names before == after (empty
set-diff); committed `verify_split.py` reports 74/74 byte-identical segment
multisets; gates green (`fmt --all --check`, `clippy -p lts-langpack
--all-targets -- -D warnings`, `test -p lts-langpack` 165 passed / 0 failed / 1
ignored identical to a base-`dede8884` before-run); `git show --name-status
3020523c` = only `crates/langpack/tests/` with two `explanation.rs` prose
pointers re-pinned.

## Reviewer method (declared up front)

- **Different algorithm family than the lane's.** The lane's `verify_split.py`
  segments by a line-start state machine (`starts` = lines beginning `#[test]`,
  `fn `, `const `; comment-header ownership resolved by backward scan) and
  compares byte-exact multisets. The reviewer proof (`verify_review.py`) is a
  brace-depth item extractor: each top-level item is one balanced `{...}`
  region at depth 0 (or one `const`/`use`/`mod` line group), its attached
  prefix = the contiguous run of `//`/`///`/`#[...]` lines immediately above it
  (no blank-line absorption), extracted from the base blob at `dede8884` and
  from the 8 after files at `3020523c` independently, then compared as
  multisets of exact item texts. A partitioning difference vs the lane is
  reconciled by CONTENT (difflib against the unmatched residue), never by
  moving content between files.
- **Census from a run.** The 52-name census and the 165/0/1 totals come from
  the reviewer's own `cargo test -p lts-langpack` run in a detached worktree at
  `3020523c` (full output banked, never piped through tail/head), and the same
  suite is re-run at the base `dede8884` for the before/after parity claim.
- **Family audit by emitter grep.** For every test, the asserted diagnostic
  codes/strings are extracted from its body and grepped into
  `crates/langpack/src/` to find the emitting module; per family the emitting
  modules are compared against the family name and the pre-move family map.
- **Scope from git.** `git show --name-status 3020523c` reproduced; the
  `explanation.rs` hunk read line-by-line to confirm prose-only.
- **Visibility check without workspace sweeps.** The `pub`/`allow(dead_code)`
  attrs in `tests/common/mod.rs` are proven test-scoped by file placement
  (integration-test crate only) + `git grep` that no `crates/**/src/**` file
  references `common`/`tests/`; no `--workspace` run.
- **Ledger hygiene.** The lane's two ledger commits' diffs to shared ledger
  files are checked to remove ONLY its own lines; task-state evidence paths
  verified to exist.

## Deliverables

`state/evidence/REVIEW-REFACTOR-VALIDATE-TESTS-001/`: `verdicts.md` (both axes
+ per-claim verdicts), `verify.log` (full re-runs and probes),
`review-record.jsonl`, raw gate logs, `verify_review.py`.

Outcome: approved / approved-with-notes / changes-requested. Defects get
file/line/failing-claim documentation; the planner files FIX cards.
