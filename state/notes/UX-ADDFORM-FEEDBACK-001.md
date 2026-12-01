# UX-ADDFORM-FEEDBACK-001 — My Words add form: disabled submit is a silent dead end

Adversarial-UX pass 2026-11-29. Reproduced at both viewports (serve CDP
`emptyRequiredPoke`: `submitPoke: clicked-while-disabled`, `errorVisible: False`;
live-Xvfb poke shot `live-1920x1080` L2 + serve shots `*-16-after-empty-submit-poke`):
a first-timer types their word into the FIRST visible box only (or into the citation
box, which looks inviting and has no limit), presses "Add to my words", and the app
does nothing at all — no inline message, no toast, no aria-live. The only hint is that
the button looks muted.

This is the missing-feedback class, not taste: the control accepts a press and swallows
it with zero explanation.

## Mechanical fix

- In `apps/desktop/src/words.tsx` (form owner; field ids `mine-surface`/`mine-reading`/
  `mine-gloss`/`mine-source`): when the form is invalid, a press attempt (pointer-down
  on the disabled-control wrapper, or submit keypress) shows an inline hint next to the
  required "Word or phrase" field: "Enter a word or phrase first." with `role="status"`.
  Implementation must not rely on the disabled button's own click event (disabled
  buttons swallow clicks) — put the handler on a wrapper span or keep the button
  enabled and validate on submit.
- Add `aria-describedby` linking the hint to the required input.

## Acceptance

- vitest: new test drives the mounted form — press with empty required → hint appears;
  type a word → hint clears and submit adds the word; existing add-form tests stay green.
- `npx tsc --noEmit` green, `npx vitest run` scoped green.
- Evidence: this file + gates.log.
