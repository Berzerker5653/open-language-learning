# REVIEW-FIX-JOURNEYS-CONTINUESESSION-DEDUPE-001

Two-axis (Pocock SPEC + STANDARDS) review pairing of
FIX-JOURNEYS-CONTINUESESSION-DEDUPE-001 (board `t_1519ebdd`; card-first
`cc3be63e`, code `b5d8b660`, close `ee56ba16`, base `460398fd`). Board card
`t_36f74a3b`, lane `lts`, worker profile `default`. Reviewer role: verdicts and
proofs only - this lane fixes ZERO product code and ZERO ledger lines of the
reviewed lane.

## What gets re-derived (self-report is not evidence)

The lane claimed: two byte-identical local `continueSession` copies + the
byte-identical speak-formative abstention block hoisted VERBATIM into
`apps/desktop/src/journeys/harness.tsx` as exported `continueSession(app,
nextVerb)` + `expectSpeakingAbstention(speaking)`; both journeys consume them
(claimed "one call each"); the third site (`session.journey.tsx`) and two
near-verbatim neighbours measured and kept OUT; census ru 43->35,
upperband 50->42, harness 0->8; line counts 215->191 / 344->322 / 2977->3026;
shared-pin flips redden both journeys; FE battery green at the tip.

## Reviewer method (declared up front)

- **Different algorithm family than the lane's.** The lane's
  `measure_dedupe.py` anchors the two PRE-hoist copies and banks difflib
  unified diffs (pair-to-pair, base-time). The reviewer proof
  `verify_review.py` instead extracts each block from GIT BLOBS at named shas
  via anchor + brace-depth matching and asserts EXACT list equality of the new
  helper against EACH old copy under a declared transform set (no diff
  library, no fuzz, no line-number constants):
  - T1 `export ` prefix on both signatures;
  - T2 new doc-comment blocks above the signatures (prose, outside bodies);
  - T3 the shared copy keeps ru-modality's one in-body comment line
    (upperband's old copy lacks it) - insertion asserted at its exact index;
  - T4 abstention block dedented EXACTLY 2 spaces per line, asserted
    line-by-line (never min-common-indent);
  - T5 inline block replaced by one call line + one comment line at the
    unchanged call site.
- **Negative control re-run independently** in a `--detach` scratch worktree
  at `b5d8b660` (live tree never mutated): this reviewer flips DIFFERENT pins
  than the lane flipped - the mastery-FOOTNOTE string and the Lesson-card
  absence assertion in the shared helpers (each must redden BOTH journeys),
  plus each journey's own call-site verb (each must redden ONLY its own
  journey, proving the `nextVerb` param pins per-journey values). The clean
  control is the reviewer's own full-suite pass at the same tip.
- **Gates re-run personally at the reviewed tip** (worktree, `node_modules`
  symlinked AFTER measuring zero dependency-surface drift over
  `b5d8b660..HEAD`: packages/, pnpm-lock.yaml, package.json files, tsconfig,
  vite/vitest/eslint configs - diff empty).

## Ledger decision bank

- KANBAN row: the planner's 2026-12-22 stocked row for this card is COMMITTED
  (planner pass `6fb37e8a`) - this review flips it at close, no foreign WIP
  involved. (An earlier planner WIP block sat uncommitted at run start; it was
  committed mid-run by the planner, `git status` verified clean before the
  close patch.)
- Outcome vocabulary per review-record.schema: approved / approved-with-notes
  / changes-requested. Observations that do not touch product code or material
  claims are OBS entries, not defects (001-C precedent: approved + OBS).
- This card pairs `required_for_desktop_1_0: false` into
  `execution_scope.optional_tasks` exactly once.
