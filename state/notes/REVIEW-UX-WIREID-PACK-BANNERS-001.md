# REVIEW-UX-WIREID-PACK-BANNERS-001 — method contract

Two-axis Pocock review pairing of `UX-WIREID-PACK-BANNERS-001` (board
`t_b189b9ee`, closed 2026-12-21; card-first `30ad8d93`, ledger flip `b494f48d`,
code `0fe382a5`). This card discharges the OLDEST item of the recorded review
debt (board `t_707173ed`). The reviewer fixes NOTHING — defects spawn FIX cards
the planner stocks.

## Axis A — SPEC

Question: does `git show 0fe382a5` do EXACTLY what the card asked — the install
CANCELLED/FAILED banners and the claims-block `aria-label` name the pack by its
human display name (installed first, catalog second, plain copy when the id is
unknown), never the raw wire id, plus the measured same-kind sibling (the
install receipt) folded — and nothing more?

Method (different evidence source than the lane's self-report):

1. **Census re-derivation, independent of the lane's list.** Static sweep of
   every prod file under `apps/` + `packages/` (91 test files excluded, 111 prod
   files scanned) for interpolations of a pack identifier (`pack_id` /
   `packId`), plus a TSX-rendered subset (JSX text, `aria-label`, `title`).
   Compare against the 4-site census banked in
   `state/notes/UX-WIREID-PACK-BANNERS-001.md`; flag missed sites and
   out-of-scope additions.
2. **Scope guard re-check.** `git diff -w --ignore-blank-lines 0fe382a5^
   0fe382a5 -- language.tsx` to strip the prettier re-indent of the claims block
   and read only the semantic changes — the claims heading
   `What this pack claims ({c.version})` must be byte-identical.
3. **Re-pin vs delete.** `git show 0fe382a5 -- language.test.tsx | grep -E '^-[^-]'`
   — the deleted-assertion set is the machine answer to "were the superseded pins
   re-pinned or deleted?"
4. **Pin non-vacuity (red proof) re-run by the reviewer.** Scratch `--detach`
   worktree at HEAD (live tree never mutated) with `language.tsx` replaced by its
   pre-fix bytes (`git show 0fe382a5^:...`), `npx vitest run src/language.test.tsx`.
   The reviewer's failing set must match the lane's banked set exactly.
5. **Ledger prose cross-check.** Every number in the commit message / task-state /
   KANBAN row (pin counts, suite counts, red-proof set) re-derived from git and
   from the reviewer's own run, not from the lane's prose.

## Axis B — STANDARDS

- CODING_STANDARDS.md section-B checklist walked (behavior-not-trivia tests,
  accessibility lands with the component, out-of-scope additions, commit-message
  honesty: a commit may assert only verifications that actually ran).
- Commit/ledger hygiene: card-first precedes code; code and ledger in separate
  commits; task-state record with existing evidence paths; ROADMAP card paired
  into `execution_scope.optional_tasks` (`required_for_desktop_1_0: false`);
  KANBAN row; `python3 tools/validate_handoff.py --require-explicit-ledger-records`
  exit measured at tip.
- Test-tree hygiene: the WHOLE test tree (journeys included) grepped for
  assertion lines pinning the old raw-id surface, and re-pinning proven to have
  happened in the same commit (the deleted-assertion set must land in `0fe382a5`).
- Gate integrity: the reviewer re-runs the lane battery personally at the tip
  with full un-piped logs (`npx tsc --noEmit`, full `npx vitest run` in
  `apps/desktop`, `npx eslint --max-warnings 0`, `npx prettier --check` on the
  touched files). No test or gate script edited, skipped or weakened.

## Evidence

`state/evidence/REVIEW-UX-WIREID-PACK-BANNERS-001/`: `verdicts.md`,
`review-record.jsonl`, `summary.txt`, `reviewer-sweeps.log`,
`red-proof-reviewer.log`, `tsc.log`, `vitest.log`, `eslint.log`, `prettier.log`,
`gates-summary.txt`, `validate-tip.log`.

## Outcome

APPROVED both axes. 0 blocking defects, 0 FIX cards from this card's own scope,
3 non-blocking observations (OBS-1 ledger prose overstates the re-pin count by
one; OBS-2 a same-kind raw-id leak of a DIFFERENT identifier — the Settings
speech-model status sentence — sits outside the census method and is proposed as
its own card; OBS-3 the same class reaches learner copy through engine error
strings that embed the pack id — proposed as its own card). Reviewer fixed
nothing.
