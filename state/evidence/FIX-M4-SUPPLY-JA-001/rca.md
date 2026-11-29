# FIX-M4-SUPPLY-JA-001 — RCA: JA pool wall (exactly-6/day, zero novelty in month 4)

Ledger M4-D-001 (LEARNER-REVIEW-M4-001, board t_d893d7f1): JA days 91-120
chained supply = exactly 6 non-review new items/day on 30/30 days, chained
first-seen texts 32 total, zero on 27/30 days. RU held 9-10/day.

All numbers below were produced by the frozen LEARNER-REVIEW-M4-001 parser
(`tools/m4_helpers.py`, fidelity-gated against the official M3 window before
any number was trusted — see gates.log G1).

## 1. The exactly-6/day is a structural clamp, not a pool-exhaust plateau

New-plan items per day <= `max_per_modality (3) x distinct modalities
present in the progression stream`. JA's progression stream carried exactly
2 modalities (recall-meaning + comprehension-listening) on 30/30 days —
shape set {(2,6)}. RU's carries 4 (production-writing +
orthographic-encoding added by the sentence stream) and time-binds at
9-10/day. The number 6 was the clamp floor, stable across the whole month.

## 2. Why JA's stream collapsed to 2 modalities: a frozen ladder frontier

- JA locked path units: 747/819 since day 63 (RU: 158/823 since day 33).
- The sentence/orthographic progression streams are fed by path units that
  never unlocked, so those modalities never entered the plan.
- The 6/day items were cross-modal restatements of already-seen words —
  which is why new-item counts kept ticking while textnew stayed 0.
- m2probe replay of the REAL M4 JA evidence DB against the engine's
  `derive + goal_derived_state` (probe/m2probe-ja-d120.txt): 46 hard
  goal->goal edges, ONLY 3 satisfied at d120. All 43 unsatisfied edges are
  Unseen bottlenecks (zero-evidence concepts) — none "evidenced but below
  threshold". The climb froze at depth ~2-3 of a ~46-rung serial chain.
- Root cause of the freeze: JA required_concepts were band-exclusive deep
  words, so every rung needs its own deep words drilled INDEPENDENT after
  its units unlock (paced promotion) — weeks per rung; the pool wall hits
  first. The ladder was statically climbable (the new guard PASSes the
  pre-fix tree — it only catches the strictly-dead variant) but empirically
  unclimbable.

## 3. The fix (pack data + tooling; engine untouched)

Mirror of the RU posture (630c685e): RU anchors ALL on-ramp/a1/a2/b1
hard-edge targets on 4 shared everyday words (measured RU edges:
(a1,shared)=26, (a2,*)=20, (b1,*)=36; b2 targets stay deep).

- `languages/ja-JP/curriculum/goals.yaml`: required_concepts of the 27
  unsatisfied low-band (on-ramp/a1/a2/b1) hard-edge TARGET goals
  re-anchored to 4 measured anchors — `ja.lex.time.ashita`,
  `ja.lex.objects.basu`, `ja.lex.greetings.ohayou-gozaimasu`,
  `ja.lex.greetings.konbanwa` — the most-drilled words claimed by UNLOCKED
  units, each already Independent/Retained on recall-meaning AND
  comprehension-listening with >=2 prompt families (35-48 listening events
  each). Report: report/goal-band-rewrite-report.json.
- `languages/ja-JP/manifest.yaml` 0.4.6 -> 0.4.7.
- NEW `scripts/check-goal-ladder-reachability.py`: static least-fixed-point
  guard for the strictly-dead rung class (self-test + ru + ja green —
  gates/ladder-guard.log). Follow-up candidate: chain-depth heuristic for
  the empirical-freeze class.
- Provenance: no new third-party content claimed — re-anchoring reuses the
  pack's own lexicon entries (measured from the learner evidence DB), same
  posture as FIX-M2-SUPPLY-RU-001.

## 4. Verification walk (days 121-150, chained from the M4 state)

Chain: raw-seed 1-120 (byte-copy of the M4 walk) + raw 121-150 (new walk,
unit lts-m4supplyja-walk, pack 0.4.7 snapshot over a COPY of the M4 chain —
the M4 dir was never mutated). Fidelity: re-parsing 91-120 through this
layout reproduces the official M4 ja arrays EXACTLY (32 / 180).

| metric (window 121-150)                 | M4 (91-120) | walk  | acceptance          |
|-----------------------------------------|-------------|-------|---------------------|
| non-review new items/day                | 6, 30/30    | 10, 30/30 | 8-10 band       |
| first-seen texts (textnew)              | 32 total    | 576 total | —               |
| days with textnew > 0                   | 3/30        | 30/30   | >=25/30             |
| progression shape (mods, new/day)       | {(2,6)}     | {(4,10)} | all 4 modalities |
| path units locked (end of window)       | 747/819     | 561/819 | —                 |
| distinct new content ids                | ~32         | 186   | —                   |

Unlock transition: day 121 immediately promoted 186 units (747->561 locked)
from evidence the chain had ALREADY accumulated — the re-anchored goals
became satisfiable without new drilling. No further promotions in the
window (paced promotion continues below the new supply rate). Supply
families among the 186 new content ids: ja.lex.narrative 80,
ja.sent.a2.* 56 (post/lostfound/phone unit sentences — the previously dead
sentence stream), ja.lex.work 45, ja.lex.transport 31: exactly the streams
the frozen ladder had sealed off.

Sanity: practice>0 on 30/30 days (40/day), 0 errored calls.

Parser note (honest): the engine planner advanced to session-planner-0.2.0
after the M4 walk (FIX-M3-REVIEW-QUEUE-001 lane) and now wraps
`home_state.plan` as {items, planner_version, ...}; the frozen helper sees
only the practice_plan mirror. A wrapper-aware extraction with per-day
item_id dedupe was cross-checked to produce IDENTICAL per-day counts
(exp-metrics.json `wrapper_aware_matches_frozen_helper: true`).

## 5. RU pool horizon (scope 4 — watch, no fix shipped)

RU held supply in month 4 (non-review new 8-10/day, 30/30 days) but the
tail shows reservoir depletion in the unlocked band:

| window (days)   | textnew/day avg | note                       |
|-----------------|-----------------|----------------------------|
| 91-97           | 22.4            | steady                     |
| 98-104          | 27.0            | steady                     |
| 105-111         | 26.4            | steady                     |
| 112-118         | 14.7            | decay begins               |
| 119-120 (d114-119 tail: 14,4,5,5,3,15) | 9.0 | volatile, low points |

Reservoir: 665/823 RU units unlocked (158 locked, incl. b2+ capstones —
the accepted locked-depth posture per 630c685e). Chain-wide RU textnew:
2266 (d1-90) + 652 (d91-120). At ~20-27 first-seen texts/day while steady
and decaying in the tail, the unlocked-band lexicon reservoir plausibly
thins around months 5-6; RU sentence-stream units (SENT production) are
the mitigation JA just proved. Recommendation for LEARNER-REVIEW-M5-001:
re-measure RU tail-week textnew and the unlocked-unit census; if the tail
keeps decaying, open a RU pool-depth card early (same recipe as this one,
no ladder defect is suspected for RU — its ladder was already anchored).

## No media touched

Zero media rows created or edited (curriculum goals.yaml + manifest
version only — no lexicon text/surface/audio rows), so no ASR verification
was applicable. Stated per contract in gates.log.
