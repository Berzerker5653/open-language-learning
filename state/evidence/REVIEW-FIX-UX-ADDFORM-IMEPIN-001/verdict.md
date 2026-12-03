# REVIEW-FIX-UX-ADDFORM-IMEPIN-001 — SPEC verdict

**VERDICT: PASS** — commit `bd661e13` does exactly what card t_2808d5c4 asked; the non-vacuity
requirement is proven twice over (lane evidence + independent reviewer probe).

Reviewed: `git show bd661e13` (parent contract: board t_2808d5c4, defect S-D1 of
REVIEW-UX-ADDFORM-FEEDBACK-001 verdict b3af6668). Reviewer run 2026-12-03.

## Contract, item by item

| Card requirement | Status | Evidence (quoted) |
| --- | --- | --- |
| "add one test to apps/desktop/src/mywords-add-hint.test.tsx" | MET | Diff adds exactly one `it` to that file: `it("treats an IME-confirm Enter as not a submit attempt", ...)` (test file lines 158-176). No other test added. |
| "with the add form open and surface empty, dispatch a keydown Enter with `isComposing: true` (bubbles) from a field" | MET | `mount({ ...emptyDraft, source: "ru.lesson.first" })` (form opened by the shared `mount` helper), then `new KeyboardEvent("keydown", { key: "Enter", isComposing: true, bubbles: true, cancelable: true })` dispatched from `#mine-surface`. Empty surface: `emptyDraft.surface === ""`; the pre-assert `expect(hint(h)).toHaveLength(0)` plus the mutation red below prove the hint is genuinely reachable and the empty state is real. |
| "assert the hint does NOT appear" | MET | `expect(hint(h), "an IME-confirm Enter is not a submit attempt").toHaveLength(0);` — `hint()` reads `[role="status"]` nodes matching /enter a word/i, the same helper every sibling test uses. |
| "no changes to words.tsx" | MET | `git show bd661e13 --stat`: touched files are the test file, gates.log, task-state.json, KANBAN.md, ROADMAP.yaml. `git log bd661e13..HEAD -- apps/desktop/src/words.tsx apps/desktop/src/mywords-add-hint.test.tsx` is empty — both files identical on main today; guard intact at words.tsx:315. |
| Test name must say "an IME-confirm Enter is not a submit attempt" | MET | Shipped name: "treats an IME-confirm Enter as not a submit attempt" — contains the mandated phrase. |
| CRITICAL non-vacuity: test FAILs if `!e.nativeEvent.isComposing` is removed | MET — PROVEN TWICE | (1) Lane proof in gates.log: "AssertionError: expected [ 'Enter a word or phrase first.' ] to have a length of +0 but got 1 — Tests 1 failed \| 4 passed (5)". (2) **Reviewer independent mutation probe 2026-12-03**: fresh `git worktree add --detach HEAD` (8db1fcfb, both pinned files byte-identical to bd661e13), guard stripped there (`!e.nativeEvent.isComposing &&` removed, the exact mutation gates.log names), `npx vitest run src/mywords-add-hint.test.tsx` → **exactly 1 failure, the new IME test only** ("1 failed \| 4 passed (5)", same AssertionError). Worktree removed; main tree untouched. The pin genuinely exercises the guard — no green no-op. |

## Out-of-scope additions: none

- The ROADMAP.yaml entry is a mechanical requirement of the card's own "Ledger close" protocol
  (`validate_handoff.py` FAILs task-state records with no ROADMAP id — "unknown task"), mirrors
  the parent card's registration style, and includes the mandatory `execution_scope.optional_tasks`
  pairing. Disclosed in commit message and gates.log. Reviewer re-ran
  `python3 tools/validate_handoff.py --require-explicit-ledger-records` → **PASSED** (exit 0).
- Header contract list item 5 documents the new pin in the file's existing convention — part of
  the test change, not scope creep.

## Omissions: none

Reviewer re-run of the full lane battery at current HEAD confirms the diff's claims verbatim:
scoped vitest **6 files / 44 tests green** with the new test named in the verbose run
("treats an IME-confirm Enter as not a submit attempt 3ms"); `npx tsc --noEmit` clean;
prettier + eslint clean on the test file.

## Follow-up cards for the planner

**None required.** Two documentation-level nits are recorded in standards.md; neither warrants a FIX card.
