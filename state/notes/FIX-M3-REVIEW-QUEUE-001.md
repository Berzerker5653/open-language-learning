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
