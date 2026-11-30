# POOL-DEPTH-AUDIT-001 — pool census & runway (2026-11-30)

Census source: `census.json` (this dir; program over the pack stores +
`~/.hermes/sim-chains/lts-m9/{ru,ja}-data/profiles.db` scheduler_state,
the level-0 sim learner's introduced set at chain day 270). Banding:
content band = goal band of the hosting unit(s); `UNREACHABLE` = rows
referenced by zero unit activities (fail closed for NEW seeding per
ORPHAN-CONTENT-001 — these are NOT supply until a unit claims them).

## Runway projection (at the 10/day nominal supply card)

| measure | RU | JA |
|---|---|---|
| frontier (A1+A2) content rows not yet introduced | **296** | **307** |
| → frontier runway @10/day | **~1.0 month** | **~1.0 month** |
| engine-eligible NEW slice, live probe @day-270 state | **12 items** | **6 items** |
| → days of supply at current ladder position (no new unlocks) | **≤1.2** | **≤0.6** |
| all-band content pool (units excluded, UNREACHABLE excluded) | 4652 | 4560 |
| → all-band runway @10/day (nominal — NOT reachable at measured unlock rates) | 15.5 mo | 15.2 mo |
| measured M9 new-nonreview flow | 291/30d = 9.7/day (at cap, slice→12) | 258/30d = 8.6/day (throttled 8,6,6,6,6 days 266-270) |

Probe method: `target/debug/lts-serve` on a hardlink copy of each lts-m9
chain data dir, `practice_plan {minutes:120}` — the progression lane is
capped far above 12 by that budget, so the returned `kind:"introduction"`
count IS the engine's current eligible-NEW cardinality. RU: 12 (6 lex +
6 sent). JA: 6 (3 lex + 3 sent). Raw probe outputs: `plan-probe.json`,
`plan-probe-ru.json` (this dir).

Both packs: **frontier runway < 2 months → follow-up content cards
created** (CONTENT-SUPPLY-RU-001, CONTENT-SUPPLY-JA-001).

## Band detail — pool (unintroduced) / total, content rows

RU: A1 lex 0/477 · A1 sent 0/132 · A2 lex 268/501 · A2 sent 3/129 ·
B1 lex 1011/1011 · B1 sent 47/233 · B2 lex 2025/2025 · B2 sent 444/444 ·
UNREACHABLE gram 135/135 (never taught).
JA: A1 lex 23/364 · A1 sent 0/86 · A2 lex 274/627 · A2 sent 5/218 ·
B1 lex 972/972 · B1 sent 146/168 · B2 lex 1928/1928 · B2 sent 290/328 ·
UNREACHABLE 231 (gram 73, lex 120, sent 38, kanji 0/28 reached).

**Sentences are the scarcest frontier row type in both packs**
(RU A2 sent pool 3, JA A2 sent pool 5). Lexicon pools are larger but
sit behind the goal ladder (root cause in `ja-throttle-root-cause.md`).

## Caveats
- The sim learner is one synthetic trajectory; frontier sizes transfer
  as ORDER-OF-MAGNITUDE, not as learner-specific truth.
- 8 RU / 5 JA introduced ids no longer exist as current pack rows
  (renames from the FIX campaigns); immaterial at this scale.
- Units counted separately in census.json (`unit` type): RU 20/90/102/
  203/403 unintroduced (on-ramp/A1/A2/B1/B2), JA 12/79/113/215/395 —
  unit count is a curriculum-depth measure, not a supply queue.
