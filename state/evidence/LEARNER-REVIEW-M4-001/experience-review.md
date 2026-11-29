# LEARNER-REVIEW-M4-001 — experience review (days 91-120, RU + JA)

Walk: chained from the M3 state — `~/.hermes/sim-chains/lts-m4/{ru,ja}-data`
(persistent copies of the M3 walk data; RU installed-pack snapshot 0.5.3
rsync-refreshed to the post-FIX-M3-CONTENT-RU-001 tree, smoke-verified served
Накупи́м). Days 91-120 fresh on the main binary (engine 04:12, product code
identical to HEAD; zero engine commits since). Novelty metrics CHAINED from
day 1 (frozen contract); the parser fidelity gate passed on M3's official
window_61_90 logs (per-day textnew AND non-review arrays identical; ru
452/293, ja 246/262) before any M4 number was trusted. Metrics:
`sim/exp-metrics.json` (+ `sim/exp-extra.json`); walk integrity: practice
31-40/day, 0 zero-practice days, 0 errored calls across 60 day logs.

## 1. Supply — the contract's first measurement: JA is STARVED

- **RU HOLDS**: non-review new items (chained first-seen `content_id#modality`)
  **293 total, 9-10/day, 30/30 days, max starvation run 0** — third
  consecutive month at target (296 → 293 → 293).
- **JA STARVED**: **exactly 6/day on all 30 days** (180 total) — a flat floor,
  not a taper. Chained `textnew` = **32 texts across the whole month, ZERO on
  27 of 30 days** (month 3: 246 texts, zero on 14/30; the 10→9→6 decay hit
  the pool wall at 6 and the wall is total). Item ids still tick, but the
  learner is re-seeing text from the month-1..3 pool every single day except
  days 107/111/116 (10/10/12 new texts).
- Per the contract this flips the audit posture: a starved month cannot show
  JA pool defects it never served (the M2 lesson, now on the JA side).
  JA pass-2 coverage is real but thin (522 chunk items, 22 chunks vs RU 46),
  and the JA verdict distribution fix=0 is evidence about the SERVED slice
  only, not the pool. Card decision: **FIX-M4-SUPPLY-JA-001** (pool depth +
  the exactly-6/day cap mechanics) chains ahead of any JA quality work.
- RU watch item: tail-week textnew decay 14→4→5→5→3→15 (days 114-119 window
  end) — RU's own pool wall is visible ~1 month ahead; M5 must measure it.

## 2. Pacing / modality unlock (chained)

first_modality_day (chain day): both packs had orthography-recognition,
phonological-discrimination (RU) / recall-meaning + comprehension-listening
(JA) from day 1; RU added orthographic-encoding, recall-meaning,
production-writing at day 16. No new modality unlocks inside 91-120 —
consistent with months 2-3; nothing to report beyond M3.

## 3. Next-offer strip — standing pass-3 metric (FIX-M3-REVIEW-QUEUE-001 re-measure)

- **Rotation is STILL pinned**: 30/30 offer days BOTH packs on the SAME unit
  (RU `ru.unit.on-ramp.greetings-02`, JA `ja.unit.onramp.greeting`) —
  `unique_offer_units = 1` (exp-extra). The strip has not advanced or rotated
  in three consecutive 30-day windows (M2 shape → M3 defect → M4 carry).
- Raw `total_due` on that offer: **RU 4021→4472 (+451/30d, accelerating vs
  M3's +365), JA 810→1038 (+228, was +242)** — monotonic growth continues.
- Honesty bound from FIX-M3-REVIEW-QUEUE-001 run 1 (commit d85bba3b): raw
  `total_due` double-counts units referenced by many reviews (one ref'd by
  786/818 units; a replica reproduced 1764 from 107 due rows), so the ABSOLUTE
  numbers above overstate the real queue; the GROWTH and PINNED-ROTATION
  observations stand (they are differences/same-unit facts, not level counts).
- Card FIX-M3-REVIEW-QUEUE-001 is still `ready` after its own run-1
  classification pass → honest carry, ledger M4-D-002.

## 4. Plan / kind mix + quiz repetition

- Plan serves: RU 1206 (910 review / 296 introduction ≈ 75/25), JA 1055
  (875/180 ≈ 83/17 — the starved pack is 83% re-serve).
- Practice opens: RU 1200 (40/day), JA 1055 (35.2/day).
- Quiz repetition (item_id repeat counts from practice_task): RU
  unique_practice_items 575, max_repeats 30 — the two contrast-pair drill
  items (`brat`/`luk` phonological-discrimination) served **every single
  day** of the month (`muka` 26); 407 items served >1x. JA 641 unique,
  max_repeats 13 (`ja.sent.after-meal#production-writing`). The daily
  contrast-drill recurrence is the two-family rotation as designed, but a
  30/30-day same-item streak is at the fatigue boundary — observation
  M4-D-013, not a defect without learner-side evidence.

## 5. Path locks (re-measure)

RU 823/158 locked (first→last identical), JA 819/747 identical — counts
unchanged since the M3 window and no new locks accrued. Consistent with
FIX-M1-PATH-VIS-001 posture (wall gone); owner visual pass still open (R-9).

## 6. Streak / missed-day behavior

Not re-simulated this month (no engine changes in the streak path since the
M2 audit; posture unchanged, carried from M1/M3).
