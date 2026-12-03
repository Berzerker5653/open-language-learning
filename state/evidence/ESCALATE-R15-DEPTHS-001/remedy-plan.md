# ESCALATE-R15-DEPTHS-001 — depth/rotation remedy plan (2026-12-03)

Decision + plan only — this card changed no pack content and no engine code.
Builds on POOL-DEPTH-AUDIT-001 (`census.json`, `runway-table.md`,
`ja-throttle-root-cause.md`) and `docs/design/SUPPLY-CADENCE-2026-11.md`; no pool
audit was re-run from scratch (only the audit's own `tools/pool_census.py` algorithm
re-anchored to the day-330 introduced-set — `census-day330.json`).

## D1. Supply cadence is the remedy; batch cadence is the failure mode

The audit's cadence recommendation (≥250 new rows/month/pack) was correct but the
*operational shape* failed: one 259-row batch was landed once (Nov 30), producing one
recovery month (M10 = 591) and one collapse month (M11 = 229). The novelty of a batch is
front-loaded by `lesson_plan` whole-unit delivery and exhausted in ~25–30 days at the
observed 10-item/day burn.

**Decision D1-a: move RU and JA to a rolling supply cadence: one frontier batch every
2 weeks, ~130–160 rows each (100–120 lexicon + 40–60 sentences), instead of one monthly
batch.** Two half-batches per month means the frontier always contains rows the learner
has not yet reached (a batch lands while the previous one is still being consumed), so
textnew never sees an empty runway; expected steady state 400–700/month.

**Decision D1-b: sentence pool is the binding row type — set an explicit floor.** RU A2
unintroduced sentences = 3 at day 330 (JA A2 = 206 total-band but sentences historically
the scarcest). Every future supply batch must include ≥40 sentence rows or the batch is
rejected at acceptance; a dedicated sentence-heavy batch is warranted when a band's
sentence pool < 50 (true for RU A2 now).

**Decision D1-c: target frontier pool ≥ 900 rows/pack** (audit's own 3-month buffer
number). Current: RU 257, JA 229. At ≥250 rows/month with 200-row burn that is ~3
months of cadence away; D1-a accelerates it.

## D2. Do NOT fix RU via the ladder; keep the ladder lever JA-only

Measured (day-330 `unit_path`): RU locks are 152 B2 + 4 capstone + `a2.jpast-03` +
`b1.jprob-03`. All A2 and effectively all B1 units are unlocked, and RU held the
10/day flow for three straight months. RU's constraint is frontier *row pool*, not
ladder pacing — the JA-style ladder softening (27d91274, owner grant) has no applicable
edge on RU's A2 spine today. JA remains ladder + depth joint; its softening is already
landed and its remaining issue is depth (229) → same cadence as D1-a.

## D3. Rotation/depth proposals that are NOT worth engine work

* Offer rotation (13–16 units/month, max_run 2, ~10 introductions/day, per-modality
  caps per objective) matches spec (FIX-M1-PROGRESSION-001) and showed no starvation in
  any month. The planner's per-objective floors work as designed.
* Lesson amplification (`lesson_plan` whole-unit delivery) is a *feature*: it pre-serves
  unit content so introductions land on warm material. Reversing it to stretch novelty
  would be gaming the metric — explicitly rejected.
* Unlock-rate changes: see D2.
→ No engine card proposed. If a future month shows flow < 8/day with a healthy pool,
  re-open the planner question then (evidence-gated, not pre-emptive).

## D4. Follow-up cards (created by this card on the board, not authored here)

1. **CONTENT-SUPPLY-RU-002** — RU frontier supply batch #2: ≥130 lex + ≥40 sent rows
   claimed by A2-unlocked + B1 frontier units, ASR-gated, sentence-heavy emphasis
   (A2 sentence pool 3), acceptance: post-batch frontier re-run ≥ 500 with ≥ 40
   sentences added; no publish/tag (republish stays owner-gated).
2. **CONTENT-SUPPLY-JA-002** — JA frontier supply batch #2 (same shape; ladder already
   softened, depth is the constraint).
3. **SUPPLY-CADENCE-OPS-001** — operations card: encode rolling 2-week supply cadence
   (D1-a) as recurring planner stocking + a board-level rule that no supply-relevant
   month may start with frontier < ~350/pack; census tool re-anchor to the live chain
   each month (30 lines, `tools/pool_census.py --chain` flag, not authored here).
4. R-15 stays open with the contract's own exit rule (two consecutive months ≥ 550).
   M12 will carry the breach or recovery — expected shape with D1-a executed in
   December: M12 ≈ 350–500 (still < 550, honest), M13 ≈ 500–700. The card body should
   tell the M12 reviewer to report supply-landed date + frontier at walk start so the
   month number is interpretable.

## Coordinate with POOL-DEPTH-AUDIT-001

The audit artifact itself stays closed and immutable; the day-330 delta record lives in
this card's `census-day330.json` (frontier 257/229 — both packs remain under the
audit's 2-month red line after exactly one batch each) and its `comparison` block
tracks the audit's own anchor points (296/556 → 257 RU). The cadence recommendation is
updated from monthly to rolling 2-weekly (D1-a) **in this card and the follow-up cards
only** — the audit's memo (`SUPPLY-CADENCE-2026-11.md`) is left as the historical
record of what was known at 2026-11-30.
