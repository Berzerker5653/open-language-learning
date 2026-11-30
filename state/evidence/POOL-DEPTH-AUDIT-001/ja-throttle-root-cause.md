# POOL-DEPTH-AUDIT-001 — JA nonreview-queue throttle root cause (days 266-270: 8,6,6,6,6)

**One paragraph.** The JA queue throttles below the 10/day nominal supply
card because the engine's eligible-NEW pool is exhausted *at the current
goal-ladder position*, not because the pack is small. NEW seeding streams
run only through content claimed by unlocked units
(`goal_locked_new_content` + `locked_new_content` + claimed-by-ladder fail-
closed, `apps/desktop/src-tauri/src/lib.rs:2230-2305`), and the JA pack's
ladder is a **strict serial chain**: all 10 A2 goals have exactly one hard
prerequisite — the previous A2 goal at `recall-meaning` **independent**
(`ja.goal.a2.city-services → food-cooking → shopping-services → health-
body → communication → weather-seasons → entertainment → sports-fitness →
relationships → daily-admin`, then into B1's 14-goal and B2's 27-goal
chains; same shape: 9/10 A2, 13/14 B1, 24/27 B2 goals have a same-band
serial predecessor). Only one topic rung is ever open, its claimed lexicon/
sentence families are small (measured serving families on days 261-270:
`ja.lex.admin2.*`, `ja.lex.body.*`, `ja.sent.a2.pay.*`/`a2.move.*`, shared-
claim `ja.sent.b2reg-*`), and once that slice thins the plan serves
everything it has: **8, then 6 items**. The live engine probe at the
day-270 chain state (`plan-probe-ja.json`, 120-minute budget — far above
any daily cap) returns **exactly 6 introductions**, matching the observed
floor: this is candidate exhaustion, not a budget/eligibility-filter bug.
The A2 lexicon behind the locked rungs (274 unintroduced rows) cannot
reach the learner until each serial rung reaches `independent`, which in
the sim growth model costs weeks of evidence per rung.

## Evidence lines

- `sim/raw/ja-day266..270.json` practice_plan `kind:"introduction"`: 8, 6,
  6, 6, 6 items — day 267+ = 3 lex + 3 sent max, families
  `ja.lex.admin2/body.*`, `ja.sent.a2.move.*` (raw walk logs, this repo,
  evidence dir of LEARNER-REVIEW-M9-001).
- `plan-probe-ja.json` / `plan-probe-ru.json` (this dir): engine-eligible
  NEW cardinality at chain-day-270 state = JA 6, RU 12.
- `languages/ja-JP/curriculum/goals.yaml`: per-goal `prerequisites` with
  `strength: hard` (the 10-goal A2 serial chain is printed verbatim in the
  census run; e.g. `ja.goal.a2.health-body` hard-prereq
  `ja.goal.a2.shopping-services recall-meaning independent`).
- Contrast RU (`languages/ru-RU/curriculum/goals.yaml`): RU's ladder is
  also serial at the same-band level (A2 9/10, B1 12/13 same-band hard
  predecessors), but each RU goal stacks 2 extra hard prereqs on **shared**
  on-ramp/A1 goals (`ru.goal.on-ramp.everyday` is a hard prereq of 10 of
  the 10 A2 goals) and RU's unlocked-frontier units claim a richer shared
  sentence pool (`ru.sent.b1.uXXX` reached the plan via shared claims) —
  RU therefore held the 10/day cap all month. It is now at the same wall:
  probe slice = 12, A2 sentence pool = 3 rows. The throttle mechanism is
  pack-independent (serial frontier + frontier-sentence scarcity); JA just
  reached it first because its rungs are narrower.
- Trough mechanism (JA textnew 0/0/1/1 on days 266-270 = R-18 trigger):
  once the unlocked slice is consumed mid-day, the rest of the day's
  practice sees only review/weak items — textnew hits 0 while the SRS
  keeps serving reviews normally (review 915/1210 plan serves unaffected).

## What is NOT the cause
- Not the learned-kana filter (`learned_kana_set`): the probe's remaining
  candidates are kana-eligible; exhausted slice, not extra filtering.
- Not `claimed_by_units` ladder-lock bugs: the UNREACHABLE rows (JA 231,
  RU 135) are a separate orphan-content finding — they fail CLOSED by
  design (ORPHAN-CONTENT-001) and are correctly excluded from runway.
- Not review/weak starvation: FIX-M1-PROGRESSION-001's separated caps work
  as designed (review lanes stayed full while progression starved).
