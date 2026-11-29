# Month-5 learner experience review (days 121-150) — LEARNER-REVIEW-M5-001 pass 3

Chained sim walk (chain `~/.hermes/sim-chains/lts-m5`, fidelity-gated on M4
official logs in run 1). Metrics computed from `sim/exp-metrics.json` +
`sim/exp-extra.json` (rerun 2026-11-29 run 2, logs unchanged since).

## Novelty chain (supply)

- **RU**: 287 non-review plan-new items, flat 9-10/day, 30/30 days with new
  material, max starvation run 0. Text-novelty 507 (M4 652, M3 744) — the tail
  decay continues; per-day dips to 3-7 inside otherwise-rich days. Not starved;
  pool-horizon watch stays OPEN (R-15).
- **JA**: 300 non-review plan-new items, flat 10/day, 30/30 days, max starvation
  run 0 (M4 was flat 6/day with 27/30 zero-novelty days — FIX-M4-SUPPLY-JA-001
  verified holding at M5). Text-novelty 576 with heavy oscillation (2-67/day):
  batch days (17,19,29,30: 46-67) vs trough days (21-24: 2-4). Average healthy;
  the sawtooth is a content-plan artifact worth watching, not starvation.

## Offer strip (review rotation)

- **RU**: 30/30 offer days, 16 unique units, max consecutive-same-unit run 1
  (was a pinned single unit 30/30 pre-FIX-M3-REVIEW-QUEUE-001 — 3rd window
  verified). total_due 476→588 (+112 growth, honest accumulation).
  NOTE for M6: the rotation includes `ru.unit.on-ramp.cyrillic-*` letter units
  at month 5 — label material from day 1 still recycles (level-mix feel,
  carried as residual R-16).
- **JA**: 30/30 offer days, 26 unique units, max run 1. total_due 552→630.

## Drill repetition

- **RU**: max repeats 30 days on contrast items — the known 30-day ceiling
  persists (27 items >2 reps). Owner-known limit (drill-repeat policy), carried.
- **JA**: max repeats 12, 21 items >2 reps — healthy.

## Path progression

- **RU**: 823 units total, 158 unlocked at window open, identical at close
  (823/158) — no unit unlocks this window; unlock pressure is coming due and
  the RU pool-horizon watch is the related risk (R-15).
- **JA**: 819/561 unchanged across the window.

## Practice

- practice opens: 1200 (ru) / 1197 (ja) — ~40/day each, zero offer-less days.

## First-modality onboarding (from chain start, for reference)

RU phonological-discrimination + orthography-recognition day 1;
listening/production/encoding/recall from day 16.
