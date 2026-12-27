# REVIEW-FIX-PNPM-BIN-SHIM-POISON-GUARD-001 - VERDICTS

**AXIS A (SPEC): PASS**
**AXIS B (STANDARDS): PASS**
**Overall: APPROVE**
**Blocking defects: 0**
**FIX cards required: 0**

## Measured scope

Reviewed base `20949910`, card-first ceremony `03693a02`, implementation
`975e2ff4`, evidence close `51fc26c1`, and addendum `4d747090`. The
implementation commit has parent `03693a02` and changes exactly four files:
`tools/check-node-shims.py` (236 added lines),
`scripts/test_check_node_shims.py` (154 added lines), `scripts/ci.sh` (7 added
lines), and `.github/workflows/ci.yml` (6 added lines): 403 insertions total.
There are no changes under `apps/`, `packages/`, or `data-server/` in the
reviewed range. The ceremony, evidence, and addendum path sets are separate
from the implementation diff.

## AXIS A - SPEC

The guard is stdlib-only (`__future__`, `argparse`, `os`, `sys`) and contains no
write/remove/rename calls. Independent synthetic probes passed healthy quoted,
concatenated-relative, and symlink shapes; bare absolute missing and existing
outside-root targets; multiple offenders named together; unreadable entries;
symlinked `.bin` directories; subdirectories under `.bin`; and targetless
entries. The committed six-test suite passed under the repo venv, the CI-pinned
venv, PATH `python3`, and explicit `/usr/bin/python3` (Python 3.14.10).

The live read-only scan of `/home/hunter/game-dev/LTS` independently reproduced
38 `.bin` directories, 82 entries, 323 targets, and 0 problems with exit 0.

Both Python-leg enumerations contain the test. The inventory independently
reports 28 test files, 37 CI steps, 35 local steps, and drift 0. GitHub's live
step table for run `51950233539` is byte-identical to the committed excerpt:
step 19, `Run python scripts/test_check_node_shims.py`, is `completed success`,
and steps 20-37 also completed successfully in the `schemas` job. Thus the new
step was enumerated and executed, not merely inferred from a job conclusion.

The close-commit run was subsequently cancelled overall when the addendum was
pushed; this review does not claim that the whole run was green. The addendum's
own run `51951888989` at `4d747090` is `success`, and its schemas steps 17-20,
including the new step 19, are also `success`.

## AXIS B - STANDARDS

Commit epochs and path separation are intact. The parent task-state evidence
paths exist at `4d747090`; the review card's ROADMAP entry, optional-task
pairing, task-state record, notes contract, and KANBAN row are present. The
reviewed implementation and evidence commits are ancestors of `origin/main`.
`validate_handoff.py --require-explicit-ledger-records` exited 0 at `4d747090`.
The reviewer changed no implementation-lane files and spawned no FIX card.

## Observations (non-blocking)

- OBS-1: the parent's immutable `gates.log` has three trailing-whitespace lines
  reported by `git diff --check`, plus a blank line at EOF reported by
  `git show --check`. This is evidence log whitespace, not a code, test, or gate
  defect; the parent record was not edited, consistent with prior review precedent.
- OBS-2: commit `51fc26c1` has a `LEGACY-` prefix inside its evidence label.
  Commit `4d747090` appends a dated correction without rewriting shared history.
- OBS-3: run `51950233539` is now overall `cancelled`, although its `schemas`
  job and step 19 completed successfully. The addendum run `51951888989` is
  fully green; both facts are recorded to avoid overstating the close run.

No sim entry is needed: this review commits only ledger/evidence records and a
scratch probe, not production harness, config, skill, or tooling changes.
