# ARCH-HOTSPOT-2026-12-23

Architecture hygiene scan (planner step 4c), standing optional hygiene card.
Board card `t_56668e02`, lane `lts`, worker profile `default`. Card-first
ceremony owned by the worker; base `b27bb579`.

## Contract (worker-executed at base b27bb579)

Scan first, decide second, per the card body. Raw output banked in
`state/evidence/ARCH-HOTSPOT-2026-12-23/` (gates.log + dup_probe.py +
deep_measure.py + deep-measure.txt + guard-shapes.txt + measurement diffs)
BEFORE the decision.

1. 14-day churn re-scan (`git log --name-only --since='14 days'`): closed
   ladders skipped by lane ownership — lib.rs 18 + App.tsx 17 (the split
   wiring/slice modules and the new src-tauri split modules included); pack
   jsonl treated as data. No NEW file family outranked the fixtures family
   below.
2. Drift-only re-measure of the nullable-invoke guard census: re-run the
   2026-12-21 classifier verbatim. The LEAVE-IT adjudication is NOT
   re-opened; a moved total gets a cause, an unchanged total gets the
   number.
3. Top NEW hotspot (measured, this pass): the `OnboardingProps` base-fixture
   family — three near-duplicate fixture literals in `onboarding.test.tsx`,
   `onboard-feel.test.tsx`, `a11y.test.tsx` (~30/31/40 lines, the ~21-line
   handler-default core shared across all three). The `OnboardingProps`
   interface grows (SPLIT ladder churn on onboarding-slice/onboarding.tsx);
   every new required field is a synchronized 3-file edit — the exact churn
   multiplier ARCH-HOTSPOT-2026-12-03 (path-node-fixture) and
   ARCH-HOTSPOT-2026-12-14 (mine-fixture) folded.

## Decision: option (a) — SMALL FIX, one PR-sized fold

Extract `apps/desktop/src/onboarding-fixture.ts` exporting
`onboardingPropsFixture(overrides: Partial<OnboardingProps>)` whose defaults
are exactly the shared core (step, selectedPack, installed, profileName, the
15 no-op handlers, speechComponents: []); each test keeps its local name and
passes only its genuinely-differing fields (notice, packs, speechComponents)
as explicit call-site overrides. Nothing that does not differ is
parameterized; zero assertion lines touched; a committed proof script shows
old literal == factory defaults merged with that call site's overrides,
key-by-key.

Precedent: mine-fixture / path-node-fixture folds (same repo family).

## Residuals banked this pass (filed, not acted — one fold per card)

- (a) `WRITE_COMMANDS` const, byte-exact 320 chars in
  `journeys/free-speaking.journey.tsx` + `journeys/free-writing.journey.tsx`
  only (census: 2 declaring files tree-wide). Foldable into harness.tsx
  verbatim, 12-20 shape. Small FIX candidate.
- (b) `childNodes` + `collectButtons` React-tree helpers: 659 chars,
  identical modulo indentation between `onboarding.test.tsx:81` (top level)
  and `home.test.tsx:353` (nested in describe — indentation is nesting
  artifact). Shared test-utils module, pure move. Low churn risk (stable
  utility), hence below the fixture family.
- (d) IMPORT CYCLE (the only entanglement finding): SCC
  goal-map.tsx ↔ home.tsx ↔ path-view.tsx. Edges: goal-map -> home
  (`modalityLabel` only); home -> goal-map (`bandHeader`, `STATE_LABELS`,
  type `GoalCard`); home -> path-view (`offerLabel`, `PathView`, types);
  path-view -> goal-map (`BAND_HEADERS`, `bandHeader`). Disentangle recipe
  (measured): `modalityLabel` is a pure label fn in home.tsx consumed only
  by goal-map — move it into goal-map.tsx (it already hosts the label-
  constants family BAND_HEADERS/bandHeader/STATE_LABELS), drop the one
  reverse edge, the SCC collapses to the DAG home -> {goal-map, path-view}
  -> goal-map. One symbol move + 2 import lines; the next planner pass can
  stock this as a small FIX card.

## Close record

(filled at close)
