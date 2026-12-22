# REVIEW-FIX-JOURNEYS-CONTINUESESSION-DEDUPE-001 - verdicts

Reviewer lane (`default`, board `t_36f74a3b`), 2026-12-22. Reviewer fixes zero
product code and zero reviewed-lane ledger lines.

**Reviewed lane:** FIX-JOURNEYS-CONTINUESESSION-DEDUPE-001 (board `t_1519ebdd`;
card-first `cc3be63e`, code `b5d8b660`, close `ee56ba16`, base `460398fd`).

## OUTCOME: APPROVED (both axes) - 0 defects, 0 FIX cards, 3 observations

- AXIS A (SPEC): PASS - every shipped claim re-derived from git blobs at the
  named shas; nothing out of scope, nothing omitted.
- AXIS B (STANDARDS): PASS - card-first ordering measured, gate battery green
  at the reviewed tip in a reviewer-run scratch worktree, ledger diffs clean.

The reviewer proofs are a DIFFERENT ALGORITHM FAMILY from the lane's
(measure_dedupe.py: difflib unified diffs between the two pre-hoist copies,
base-time) - here: git-blob anchor + brace-depth block extraction with EXACT
list equality under a transform set declared up front (T1-T5, documented in
`verify_review.py`'s header), per-line indent asserts, and independently chosen
mutation pins. Full output: `verify.log`; raw logs banked beside this file.

## AXIS A - per-claim verdicts

| # | lane claim | reviewer datum | verdict |
| --- | --- | --- | --- |
| 1 | the two local `continueSession` bodies are byte-identical modulo one prose comment line | C1b: ru body (11 lines) == upperband body (10) + exactly that one comment line at body index 5 | CONFIRMED |
| 2 | the hoist is verbatim | C1a: shared signature == each old signature modulo `export `; C1c: shared body == ru old body, EXACT list equality; C1d: shared body == upperband old body with ONLY the T3 comment inserted at the asserted index | CONFIRMED |
| 3 | the abstention block was byte-identical and hoists verbatim | C2a: the two pre-hoist inline blocks byte-identical (11 lines); C2b: old block == helper body with per-line exact 2-space dedent (4-space call-site indent -> 2-space body indent), no other difference | CONFIRMED |
| 4 | third site `session.journey.tsx` measured out (unpinned `Next:`, truthiness end) | C5: contains `toContain("Next:")`, contains `toBeTruthy()`, zero references to either helper | CONFIRMED - the adjudication holds; folding it would have tightened that journey |
| 5 | two near-verbatim neighbours banked, NOT folded | C6: each block still inline exactly once per journey at the tip (nothing was folded here); C6b: assertion lines identical modulo the sentence-constant token (`RU_SENTENCE`/`J1`) | CONFIRMED - see OBS-2 on the prose nuance |
| 6 | census ru 43->35, upperband 50->42, harness 0->8; lines 215->191, 344->322, 2977->3026; three-file total 93->85 | C4 all six counts + the 93->85 total reproduce exactly from the blobs | CONFIRMED |
| 7 | negative control: flipping either shared pin reddens BOTH journeys; bridge-verb mutants fail on each journey's own verb | M1 (mastery-FOOTNOTE string flipped): both journeys red. M2 (Lesson-absence `toBeNull` flipped to `not.toBeNull`): both red. M3 (ru call-site verb -> MUTANT): ru red only, expected-string proves the helper pinned `Next: MUTANT-VERB` from the ru call site while upperband stayed green. M4 (upperband verb -> MUTANT): upperband red only. All four in a `--detach` worktree at `b5d8b660`, live tree untouched | CONFIRMED INDEPENDENTLY - different pins than the lane flipped (lane: `aligner-unavailable` string, `Next: ${nextVerb}` template) |
| 8 | no out-of-scope addition, no weakened assertion | C7: exactly two new harness exports, signatures `(app: Mounted, nextVerb: string)` / `(speaking: HTMLElement)` - no behavior param invented; C7b: the only new import line is `import { expect } from "vitest";`; C8: `it(` count 3==3, no test deleted (my full run: 775 tests, lane's count identical); C9: each of the four pin/guard strings moved from exactly-two-journey-copies to exactly-one-helper-copy | CONFIRMED |

Assertion-strength note (the "shared helper pinning one journey value instead
of per-journey values" risk): the param `nextVerb` IS the per-journey value;
M3/M4 prove each journey's pin evaluates its own verb at runtime (ru saw
`Next: Write it`, upperband saw `Next: Listen`). Every other pin is a literal
that was byte-identical between the journeys pre-hoist (C1b/C2a), so sharing it
is exactly the duplication removal, not a loosening.

## AXIS B - STANDARDS

- (a) Card-first ordering: `cc3be63e` (03:28:32) predates `b5d8b660`
  (03:31:02); code and ledger are separate commits; close `ee56ba16` separate.
  `git show --name-only b5d8b660` = exactly the three journeys files.
- (b) Shared pins carry the old assertion shape: exact list equality (C1c/C2b)
  is the proof - every matcher, selector, expected string, error message and
  timing line in the helper equals the pre-hoist line byte-for-byte.
- (c) Gates re-run personally at `b5d8b660` in a scratch worktree (node_modules
  symlinked AFTER `git diff b5d8b660 HEAD -- packages pnpm-lock.yaml
  package.json apps/desktop/package.json apps/desktop/tsconfig.json
  apps/desktop/vite*.config.ts apps/desktop/vitest.config.ts
  eslint.config.js` measured EMPTY, so the farm is byte-equivalent):
  `npx tsc --noEmit` exit 0; `npx vitest run` (apps/desktop) exit 0,
  **88 files / 775 tests passed** (identical to the lane's after-count);
  `npx eslint --max-warnings 0` on the 3 touched files exit 0;
  `npx prettier --check` same files exit 0; `npx vite build -c
  vite.history-harness.config.ts` exit 0; `npx vite build -c
  vite.mobile-harness.config.ts` exit 0. Full logs: `gates-*.log`.
- (d) Ledger hygiene: foreign-line-deletion audit re-run - `cc3be63e`:
  ROADMAP 0, task-state 1 (file-level `updated` date only), notes 0;
  `ee56ba16`: every removed line belongs to the lane's own record (the 1
  ROADMAP deletion is the lane's own documented acceptance-wording CORRECTION,
  the 1 KANBAN deletion its own flipped row, the 5 task-state deletions its own
  entry's ready->done fields). `state/task-state.json` evidence paths for the
  card exist as written (`gates.log`, `measurement.md`, notes). No test deleted
  or re-pinned downward anywhere in the reviewed range (C8 + 775/775 re-run +
  lane's 775->775 with identical before/after).

## Observations (documentation-level; no FIX card required, planner may fix-or-waive)

- **OBS-1 - "one call each" is precise only for the abstention helper.** The
  commit message of `b5d8b660` ("consume the shared helpers (one call each,
  same call sites)"), the task-state DONE note ("consume them with one call
  each"), and the planner's card-body summary carry this phrasing. Measured:
  each journey has **2** `continueSession(app, ...)` call sites at BOTH
  `460398fd` and `b5d8b660` (ru: `"Write it"`, `"Say it aloud"`; upperband:
  `"Listen"`, `"Say it aloud"`; call sites byte-identical across the hoist) and
  **1** `expectSpeakingAbstention(speaking);` call. The "same call sites" half
  is fully true and the material claims (verbatim hoist, behavior equivalence)
  are unaffected; only the count phrasing overstates.
- **OBS-2 - the dictation-check neighbour's "differ only by each journey's
  sentence constant" is true of the assertion lines; the surrounding comments
  diverge in wording** (ru's Sweep-finding-23 comment is 4 lines, upperband's
  2 - dump in `verify.log` §C). The lane's hedge ("near-verbatim") covers this;
  relevant if a future ARCH-HOTSPOT folds the block - it will have to pick one
  comment text.
- **OBS-3 - worktree hygiene note for later reviewers:** the live tree carried
  the planner's uncommitted 2026-12-22 KANBAN.md block at run start; the
  planner committed it as `6fb37e8a` mid-run; it was never touched by this
  lane.

## Files in this evidence dir

- `verdicts.md` (this file) · `verify.log` (assembled re-runs and probes) ·
  `review-record.jsonl` (schema `schemas/v0.2/review-record.schema.json`)
- `verify_review.py` (committed reviewer SPEC proof runner - rerunnable) ·
  `mutation_probes.py` (committed reviewer negative-control runner - run ONLY
  in a scratch worktree)
- raw logs: `gates-summary.log`, `tsc.log`, `vitest-full.log`, `eslint.log`,
  `prettier.log`, `build-history.log`, `build-mobile.log`,
  `review-probe-spec.log`, `review-probe-mutations.log`,
  `M1-footnote-pin-flip-vitest.log`, `M2-lesson-absence-pin-flip-vitest.log`,
  `M3-ru-call-site-verb-vitest.log`, `M4-upperband-call-site-verb-vitest.log`,
  `ledger-audit.log`, `validate-ledger-open.log`
