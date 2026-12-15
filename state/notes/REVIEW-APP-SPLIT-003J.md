# REVIEW-APP-SPLIT-003J - two-axis Pocock review (SPEC + STANDARDS)

Subject lane: APP-SPLIT-003J, story/reader wiring slice. Code 4f516103, evidence 0f566844, ledger 1825b5ae (all on main). Board t_802ce392 (done 2026-12-14 18:59 MST; run 1 timed out at the cap after the carve, run 2 shipped).

## Axis A - SPEC
- Frozen contract: state/notes/APP-SPLIT-003J.md + its ROADMAP acceptance block (read first).
- Check the diff does exactly that: the seven story/reader handlers behind StoryWiringDeps in app/story-wiring.ts, App.tsx keeps every hook + one delegating wrapper per handler; no drive-by refactors, no omissions (all 7 handlers + state slots accounted), nothing extra moved.
- Byte-identity is the claim to AUDIT, not to re-run blindly: re-derive against base sha 4f516103^ with a reviewer-written pass (dedent 2, destructure-drop relative to the body list, all three prettier destructure shapes) AND hand-verify at least one handler; the lane recorded proof 7/7 exact in state/evidence/APP-SPLIT-003J/pure-move-proof.txt.

## Axis B - STANDARDS
- AGENTS.md / CODING_STANDARDS.md conventions; commit/ledger hygiene: code/evidence/ledger trio separation; commit messages only assert gates that actually ran (no completed-tense claims); task-state evidence paths exist by the exact name.
- The 003J type-only-deps eslint-disable placement: directive inside the destructure block, above the flagged specifier only; no typeof deps.X rewrite deviation.
- Test hygiene: any pin the move superseded re-pinned in the SAME commit; vitest checkpoint log shows the new module's tests among the NAMES run (a filter measuring only old tests is non-evidence); tail-swallowed rc lines are non-evidence - logs must be unpiped.

## Output
state/evidence/REVIEW-APP-SPLIT-003J/ : verdicts.md (AXIS A / AXIS B, PASS or findings each with file/commit evidence), verify.log (independent proof pass + any gate re-runs), review-record.jsonl (schema-valid, hermes-default reviewer). Outcome: approved / approved-with-notes / changes-requested. Found defects: the reviewer fixes NO code - list each in verdicts.md and kanban_comment this card with a one-line FIX-card proposal; the planner creates them.
