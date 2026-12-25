# FIX-SMOKE-KANJI-WALKTHROUGH-001 — implementation contract

Card: board `t_65a06500`. Filed by `REPUBLISH-RU-058-001` after CI run
51726440726 (headSha `bc031df8`) gave the re-pinned Kanji walkthrough leg
(633a57b5) its first live desktop-smoke arbitration: `hub card "Kanji" missing`
at `apps/desktop/src/app/walkthrough.tsx:251`.

## Measured root cause (not the card's guesses — both were tested)

The smoke profile installs the **ja-JP** reference pack (`bundled[0]`;
goal-map:77 and the K-66 first-run markers are ja-JP's). So Kanji
LEGITIMATELY EXISTS there — decision-tree answer #2: the hub render/gate
side failed, the walkthrough must drill.

Two real defects behind the one error line:

1. **Shipped FE race (the actual product bug).** `App.tsx` gates the hub's
   Kanji card on the `kanjiAvailable` state (abstain-first, null/false =
   hidden — the contract pinned by FIX-UX-KANJI-PHANTOM-READY-001 and the
   Rust test `the_hub_gate_for_the_kanji_drill_comes_from_the_pack_not_from_the_card_list`).
   That state is only refreshed by an effect keyed `[inv, profileId,
   selectedPack]`. The decisive engine fact is that the ACTIVE pack is
   written by NEITHER `install_pack` NOR selection — `finish_onboarding`
   (catalog.rs) writes it. Every probe the shipped wizard or the smoke walk
   can fire (boot with a fresh profile, radio select, install complete)
   therefore precedes the engine's ability to answer: each meets
   `NO_ACTIVE_PACK`, and the refusal latched `kanjiAvailable=false` for the
   session — nothing re-arms after `complete_onboarding`. Learner-visible
   outcome: a first-run Japanese learner gets NO Kanji card for the entire
   session — the inverse failure of the phantom the 2026-12-22 sweep filed.
   (The wizard radio also selects without installing, so a refusal is
   guaranteed even before Finish; the fix covers that arm too.)
2. **The smoke walkthrough drove a stale-answer walk and only one arm.** It
   selected before installing (the shipped `install()` in
   `app/onboarding-slice.ts` selects only after install resolves), and its
   8-mode loop exercises exactly whichever arm the installed pack answers —
   the other arm was never witnessed live.

MEASURED, run 2 (post-fix attempt 1): reordering install/select alone did
NOT fix the smoke — the probe at select time still meets NO_ACTIVE_PACK
(complete_onboarding had not run). That reproduction is what proved the
active-pack ordering is THE mechanism and led to the step=="done" re-arm
below. Banked at `state/evidence/FIX-SMOKE-KANJI-WALKTHROUGH-001/`
(smoke-run2-*).

Banked facts: `smoke-ok paint-stall:practice-tab` is NOT a second defect —
the CI marker (run 51726440726 job 159905196357) shows ZERO paint-stall lines
and route costs 51-484 ms; the all-routes stall appears only in this desktop
box's local reproduction (Xvfb/rAF env artifact, recorded in
`state/evidence/FIX-SMOKE-KANJI-WALKTHROUGH-001/gates.log`). The error line
alone is the CI red.

## Fix (fixed decisions for this lane)

1. `App.tsx` — two re-arm triggers for the gate:
   a. `packDataRev` counter bumped by an effect on `engineProgress.operation
      === "install-pack" && stage === "record"` (the same terminal stage K-62
      asserts the renderer hears) — a pack installed/updated under an
      unchanged selection can flip the truth;
   b. `step === "done"` bumps `packDataRev` ONLY when the last probe ended in
      a REFUSAL (`kanjiProbeRefused` ref): step=="done" is crossed exactly
      when `complete_onboarding` has landed and the store finally has an
      active pack, while an answered probe (the returning-learner entry,
      every pack switch) is never re-called — the pinned vitest counts stay
      exact. The probe effect gains `packDataRev`.
   Abstain-first is untouched (unknown = hidden). The pinned call counts
   survive: `serve-probe` registers no event listener without Tauri or the
   serve bridge, so vitest journeys never fire the install re-arm, and
   idle-stability/language-switch journeys all enter through answered
   probes, so the onboarding re-arm never fires there either
   (idle-stability: exactly 1; language-switch: 2->3).
2. `walkthrough.tsx` — drive onboarding in the shipped order (install, THEN
   select), mirroring `install()`.
3. `walkthrough.tsx` — both-arms live coverage: after the 8-mode loop (which
   drilled exactly one arm), install + `switch_pack` to the next bundled
   candidate (the learner's Settings -> "Learn this" path), require the
   engine's `kanji_available` to answer the OPPOSITE, assert the hub card
   matches (with the drill walked by click when the switch pack is the
   character pack), then switch back to the loop's pack so every later leg
   runs on it. Emits `kanji-both-arms:loop=<arm>,switch=<arm>`.
   If no candidate offers the opposite arm the walkthrough ERRORS — the
   coverage can never silently degrade to one arm.
4. `scripts/smoke-desktop.sh` — hard gate: no `kanji-both-arms:` marker,
   run red. Never weaken.

Off-limits honored: no changes under `languages/`, no change to the Rust
hub-gate test, no change to the 633a57b5 vitest arms, hub gate not weakened,
Kanji leg not deleted.

## Verification plan

- Lane gates: `npx tsc --noEmit`, full `npx vitest run` in apps/desktop
  (must reproduce the pinned kanji_available counts), prettier + eslint on
  touched files, `bash -n`, `tools/validate_handoff.py`, `audit_learner_copy`.
- Local `scripts/smoke-desktop.sh` — on THIS box the walk additionally hits
  the known local paint-stall env artifact (see gates.log); the run is then
  judged on marker lines: `walkthrough-error` GONE, `hub-absent:Kanji` and
  `kanji-both-arms:loop=drill,switch=abstain` PRESENT.
- ACCELERANT: fresh CI run post-push — desktop-smoke green AND the
  fetch-pack-audio/restore step still green for ru-RU. Bank run id + step
  tables under `state/evidence/FIX-SMOKE-KANJI-WALKTHROUGH-001/`.

## Deferred / follow-ups (do not silently fold into this card)

- The local-only all-routes paint-stall under Xvfb on the desktop box
  (CI unaffected) — env investigation, not shipped behavior.
- The wizard radio selecting an uninstalled pack stays enabled (selection is
  cheap, honest feedback lives in the install flow); the gate now self-heals,
  which is the safety property. A dedicated UX card for radio/install affordance
  clarity is optional-roadmap material, not this lane.
- Review pairing: planner 4b will open REVIEW-FIX-SMOKE-KANJI-WALKTHROUGH-001.
