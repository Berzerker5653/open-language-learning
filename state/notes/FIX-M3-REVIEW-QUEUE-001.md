# FIX-M3-REVIEW-QUEUE-001 — home next-offer pinned to one review unit while its due backlog grows

New defect from LEARNER-REVIEW-M3-001 (defect-ledger.md M3-D-001, board
t_0e8e3c29). In the 90-day chained sim, EVERY day of month 3 in BOTH packs
offered `kind: review` on the SAME single unit — RU
`ru.unit.on-ramp.greetings-02`, JA `ja.unit.onramp.greeting` — and the
offer's `total_due` grew monotonically: RU 3635→4000 (+365 over 30 days),
JA 561→803 (+242). The daily plan drains ~10 reviews/day while new items
accrue into the due pool at ~12+/day. The app's one visible promised action
never advances, never rotates, and shows a climbing thousands-scale backlog.

## First move (before any engine change)

Reproduce and classify: is the growing due count INTENDED SRS pressure (the
queue outgrows a 15-min daily budget by design) or a scheduler defect
(reviews never aging out / units never completing because their reviews
never finish)? The sim logs under state/evidence/LEARNER-REVIEW-M3-001/sim/raw/
are the starting corpus (`current_offer` + `encounter_complete` calls).
Decide at that layer: engine fix, scheduler policy, or a documented product
answer + UX honesty change (the strip must not display a number it cannot
drain).

## Acceptance (after the classification)

