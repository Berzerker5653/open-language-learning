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
