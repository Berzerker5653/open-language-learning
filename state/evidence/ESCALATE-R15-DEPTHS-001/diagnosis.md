# ESCALATE-R15-DEPTHS-001 — RU textnew 229 < 550 re-collapse: diagnosis (2026-12-03)

**Verdict: not a starvation failure, not a ladder-unlock stall, not an offer/rotation
anomaly. Month 10's 591 was a single-month novelty event — the CONTENT-SUPPLY-RU-001
batch (259 rows, landed 2026-11-30) spent its entire fresh-text budget in month 10 via
`lesson_plan` whole-unit delivery. Month 11 measured the post-batch floor: no new RU
supply rows landed during the M11 walk, so textnew fell to the baseline its supply shape
implies (~190–230/mo). Without a new batch, month 12 projects ~150–190 and falls
further. The 550 floor is a monthly *novelty* metric: one batch buys exactly one
recovery month.**

## 1. What textnew actually measures (mechanism, from the walk logs)

`m11_helpers.py` counts, per day, served text strings (surface/reading/gloss/text/…)
never served before across the whole chain. Decomposing every first-seen string by the
serving response (`textnew-attribution.json`, totals reproduce the official
exp-metrics exactly for all four windows):

| window | total | practice_plan | practice_task | lesson_plan | other |
|---|---|---|---|---|---|
| RU M10 271–300 | **591** | 162 | 73 | **344** | 12 |
| RU M11 301–330 | **229** | 133 | 54 | **42** | 0 |
| JA M10 271–300 | 527 | 79 | 92 | **337** | 19 |
| JA M11 301–330 | 305 | 109 | 75 | **117** | 4 |

The collapse is almost entirely the `lesson_plan` stream: RU 344 → 42. The practice
baseline is stable (235 → 187; it shrank slightly because lesson waves pre-serve text
that practice would otherwise count later — see §2).

**The delivery amplifier:** the sim walker calls `lesson_plan` for every content id that
surfaces in a plan/practice task (~40 calls/day in both months — the call rate did NOT
drop). `lesson_plan` returns the **whole hosting unit's lesson**: every stage's full
`content` list. So one surfaced row opens the entire unit's text at once. In M10 this
produced 10 wave days (40–80 new texts; e.g. day 271 = comparisons-02 +
connected-messages-02, day 279 = instructions-02, …, day 297 = work-study-02) — each a
frontier unit whose lesson content had never been delivered. In M11 the lesson-debt
was already spent: one wave day (312: travel-02 catch-up, 29 lesson strings) plus
fragments (330: b1.respect-07 etc.).

## 2. Direct batch attribution (the smoking gun)

`batch-string-attribution.json`: the 259 supply rows (`lexicon/supply-2026-11-30.jsonl`
+ `sentences/supply-2026-11-30.jsonl`, unchanged since) ship 240 distinct text strings
(surface/display + reading + gloss/text).

* **174/240 batch strings first-served inside the M10 window** (271–300, up to 27/day
  on wave days) — 29% of M10's 591 directly; the lesson waves also carried the hosting
  units' never-served *old* rows (catch-up), which is why the wave total (344) exceeds
  the batch share.
* Only **66/240 first-served in M11**, a ~2/day trickle plus the 12-string day-312
  travel-02 catch-up. The batch simply had nothing left to say.
* Ratio per first-seen plan item: M10 = 591/294 = **2.01** new strings/new item (fresh
  rows carry ~3 strings each); M11 = 229/290 = **0.79** — most M11 introductions were
  batch rows whose text the learner had already consumed through lesson delivery.

This is the full answer to "what produced 591 → 229": one batch, one novelty month.

## 3. The card's root-question candidates, adjudicated

* **Queue throttling?** No. days_with_new 30/30, max_starve_run 0, flow 9–10/day
  (planner floor 5 slots at the sim's 25-min session + round-robin fill), identical to
  M10's shape. No starvation.
* **Unit-introduction budget exhausted (13 unique units, 295 introduction offers)?**
  Not the differentiator — M10's shape was the same (16 unique units, 297
  introductions, max_run 2). 13 units/30 days is this walker's normal frontier working
  set, in both the collapsed and recovered months.
* **Ladder unlock stall?** The path lock counts are *identical M9=M10=M11*
  (RU 823 units/158 locked). At day 330 the locks are: 152 B2 units, 4 capstones,
  `a2.jpast-03`, `b1.jprob-03` — **all A2 and all-but-two B1 units are unlocked.** M10's
  recovery did not come from unlocks either (the batch claimed *already-unlocked*
  frontier units); RU is not currently ladder-bound the way JA was.
* **What actually exhausted:** the frontier-band NEW pool and its novelty. Census
  re-run at day-330 state (`census-day330.json`, build-on on the audit's tool):
  RU frontier A1+A2 unintroduced = **257** rows (296 pre-batch @day270 → 556
  post-batch → −299 consumed in 60 days). A2 sentence pool = **3 rows** (sentences are
  again the scarcest type). JA = **229** (its Dec-1 batch is ~23 days from exhausted at
  the same 10/day burn). Both packs are back under the audit's 2-month runway red line;
  RU just showed it in textnew one month earlier because its batch landed one month
  earlier.

## 4. Structural note on the metric

The supply memo's ratio (textnew ≈ 1.83 × new-item flow) held in M10 (2.01) because
supply and textnew are both fed by fresh rows. When supply stops, the ratio decays
(0.79 in M11) because item flow keeps running on already-lesson-served rows — textnew
decouples *downward* from flow. Consequence: **the 550 floor is a leading indicator of
supply cadence, not of scheduler health**, and the only durable lever is landing
frontier-band rows every month (see `remedy-plan.md`). Metric redefinition is explicitly
NOT proposed mid-contract (M12 contract frozen).

## Evidence pointers

* Attribution: `textnew-attribution.json`, `batch-string-attribution.json` (this dir);
  computed with the m11_helpers parser over `state/evidence/LEARNER-REVIEW-M10-001/sim/`
  (chain 1–300) and `state/evidence/LEARNER-REVIEW-M11-001/sim/` (chain 1–330).
* Census: `census-day330.json` (this dir) vs audit's `../POOL-DEPTH-AUDIT-001/census.json`
  + `runway-table.md` + `docs/design/SUPPLY-CADENCE-2026-11.md`.
* Ladder state: `state/evidence/LEARNER-REVIEW-M11-001/sim/raw/ru-day330.json`
  `unit_path`; lock series in M9/M10/M11 `sim/exp-metrics.json`.
* Engine: `apps/desktop/src-tauri/src/lib.rs` `progression_items` (unlocked-unit refs,
  curriculum order), band-leak guard at lib.rs:3041+; planner floors/caps
  `crates/scheduler/src/planner.rs`; walker session budget
  `scripts/sim_month1.py` (minutes: 25).