- The offer strip is not pinned for >N consecutive days (N pinned by the
  card's decision) in a 30-day re-sim of BOTH packs, or the product answer
  is documented and the learner-facing surface is honest about it.
- total_due over the re-sim either stabilizes/decreases or the display
  change ships (decision recorded, never implied).
- Engine/scheduler change carries targeted tests re-pinned, not weakened;
  sim harness re-run committed under state/evidence/FIX-M3-REVIEW-QUEUE-001/;
  gates.log there too.
- LEARNER-REVIEW-M4 pass-3 offer metrics (unit rotation, due trend) confirm
  the fix from the learner side at the next month review.

## RUN 1 HANDOFF (2026-11-29, ~55-min budget spent; classification shipped, no engine change)

Full analysis: `state/evidence/FIX-M3-REVIEW-QUEUE-001/classification.md`.
Headline: two-layer defect, NOT intended SRS pressure.
- PROVEN: `total_due` (lib.rs:4678 -> 4170 -> 4086-4095) double-counts content
  shared across units — `ru.lex.everyday.eto` is a ref of 786/818 RU units, so
  ONE due row adds 786 to the strip. Replica summation reproduces 1764 from
  107 due rows; corpus hit 4000. RU oscillation = shared refs entering/leaving
  the due set (day-63 dip −697 ≈ dom's 701 multiplier).
- STRONG, UNCONFIRMED: evidence_events + scheduler_state writes halt at
  simulated day 30 in both `.sim-data/{ru,ja}` DBs while month-3 submits all
  grade `correct:true` — but those gitignored dirs may be M1 leftovers (they
  carry exactly 30-day walks; the M2/M3 chain dirs were scratch, deleted).

REMAINING RECIPE (run 2):
1. Diagnostic re-sim on current main FIRST (settles mechanism 2):
   `LTS_SIM_DATA=state/evidence/FIX-M3-REVIEW-QUEUE-001/sim-data python3
   scripts/sim_month1.py --pack ru --days 35 --out
   state/evidence/FIX-M3-REVIEW-QUEUE-001/sim` then per-sim-day counts of
   `evidence_events.occurred_at` and `scheduler_state` last_review. Writes
   halt at day 30 -> scheduler write-path bug: bisect the guard (candidates:
   append_evidence dedupe/policy collapse in lts-learner-model, or submit-path
   early return; practice_submit_inner has no obvious day-30 gate at HEAD).
   Writes continue -> DISCARD mechanism 2 entirely; defect = aggregation only.
2. Engine fix A (always ships): dedupe `total_due` by distinct due CONTENT per
   profile in `current_offer_at` (unit_path_at per-node `due_count` stays
   per-unit for the path badge; only the offer strip's TOTAL dedupes). Re-pin
   tests at lib.rs:18410 + 18529 (`current_offer_flips_to_review_first_when_a_review_is_due`)
   to the deduped contract — re-pin, never weaken; add a targeted test: two
   units sharing one due content report total_due == 1.
3. If mechanism 2 CONFIRMED: fix the write path; rotation then self-resolves
   (drained units leave review_due) — keep the curriculum-order rule.
   If DISPROVED: rotate the offer (review-due unit with most due rows, tie-
   break curriculum order) — acceptance N is FIXED at 3 consecutive days.
4. Acceptance re-sim: fresh 30-day walks BOTH packs (ru + ja) on the fixed
   binary; measure offer-unit runs (max <= 3), total_due trend (stabilize or
   decrease), from the sim/raw logs with the actual-call-shape parser.
5. gates.log under state/evidence/FIX-M3-REVIEW-QUEUE-001/: cargo fmt --all
   --check; cargo test -p lts-desktop (offer tests at minimum); clippy -p
   lts-desktop --all-targets -- -D warnings; sim day-count sanity
   (practice>0 per day, per the frozen --profile-id lesson).
6. Staging: state/evidence/FIX-M3-REVIEW-QUEUE-001/** + your engine files +
   lib.rs tests + task-state row. NEVER git add -A.

## RUN 2 RESULT + RUN 3 DECISION (2026-11-29, board t_b2abc273)

Run 2 executed steps 1-4 then died at the iteration cap mid-gates. Its
committed-unreviewed lane is carried by run 3 with one contract change
(recording the decision, never implying it):

- Step 1 DONE: mechanism 2 DISPROVEN on current main (`diagnostic.md`) —
  35-day fresh walk persists evidence + scheduler rows past day 30. The
  day-30 halt was M1-dir artifact. No write-path change ships.
- Step 2 DONE (measured): aggregation dedupe works. 30-day re-sim totals:
  RU max 65 (corpus 4000), JA max 191 (corpus 803).
- Step 3 rotation rule REPLACES run 2's "most due rows wins": measured
  acceptance FAILED on it — max same-unit consecutive run 19 (RU
  stress-review) / 9 (JA hmyrw) in `resim-ru|ja/` (run-2 raw logs kept for
  provenance; the sim's plan never practices the offer, so any static
  ranking of the quasi-stable due set pins the biggest-backlog unit
  forever). RUN 3 ROTATION, two measured iterations (both decisions
  recorded):
  1. `day mod n` round-robin FAILED acceptance too (`resim2-ru|ja/`,
     raw logs kept): max run 6 (RU a-o-m-t, days 4-9) — while the due
     queue grows daily (n=2..6), `D mod n` can hit the same slot 6 days
     running. JA passed (max 2).
  2. SHIPPED RULE: golden-ratio low-discrepancy daily rotation —
     index = floor(rotation_day * PHI) mod queue length, rotation day =
     `drill_day()` (faketime-following), curriculum order. The daily step
     of floor(D*PHI) is 1 or 2 and two 2-steps never adjoin (Fibonacci
     word), so a same-unit run is provably <= 2 days (n=2) / 1 day
     (n>=3); a single due unit is offered daily by definition. Acceptance
     re-sim `resim3-ru|ja/` (fresh data dirs). Targeted test
     `current_offer_rotates_daily_across_review_due_units` pins
     same-day-stable / no-3-day-run / both-doors-visited. N stays 3.
- Step 4 DONE by run 3 as `resim2-ru/` + `resim2-ja/` (fresh data dirs;
  run-2 dirs kept). Step 5 gates re-run into `gates.log` (run-2 gates.log
  snapshot was mid-fix and stale: its 2 clippy hits were already fixed in
  the WIP tree by run 2's author and re-ran clean under run 3; the
  full-package test run carried one failure —
  `simulated_word_listening_practice_unlocks_the_hard_comprehension_rungs`,
  JA goal-edge satisfaction, which no lane file touches —
  verified-failing-at-clean-HEAD artifact of be50dc21's pack ladder-anchor
  change; follow-up card created, NOT fixed on this lane).
