# LEARNER-REVIEW-M8-001 — audit the Month-8 learner experience (days 211-240, RU + JA)

Same frozen contract as LEARNER-REVIEW-M1..M7-001 (read
state/notes/LEARNER-REVIEW-M1-001.md first; it is the contract). Chained from
the M7 card per the owner's per-month program.

## M7-informed focus (defect distribution carried forward, 2026-11-30)

- **Fix-queue exposure is the story again**: FIX-M3-CONTENT-RU-002 is now in
  its 4th month `ready` with the M7 addendum-3 joining (8 new stress/form
  rows — холодное/яблоко/гостья-as-гость/пьём/иначе/ещё/зависит/поможет/
  помешает/вечером; see state/evidence/LEARNER-REVIEW-M7-001/defect-ledger.md
  M7-D-001). Before the content audit: if shipped, prove exact strings gone
  from served text; if not, re-count served-day exposure (M7: addendum-2 7/8
  rows served, worst в ку́хне 56 hits/23 days; R-7 dispute tokens короче́/
  слаще́ served 25 hits each — first nonzero month). FIX-M5/M6-JA-001 both
  SHIPPED — re-confirm 0 exposure at the republish window (catalog re-pin
  owner-gated via RU-REPUBLISH-055-001/JA-REPUBLISH-0410-001).
- **NEW JA content card from M7**: FIX-M7-CONTENT-JA-001 (かふく/回復 reading
  mismatch) — count its exposure like any other queue row.
- **RU pool horizon (R-15)**: 703 (M6 729, no new supply batch consumed);
  floor <550 or zero-ish day runs → escalate to pool-depth audit.
- **JA sawtooth (R-18)**: troughs stable (min 3), escalate only if deepening.
- Re-confirm FIX-M3-REVIEW-QUEUE-001 (6th window, cheap — 5 green) and drill
  ceilings (ru 30x class persists; ja ceiling 6 post-aging).
- **R-6/R-10 owner ruling still pending** — served-unit share now properly
  quantified: 25/3139 (0.8%) M7, 24/2712 (0.9%) M6 re-measure. If the owner
  rules katakana, an addendum batch is required; if hiragana, the known-limit
  class stays parked.
- **MANDATORY adjudication rule unchanged (M4-D-012/M5-D-007)**, M8 rubric
  hardened from M7's 39% FP rate: (1) every RU stress claim MUST cite the
  Zalizniak-table placement number for the served surface (table =
  corroboration, dictionaries = authority); (2) every JA word claim MUST
  quote the jmdict entry (headword/gloss) or the compound kanji form —
  compound-variant readings (のうほうしょ, とうきょとどけ, てんぽ/店舗,
  たいく/体育) were 4/14 FPs; (3) claims quoting strings absent from the raw
  served bytes are auto-FP (2 consecutive months of that class).
- Carries: R-1..R-18 manifest updates, R-12 owner review-budget judgment,
  R-16 strip-label aging question (drill aging shipped; strip unjudged),
  owner-intent pairs (D-013/M3-D-006/M4-D-007), R-7 dispute tokens now
  learner-visible.
- ASR posture unchanged (large-v3-turbo judge, ALWAYS `CUDA_VISIBLE_DEVICES=''`;
  omarchy CPU lane ~/lts-qa; md5-gate qa-asr.py vs repo HEAD; pilot-20;
  sync tmp/jmdict/ alongside). **Launch trap (M7 run 3): launch the actual
  script filename — run-full.log once held only 'No such file or directory'
  for 4 hours while the board waited on its CHAIN_DONE marker. Verify
  landed-row count within the first minutes, then wait.**

## Method

Sim days 211-240 chained from `~/.hermes/sim-chains/lts-m7/{ru,ja}-data`
(copy to fresh lts-m8 dir, never mutate lts-m7; `scripts/sim_month1.py
--from-day 211 --profile-id <id>` MANDATORY flags; practice>0 sanity).
Profiles: RU `prof-1a922f83-a38e-4360-9936-05209a85d478`, JA
`prof-eb071f16-c8aa-4fea-b49f-ab4c6c7736f0`. Fidelity selfcheck of the month's
helper on the M7 official logs (state/evidence/LEARNER-REVIEW-M7-001/sim/raw,
window_181_210 per-day arrays) before trusting any number. Mech pass 100%,
per-chunk fresh-context verdicts (ja/ru disjoint lanes), keys_proof
granularity (day, contentId, modality), offer-strip + drill metrics pass-3.

## Acceptance

Same six bullets as M1-M7 (sim logs 211-240 both packs; mech pass 100%;
per-chunk verdicts; defect ledger with dispositions; residual manifest +
LEARNER-REVIEW-M9-001 created with this contract; gates.log under
state/evidence/LEARNER-REVIEW-M8-001/).
