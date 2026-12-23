# FIX-UX-INSTALL-SELECT-DEADEND-001 — contract

## Provenance

Card comes from the 2026-12-22 adversarial UX sweep (cron `lts-ux-sweep`, job
`172669da5894`); the sweep archive is banked at
`state/evidence/UX-ADVERSARIAL-2026-12-22/` (evidence commit `39d64595`,
landed **first**, before any product code, per the card's time-critical step
0). This card = the install/Continue dead end.

## Environment incident (disclosed honestly)

This run's first ~1.5h of commands executed against a **phantom view** of the
repo — a different checkout whose git origin pointed at
`Grimmerium/openlanguage-trainer` instead of the real
`Berzerker5653/open-language-learning`. Nothing from that window landed in the
real repo: the first sweep-archive commit there (a `74c803e4`-era sha) and a
`404c0070`-era "docs(plan)" HEAD are absent from the real object database, so
they are unrecoverable and were never real ledger. It is also unclear who owns
that remote or whether it should exist at all — **owner decision needed**;
this card does not touch it. All work below was redone cleanly on the real
tree at base `39d64595`.

## Measured premise at the real base (37a5cc14 / 39d64595)

Re-measured, not assumed — the card's cited line numbers were from a foreign
base:

- `apps/desktop/src/onboarding.tsx:227-228` —
  `canContinue = p.selectedPack !== null && p.installed.some((i) => i.pack_id === p.selectedPack)`.
- `apps/desktop/src/onboarding.tsx:552` — the picker's Install button is
  `onClick={() => p.onInstall(pack.pack_id)}` and never touches selection.
- `apps/desktop/src/onboarding.tsx:625-636` — the notice "Select an installed
  pack to continue, or skip this and choose the language later in Settings."
  renders while `!canContinue`; `apps/desktop/src/onboarding.tsx:641` —
  `disabled={!canContinue}` on Continue.
- `apps/desktop/src/app/onboarding-slice.ts:244` — `install(id)` runs a fresh
  `refreshInstalled()`, **early-returns** when the pack is already on the
  device (:250, the dup-install path), and on success runs `await
  refreshInstalled()` and **returns without selecting**.
- The app's own import path, `apps/desktop/src/app/onboarding-slice.ts:282-293`
  `locatePackOnboarding`: after `import_pack` it sets `installed` and then
  `setSelectedPack(imported.pack_id)` — its comment states the rule:
  "the record it returns marks the row Installed **and selects it**, so no
  second install is asked for."
- Red harness already proves the premise mechanically: the new journey is RED
  at base (both tests fail on `expect(jaInput.checked).toBe(true)`), and the
  banked sweep JSON `sweep/probe1920/probe-continue-after-install-only.json`
  records the same shape from the live app.

## Decision — option (a): the install selects the pack when it succeeds

Chosen **before** coding, as required.

Option (a): on a confirmed install (fresh success **and** the dup-install
already-on-device branch), `setSelectedPack(id)`. This *reuses the app's
existing rule* verbatim from `locatePackOnboarding` — confirmed-installed
means installed-and-selected, one rule, one place each. It also keeps
`selectedPack` as the single source of truth for **which** pack the profile
will use: `selectedPack` is what flows into `complete_onboarding`
(`onboarding.tsx` renders the summary from it), so the selection that unlocks
Continue is the same selection that later names the profile's pack. No second
concept of "the pack I meant" enters the wizard.

Option (b): treat an installed-but-unselected row as continuable (derive a
pack from `installed` when `selectedPack === null`) is worse:

1. It invents a **second** meaning of Continue that every other call site
   (`complete_onboarding`, the summary at `onboarding.tsx:680/763`, the
   first-run journey's expectations) does not share, so the "one rule, reused"
   requirement is violated rather than met.
2. With more than one installed pack it is ambiguous — a learner who installs
   Japanese then Russian gets Continue keyed to whatever `installed[0]` or the
   picker's list order says, silently choosing a pack they never picked, and
   that choice then propagates to `complete_onboarding`.
3. It leaves the visible UI lying: the radios still show nothing selected
   while Continue claims readiness, so a learner can click Continue expecting
   the pack they see highlighted. Option (a) makes state and surface agree.

## Out of scope (owner decisions, untouched)

Learner-copy "pack" vs "language/course" wording, and any profile-name input
cap or truncation policy — both were the sweep's asks and the owner has not
answered them. No copy in `onboarding.tsx` is changed by this card.

## Implementation

One behaviour change per branch in `apps/desktop/src/app/onboarding-slice.ts`
`install(id)`: after `refreshInstalled()` confirms the pack,
`setSelectedPack(id)` — once in the already-on-device early return, once at
the end of the fresh-install success path. `onboarding.tsx` is **not** touched;
no new concept, no duplicated rule.

## Acceptance evidence

- `state/evidence/FIX-UX-INSTALL-SELECT-DEADEND-001/gates.log` — lane-tier
  battery with full un-piped logs (tsc, eslint, prettier, audit_learner_copy,
  vitest full + base measurement, validate_handoff), including base totals.
- `state/evidence/FIX-UX-INSTALL-SELECT-DEADEND-001/red-proof.log` — new
  journey RED at base with defect strings banked verbatim.
- `state/evidence/FIX-UX-INSTALL-SELECT-DEADEND-001/green-journey.log` — same
  journey green at the code tree.
- New pins live in `apps/desktop/src/journeys/install-select.journey.tsx`;
  they assert interactive ELEMENT properties (`button.disabled`,
  `input.checked`), never `innerText`, per the sweep lesson. Zero existing
  assertions were weakened; the whole test/journey tree was swept for the
  picker-install shape and the only pre-existing drivers
  (`first-run.journey.tsx`, `dup-install.journey.tsx`, `onboarding.test.tsx`)
  stay green unchanged.


## Delivered (2026-12-23)

Trail: sweep-archive `39d64595` -> ceremony `43b909b6` -> code `c7387f18` ->
evidence `2be5ce56`. Both `install(id)` branches call `setSelectedPack(id)`
after `refreshInstalled()` confirms the pack; `onboarding.tsx` untouched.
Acceptance harness: `apps/desktop/src/journeys/install-select.journey.tsx`
(RED 2/2 at base -> GREEN), full battery in `gates.log`. The CDP-capture
side-plan was dropped for budget; the journey proof carries acceptance. SIM:
none (pure product code).