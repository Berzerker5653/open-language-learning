# LEARNER-REVIEW-M3-001 — experience review (days 61-90, RU + JA)

Walk: RU = FIX-M2-SUPPLY-RU-001 RUN5 fixed-engine days 1-60 seed (copied from
`scratch/m2supply-run5/wt/sim5/raw`, committed under `sim/raw-seed/`) + fresh
days 61-90 on the main binary (product code identical to 7fc65536; only
test-only commits between). JA = fresh 1-90. Novelty metrics are CHAINED from
day 1 per the frozen contract (the M2 window-local lesson); the parser
fidelity gate passed on M2's official logs (RU 5 / JA 117 exact) before any
M3 number was trusted. Metrics: `sim/exp-metrics.json` (+ `sim/exp-extra.json`).

## 1. Supply — the parent gate is PASSED

RU days 61-90 non-review new items (first-seen `content_id#modality`, chained):
**293 total, 30/30 days with new, per-day 9-10, max starvation run 0**
(month 2 post-fix re-walk: 296/30/30/0; month 2 as originally measured: 5/2-of-30).
JA: **262, 30/30 days, range 6-10**. FIX-M2-SUPPLY-RU-001 HELD through month 3 —
the starvation blocker did not recur.
Tooling note (M2-D-004 class, honest): the current engine serves
`home_state.plan` dict-wrapped; the helper's plan scan only reads the legacy
list shape. Verified no effect: every home-plan item_id also appears in that
day's `practice_plan` (0 orphan ids both packs), so the per-day vectors above
are complete either way. Helper not modified (GATE INTEGRITY).

## 2. JA taper watch (feeds M4 scoping)

JA new supply decays across the month: 10→9 (from d68) →6 (from d86), and
JA `textnew` (chained first-seen TEXTS) is **0 on 14 of 30 days** while item
ids still tick 3-6/day — the "new" items' surfaces are mostly already-seen
text. RU holds 9-10/day and 452 new texts (seed months: 1814/1631 vs window
452/246 — expected decay, but JA's floor is lower). If month 4 tapers to
sub-6/day, pool depth is the next supply story; M4 must measure it first.

## 3. Next-offer quality — pinned strip with a growing due backlog (NEW defect)

Every day for 30/30 days in BOTH packs the `current_offer` is `kind: review`
on the SAME single unit: RU `ru.unit.on-ramp.greetings-02` (Farewells and
polite responses), JA `ja.unit.onramp.greeting`. The offer's `total_due` grows
monotonically: **RU 3635→4000 (+365), JA 561→803 (+242)** over the window —
the review queue accrues faster than the daily plan (~10 reviews/day) drains
it, and the app's one visible "next action" never advances or rotates. M2
saw "100% review offers" as part of the starvation picture; with supply now
fixed, the pinned unit + growing backlog stands on its own
(ledger M3-D-001 → FIX-M3-REVIEW-QUEUE-001).

## 4. Plan composition and mode mix

Home plan both packs: 1 `introduction` + 10 `review` items/day (330 plan
serves, 91% review kind). Delivered practice graded choice pairs (from the
occurrence proof, days 61-90): RU recall-meaning 270, comprehension-listening
270, phonological-discrimination 97, orthography-recognition 91 (+472 typed);
JA orthography-recognition 238, recall-meaning 270, comprehension-listening
270 (+274 typed). **JA has no phonological-discrimination anywhere in the
90-day chain** (M2-D-013 carry; RU's gap was filled by the supply fix).

## 5. Quiz/item repetition (not pathological)

Unique planned items over the window: RU 183, JA 209. Worst repeat: RU
`ru.orth.cyrillic.b#orthography-recognition` 22× (alphabet drill re-pin
behavior), next 13/9; lex items ≤5×. JA max 7×. Review-driven repetition
looks healthy; no stuck loops beyond the offer strip (finding 3).

## 6. Path/frontier posture (FIX-M1-PATH-VIS-001 re-verification)

The card shipped (done 2026-11-27). Month-3 payloads: RU day-90 path 823
units / **158 locked** (M2-era measurement was 803 locked at day 60 — the
far-future wall as M2 ledgered it is GONE after the shipped card + engine
fix; 645+ units now unlocked), JA 819/747. Within-window locked counts:
RU flat 158→158, JA 756→747 (9 units advanced). No unlock complaint is
observable from sim alone; R-9 (should far-future titles be visible at all)
stays with the owner visual pass. Honest ledgering, not counted as fixed by
this review — the effectiveness above rides the shipped card's own evidence.

## 7. Day-61 bulk unlock (observation, not a defect claim)

The RU chain crossed a month boundary where locked units dropped 803→158
(the M2 measurement was on the old binary). Under the fixed engine the
frontier advanced in one large step, then held. Not actionable from sim
evidence; recorded so month 4 has the baseline.

## Learner-voice summary

Month 3 is the first normal month: content every day in both packs, healthy
mode mix, sane repetition. Two things would annoy a real learner: the home
screen's single promised action is the same tiny review unit every day while
its due count climbs into the thousands (finding 3), and month-3 Russian
taught four wrong word stresses (defect ledger M3-D-002).
