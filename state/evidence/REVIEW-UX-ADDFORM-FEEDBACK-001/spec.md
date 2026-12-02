# SPEC axis — UX-ADDFORM-FEEDBACK-001 (code b017c514, ledger reg 99ceba89)

Reviewed 2026-12-01 by board t_b527c61f against the frozen contract
`state/notes/UX-ADDFORM-FEEDBACK-001.md` and the finding evidence
`state/evidence/ADVERSARIAL-UX-2026-11-30/audit-1920x1080.json`
(`emptyRequiredPoke: {submitFound: true, disabled: true, explanationVisible: false}`).

## Verdict: PASS

| Contract requirement | Where satisfied | Verdict |
| --- | --- | --- |
| Press on disabled submit (wrapper handler, not the button's own click) reveals inline hint | `words.tsx` `onPointerDown` on the `.btn-row` wrapper (line ~368); the row contains only the submit button — handler is scoped to the submit row, not the whole form | met |
| Submit keypress twin | form-level `onKeyDown` on `#mine-add-form`: `e.key === "Enter" && !e.nativeEvent.isComposing && p.draft.surface.trim() === ""` | met |
| IME-guarded | `!e.nativeEvent.isComposing` — IME-confirm Enters are not submit attempts | met (pin gap → S-D1, see standards.md) |
| Hint next to the required "Word or phrase" field, exact copy | `<p role="status" id="mine-surface-hint">Enter a word or phrase first.</p>` rendered directly after `#mine-surface` | met |
| `role="status"` | present on the hint element | met |
| `aria-describedby` linking hint to required input | conditional spread on `#mine-surface` — attribute present only while the hint is shown (correct AT semantics) | met |
| Typing a word clears the hint | surface `onChange`: clears when `e.target.value.trim() !== ""` — whitespace-only keeps the hint, matching the disabled condition `p.draft.surface.trim() === ""` exactly | met |
| New vitest pins the transitions | `mywords-add-hint.test.tsx` (4 tests): pointer-poke reveal + aria-describedby, Enter reveal, quiet when field has text, clear-on-type + enabled submit adds (addCalls==1 through a draft-holding host mirroring App wiring). Red at HEAD: 3 failed / 1 passed (`vitest-red-at-head.log`; the 4th is the no-op guard, honestly labeled in gates.log) | met |
| Existing add-form tests stay green | reviewer re-ran independently at the current tree (words.tsx byte-identical to b017c514 lineage for this surface): `vitest run` over the 6 add-form-adjacent files = 6 files / 43 tests passed; `tsc --noEmit` clean | met |
| Evidence: contract file + gates.log | both committed in the lane; gates.log additionally carries the live serve re-audit with the finding's own harness: `explanationVisible false → true` (`postfix-serve-audit/audit-1920x1080.json` line 247) | met |

## Out-of-scope / behavior-change audit

- **Ledger registrations ride in the code commit** (`state/task-state.json`,
  `tasks/KANBAN.md`): verified ledger-only — no product code smuggled into
  ledger paths and no ledger path hides behavior change. The contract
  registration itself is a separate prior commit (99ceba89: notes +
  `tasks/ROADMAP.yaml` only).
- **UX-JARGON-SWEEP-001 carve-out honored**: gates.log declared the
  "Nothing mined yet." → "Nothing here yet." copy WIP excluded from this
  commit. Verified: `git show b017c514 -- apps/desktop/src/words.tsx` contains
  zero "Nothing" lines; the copy landed later in its own lane commit e38ee4ec.
- **Only behavior addition beyond the hint**: the disclosure toggle click now
  also resets `missingSurface` (hint cannot leak across close/reopen). In the
  spirit of the fix, not a smuggled feature.
- **No change to the submit's disabled condition, add path, or any other
  panel behavior** — diff is 38 lines in words.tsx, all hint-related.

## Omissions

None against the contract's acceptance list. (The IME-guard branch's missing
test pin is tracked as S-D1 on the STANDARDS axis.)
