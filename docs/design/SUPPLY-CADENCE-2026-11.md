# Content-supply cadence memo (POOL-DEPTH-AUDIT-001, 2026-11-30)

Honest memo: what row cadence keeps RU textnew ≥ 550/30d and JA textnew
troughs inside 2-3, given measured burn. Full numbers:
`state/evidence/POOL-DEPTH-AUDIT-001/runway-table.md` + `census.json`.

## Measured facts (lts-m9 sim chain, day-270 state)

- textnew ≈ 1.83 × new-nonreview-item flow, identical ratio both packs
  (RU 533/291, JA 469/258 over days 241-270). So the 550/30d textnew
  floor is *equivalent* to holding ~10 new items/day — the supply card.
- Frontier pools (rows not yet introduced at the learner's current band
  reach): RU 296, JA 307 → **~1 month each at 10/day**. All-band pools
  (~4600 both) are nominal: the goal ladder is serial (same-band hard
  predecessor on 9/10-13/14 goals; JA worst), so deep rows are unreachable
  at unlock rates, not at pool rates.
- The engine-eligible NEW slice is the real daily supply: RU 12, JA 6 at
  day-270 state (live serve probe). JA has been throttled 8,6,6,6,6 since
  day 266; RU holds the cap by a 2-item margin.
- Sentence rows are the scarcest frontier type: RU A2 unintroduced
  sentences = 3, JA = 5. Lexicon A2 pools (268/274) exist but sit behind
  locked rungs.

## Recommendation (assumptions labeled)

1. **Row cadence: ≥250 new rows/month/pack, sentence-heavy (≥40%
   sentences, ~100 sentence + ~150 lexicon rows).** Assumptions: unique-
   row burn ≈ 70% of item flow (modalities double-count some ids);
   textnew ratio 1.83 holds; supply card stays 10/day. Sustained until the
   frontier pool ≥ ~900 rows (3 months of buffer). Below that cadence the
   textnew floor breaks within one month of any unlock stall.
2. **Ladder pacing is the binding constraint — rows alone won't fix JA.**
   The serial same-band hard chains cap flow at the current-rung slice
   (6/day for JA) no matter how deep the pack is. Cheapest lever is
   pack-side, not engine-side: soften or fan out serial same-band
   prerequisites (e.g. keep one spine goal hard, make sibling topics
   parallel) in `curriculum/goals.yaml` — a validator-safe content edit,
   no engine change, rides the normal republish. **This is an owner
   pedagogy decision** (it changes teach-order guarantees), so it is
   dispositioned below, not implemented by this card.
3. **Sync with the republish window.** Both packs' fixes (this supply +
   the open FIX-M7/M8/M9 queues) reach learners only at republish
   (owner-gated RU-REPUBLISH-055-001 / JA-REPUBLISH-0410-001). New supply
   batches should land before those tags, or the republish ships into the
   same wall.

## Disposition (max one screen)

| pack | frontier runway | action now | owner decision needed |
|---|---|---|---|
| RU | ~1.0 mo; slice 12 (≤2 days) | card CONTENT-SUPPLY-RU-001: frontier sentence+lexicon rows (A2/B1) | none (start now) |
| JA | ~1.0 mo; slice 6 (≤1 day) | card CONTENT-SUPPLY-JA-001: frontier rows (A2 sentences urgent) | ladder softening yes/no (pack edit; parallel topic rungs) |
| both | — | align batches with republish tags | republish stays owner-gated |

Follow-up cards carry this memo as their read-first; no content was
authored by this audit card (diagnosis-only per contract).
