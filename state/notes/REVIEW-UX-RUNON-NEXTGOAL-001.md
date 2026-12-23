# REVIEW-UX-RUNON-NEXTGOAL-001 — method contract

Two-axis Pocock review pairing of `UX-RUNON-NEXTGOAL-001` (board `t_7c2ccd7f`,
closed 2026-12-21; card-first `8adb70b1`, ledger flip `232f3c85`, code
`69b0f01c`, base `5cad7c0c`, close `fb4effcd`). This card discharges the
OLDEST item of the recorded review debt (board `t_955d7400`). The reviewer
fixes NOTHING — defects spawn FIX cards the planner stocks.

## Axis A — SPEC

Question: does `git show 69b0f01c` do EXACTLY what the card asked — the Today
"Next up:" paragraph in `apps/desktop/src/home.tsx` puts a real separator
between the strong goal description and the band-gloss span (it shipped
glued: `...on sight.Getting started...`) — and nothing more, in exactly two
files (`home.tsx`, `home.test.tsx`)?

Method (different evidence source than the lane's self-report):

1. **Premise re-derivation from the base bytes.** `git show 5cad7c0c:home.tsx`
   read at the paragraph: is the node between `</PackText>` and
   `{goalBand ? (` genuinely a whitespace-only JSX child containing a newline
   (the JSX rule that DELETES it, not collapses it)?
2. **CSS exclusion re-derived independently.** Every `band-gloss` rule in the
   CSS tree located and read (`packages/ui/src/styles.css`), plus the `.meta`
   rule, to confirm no margin/padding/gap/white-space rule separates the runs
   on THIS surface — i.e. that the fix cannot have been a stylesheet edit.
3. **Census re-derivation beyond the lane's list.** Every `band-gloss` and
   every `Next up` renderer in `apps/` + `packages/` + `data-server/` read,
   PLUS a whole-app mechanical scan for the same gluing mechanism (a closing
   inline element at end of line followed by an expression child on the next
   line). A missed same-kind site is a finding.
4. **Pin non-vacuity re-run by the reviewer.** Scratch `--detach` worktree at
   `69b0f01c` (live tree never mutated) with `home.tsx` reverted to its base
   bytes, `npx vitest run src/home.test.tsx`. The reviewer's failing set must
   match the lane's banked set (one test, the three new assertions, the glued
   DOM in the `Received` line, the other in-file tests green).
5. **Minimality of the shipped separator, probe-tested.** The commit claims a
   literal JSX text space would die by the same stripping rule. Re-run that
   claim as a variant probe (literal trailing space at EOL) and contrast with
   the inline-space form (`</PackText> {goalBand ? (`) — which form renders the
   space decides whether `{" "}` is the minimal prettier-stable fix or an
   arbitrary one.
6. **Ledger prose cross-check.** Every number in the commit message, task-state
   record and `gates.log` (pin counts, suite counts, red-proof set) re-derived
   from git and from the reviewer's own runs, not from the lane's prose.

## Axis B — STANDARDS

- `AGENTS.md` + `CODING_STANDARDS.md` judgement list walked (tests assert
  learner-observable behavior not trivia; accessibility travels with the
  component — the run-on is also a screen-reader boundary; commit-message
  honesty: a commit may assert only verifications that actually ran; no
  out-of-scope additions).
- Commit/ledger hygiene: card-first `8adb70b1` precedes code `69b0f01c`; code
  and ledger in separate commits; `ROADMAP` card paired into
  `execution_scope.optional_tasks` (`required_for_desktop_1_0: false`);
  task-state `done` record with existing evidence paths; KANBAN row;
  no foreign ledger lines swallowed — `git diff` of `tasks/ROADMAP.yaml`,
  `state/task-state.json` and `tasks/KANBAN.md` across the lane's own commits
  adjudicated line by line.
- Test-tree hygiene: the WHOLE test tree (journeys included) grepped for pins on
  the `next-goal` / `band-gloss` / `Next up` surface — superseded, duplicating
  or contradicting assertions recorded.
- Gate integrity: the reviewer re-runs the lane battery personally at the tip
  with full un-piped logs (`npx tsc --noEmit`, full `npx vitest run` in
  `apps/desktop`, `npx eslint --max-warnings 0`, `npx prettier --check` on the
  two touched files, `python3 tools/validate_handoff.py
  --require-explicit-ledger-records`). No test or gate script edited, skipped
  or weakened.

## Evidence

`state/evidence/REVIEW-UX-RUNON-NEXTGOAL-001/`: `verdicts.md`,
`review-record.jsonl`, `battery-meta.log`, `tsc.log`, `vitest-full.log`,
`eslint.log`, `prettier.log`, `validate-tip.log`, `validate-close.log`,
`clean-control-vitest.log`, `red-proof-reviewer.log`,
`probe-literal-space-vitest.log`, `probe-inline-space-vitest.log`,
`spec-sweeps.log`, `ledger-hygiene.log`, `test-tree-sweep.log`,
`suite-count-reconciliation.log`.

## Outcome

PENDING at open — verdict recorded in the close commit.
