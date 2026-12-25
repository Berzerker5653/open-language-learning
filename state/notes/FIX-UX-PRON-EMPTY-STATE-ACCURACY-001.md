# FIX-UX-PRON-EMPTY-STATE-ACCURACY-001 — the Pronunciation empty state must name the real absence

## Premise (banked verbatim at the FIX-UX-KANJI-PHANTOM-READY-001 close)

When the selected pack is not on the device, the app (i) still asks the engine
for the pack-scoped contrast read (`pronunciation_demo` -> 422 `pack not
installed`) and (ii) the Pronunciation route renders its empty state
"The selected pack declares no pronunciation contrasts yet, so there is
nothing to practice here." — a device-absence blamed on the pack. The fix is
NOT a raw-string leak and NOT a copy rewrite of an engine string
(`App.test.tsx` `explainPackAbsence` pin stays untouched).

## MEASUREMENT at base c717ed4b (before any edit) — both legs re-derived

Fake-engine harness probe (three rendered states navigated from a profile
enter through the hub to the Pronunciation route; raw JSON lines banked in
`state/evidence/FIX-UX-PRON-EMPTY-STATE-ACCURACY-001/before-measure.log`):

1. `absent-JA-on-RU-device` (profile active on JA, engine's installed records
   report only RU): `pronunciation_demo` calls **[]** — the doomed read does
   NOT fire. Leg (i) **does not reproduce at this base**: the Kanji lane's
   contrast-read gate (`selectedPackInstalled` guard in the pron wiring
   effect, shipped `6d952535`) already blocks it, and
   `journeys/kanji-availability.journey.tsx:146-200` already pins the
   empty-installed-records variant plus the still-fires-installed positive.
2. `declares-none-RU-installed` (RU active AND installed, pack has no
   contrasts): the read DOES fire (1 call) and is refused; the empty-state
   sentence renders — correct attribution for this state.
3. `unknown` (the `installed_packs` read itself rejected, so the app cannot
   know what the device holds): no read fires, and the SAME
   pack-declares-none sentence renders.

All three states render the identical sentence:
"The selected pack declares no pronunciation contrasts yet, so there is
nothing to practice here." So leg (ii) **reproduces, and worse than banked**:
not only the not-on-device case but also the unknown case claim pack silence.

## DECISION (fix shape, per the card: decide by measurement)

(a) **The doomed read: no product change.** Leg (i) no longer exists at this
base — gated since `6d952535`, the in-repo precedent the card names. The
acceptance ("no `pronunciation_demo` fires while the selected pack is not
installed, and it still fires when it is") rides on the shipped guard plus a
NEW harness variant this lane pins: the device reporting a *different* pack
(the literal premise state; the shipped pin covers only the
empty-records arm), asserted inside the same new pins that measure the
rendered sentence, so the card's acceptance is self-contained.

(b) **The empty state: three arms, one sentence per truth.** Derived where
rendered from the two facts the app actually has, no new state:

- `selectedPackInstalled` -> the pack IS on the device and the answered read
  still brought no contrast -> **keep the current sentence verbatim**
  (it is accurate here, and the installed-arm positive proves the read
  fired — it is the declares-none pin).
- `selectedPack !== null && !installedUnknown && !selectedPackInstalled`
  -> the installed records report the selected pack absent -> device copy:
  "The selected pack is not on this device yet, so there is nothing to
  practice here. Install it under Settings → Language packs."
  (names the state, gives the way out in the NO_ACTIVE_PACK pointer voice).
- otherwise (installed read unknown, or no selected pack settled) -> abstain
  copy, claiming nothing about the pack, mirroring Home's `packsUnknown`
  notice shape ("Nothing was changed — this is a failed read, not a missing
  language"): "The app could not check whether the selected pack is on this
  device, so it says nothing about its contrasts. Nothing was changed — this
  is an unanswered read, not a silent pack."

Learner copy is agent-written per owner policy 2026-11-19 (reversible);
it must pass `tools/audit_learner_copy.py` with 0 findings. The
`explainPackAbsence` pin and the engine-string posture are untouched.

## Pins (added to journeys/kanji-availability.journey.tsx — the file that
already hosts the contrast-read gate pins; helper reuse, no third copy of
the wait/hub-settle pair)

- absent variant: no `pronunciation_demo` call AND the pron section's own
  `p.empty` reads the device sentence (exact whole-string equality,
  subtree query — never body-innerText).
- declares-none variant: the read fires once AND the pron section's own
  `p.empty` reads the current sentence verbatim (the preservation pin).
- unknown variant: no read fires AND the pron section's own `p.empty` reads
  the abstain sentence; asserts it carries neither the pack-blame nor the
  device claim.

Superseded-pin census: tree-wide grep for the sentence and the surface —
only `harness.tsx:2784` (fake engine's own refusal string, not the FE
surface) and `kanji-availability.journey.tsx:195-198` (absence of the
string while the panel renders — stays green). Nothing superseded; nothing
deleted.

Red proof: the new pins run at the BASE product tree (scratch worktree,
live tree never mutated) — the absent and unknown arms MUST fail there and
the declares-none preservation arm passes by construction; banked.

## Gates (LANE tier, FE): tsc --noEmit; full desktop vitest (delta = exactly
the new tests); eslint --max-warnings 0; prettier; `python3
tools/audit_learner_copy.py` 0 findings; validate_handoff. No cargo (pure
product FE). No SIM entry (product code only).
