# Verdict — REVIEW-UX-ADDFORM-FEEDBACK-001

Reviewed: code b017c514 (fix, apps/desktop/src/words.tsx +
mywords-add-hint.test.tsx + evidence + close-out ledger lines) and ledger
registration 99ceba89 (contract notes + ROADMAP).

- **SPEC: PASS** — the diff does exactly what the frozen contract asked:
  pointerdown on the disabled submit's row and IME-guarded Enter in any
  add-form field reveal the inline `role="status"` hint naming the missing
  required field, `aria-describedby` wired while shown, typing clears it,
  vitest pins the transitions red-at-HEAD→green, existing add-form tests
  green (reviewer re-ran: 6 files / 43 tests, tsc clean, copy audit 0).
  Ledger registrations in the code commit are ledger-only; the
  UX-JARGON-SWEEP-001 carve-out was honored (verified absent; landed in
  e38ee4ec). No behavior change beyond the hint + toggle-reset hygiene.
- **STANDARDS: PASS** with one minor defect.

## Defect list

| id | severity | defect | follow-up |
| --- | --- | --- | --- |
| S-D1 | minor | IME guard (`isComposing`) branch is contract-named behavior but unpinned by any test; happy-dom supports the pin (probe-verified) | FIX-UX-ADDFORM-IMEPIN-001 (board card, parent t_b527c61f) |

Details: spec.md (contract-by-contract), standards.md (gates + judgement
calls + observations).
