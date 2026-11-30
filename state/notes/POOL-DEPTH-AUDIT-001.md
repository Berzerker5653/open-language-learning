# POOL-DEPTH-AUDIT-001 — diagnose the RU/JA content-supply depth (R-15/R-18 escalation)

Opened by LEARNER-REVIEW-M9-001 (board t_e8b2437d) on the M9 contract
escalation triggers, 2026-11-30.

## Why (measured, from state/evidence/LEARNER-REVIEW-M9-001/sim/)

- **RU textnew BREACHED the floor**: 533 in days 241-270 vs 663 (M8), 703
  (M7), 729 (M6) — third consecutive decline, -130 step. Contract floor
  is 550. No zero-day runs yet (min 3/day); the starvation is lexical
  novelty while the SRS keeps serving (review 915/1210 plan serves).
- **JA troughs below band**: textnew troughs 0,0,1,1 (band 2-3 for four
  months) AND newitems_nonreview_per_day fell to 8,6,6,6,6 on days
  266-270 — the first month the nonreview supply queue itself throttles
  below the 10/day nominal supply card.
- No new supply batch has landed since the M6-era batch (R-15 carried
  posture: novelty rides episodic batches, not a lane).

## Scope (diagnosis card — audit, not bulk authoring)

1. **Pool census from the actual stores** (both packs): count
   band-tagged lexicon/sentence/unit rows NOT YET introduced to a level-0
   sim learner at day ~270, by band and by modality-relevant type
   (lex/gram/sent/unit); project runway months at 10/day supply for both
   RU and JA. Use the lts-m9 chain state + `tools/` census helpers — no
   new engine code unless a gap forces it.
2. **JA queue throttle root-cause**: why do days 266-270 serve <10 new
   nonreview items when the supply card says 10/day — pool exhausted at
   the target band? scheduler eligibility filter? unit-gating? A one-
   paragraph root-cause with the sim-log/plan evidence lines attached.
3. **Supply-cadence recommendation memo** (docs/, honest): minimum new-row
   counts per month per pack to keep textnew above 550 and JA troughs
   inside 2-3, given measured burn. Explicitly label assumptions.
4. **Disposition table**: which of RU/JA need a content-supply program
   card next, which can wait on a republished pack, and what the owner
   decision actually is (cadence budget), max one screen.

## Acceptance

- census json + runway projection table (ru, ja) under
  state/evidence/POOL-DEPTH-AUDIT-001/
- root-cause writeup for the ja throttle with evidence citations
- supply-cadence memo under docs/ (or state/notes/ if lighter-weight)
- follow-up content cards CREATED (not authored) only if the census shows
  the runway is shorter than 2 months for either pack
- gates.log; no publish/tag. Read first: this file +
  state/evidence/LEARNER-REVIEW-M9-001/experience-review.md + R-15/R-18
  rows in state/evidence/LEARNER-REVIEW-M9-001/residual-uncertainty.md.

Worker protocol per skill lts-concurrent-lane-commits (gaming guard,
heartbeat ~10 min, lane-tier gates, 45-min budget else resume recipe).
