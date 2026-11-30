# LEARNER-REVIEW-M7-001 — experience review (days 181-210, RU + JA)

Pass-3 standing metrics from the run-2 helper (`sim/exp-extra.json` +
`sim/exp-metrics.json` day arrays), logs unchanged since the walk. Chain:
lts-m7 (chained from lts-m6; raw-seed = days 1-180 both packs copied from M6
evidence). Fidelity selfcheck re-run against M6 official logs: PASS (ru
textnew 729 == M6 official, ja 476).

## Supply & novelty (the carried watch items)

- **RU pool horizon (R-15): HOLDING at the rebaseline.** textnew **703** in
  days 181-210 vs M6 729 / M5 507 / M4 652. Min-day 12, **no zero-day runs**,
  30/30 novelty days, newitems_nonreview 282 flat 8-10/day. No new supply
  batch landed this month — the 729-batch consumption is steady, and the
  horizon has NOT re-collapsed toward the M5 trough. Floor <550 not breached;
  no pool-audit escalation. Carry as watch: novelty still rests on episodic
  batches, not a lane.
- **JA sawtooth (R-18): persists, does NOT deepen.** supply flat 10/day
  (300/30-30 days), textnew 435 total, per-day troughs min **3** (M6 min 2,
  M5 min 2), peak 56 (M6 65). Same spaced-repetition interleave. Escalation
  trigger (troughs deepen) NOT met.
- Path locks **static again**: ru 823/158, ja 819/561 first==last day
  (static 5th month — R-9 carried).
- Practice opens: ru 1199 / ja 1200 (30/30 days).

## Offer strip (FIX-M3-REVIEW-QUEUE-001, 5th confirmation window)

- ru: 15 unique units, max consecutive same-unit **1**; ja: 27 unique units,
  max run **1**. Due totals grow honestly 776→916 (ru), tracking the 10/day
  supply. 5th consecutive green window — the fix holds at growing queue depth.
- RU strip composition: 11/15 units are on-ramp label units (cyrillic-*/
  numbers/classroom/self-intro) — R-16 proportion note carried; the STRIP
  aging-out question stays with curriculum.

## Drill repetition

- RU ceiling 30 persists: contrast items re-served 30x/30x/28x
  (palatalization brat/luk, stress muka) — same scheduler class as M4-M6.
- **JA ceiling dropped 15→6** (top item kanji.admin.hen 6; no ja.orth.*
  item appears in the top-repetition list at all). Measured on the frozen
  walk. CAUSAL NOTE, recorded honestly: the walk ran BEFORE
  ORTH-ONRAMP-WEAK-AGING-GATE-001 shipped (01:23 MST 2026-11-30), so the
  gate cannot be the cause of THIS month's drop; the ja.orth. absence is
  consistent with earlier mastery aging in the sim's skill growth. The
  shipped gate makes on-ramp orthography aging-out deterministic going
  forward (JA-ONRAMP-KANA-DRILL-AGING-001 decision).
- Orthography-recognition drills remain the top ru repeat tail (e 15, sh 9).

## Modality onboarding

- ru first-modality days unchanged (1/1/16 class): writing/listening/recall
  open day 16; ja all modalities from day 1 (chain-state artifact — carried).

## Keys-proof & mechanical integrity

- Graded submits: ru 2125 / ja 2091 occurrences, occurrence-key coverage
  clean (v1 exhausted / v2 wrong-text-accepted / v3 key-flip rotation all 0).
- Mech pass coverage 100% both packs (ru 3669 / ja 3139 worklist items,
  0 unchecked); failure classes paired-tooling as before (M6-D-011 carry).

## Fix-queue exposure (the month's story)

- FIX-M5-CONTENT-JA-001: shipped; all 9 strings proven gone from served text.
- FIX-M6-CONTENT-JA-001: shipped MID-AUDIT (13495364, 00:40 MST 2026-11-30);
  13/14 defective strings served days 181→ship, all 14 now 0 live pack hits;
  `てんぽ` row retired norm-correct (jmdict 店舗) — card body fix requested.
- FIX-M3-CONTENT-RU-002: 4th month `ready`; addendum-2 7/8 + M5 rows 13/19+
  tokens served; R-7 dispute tokens короче́/слаще́ served 25 hits each for
  the first time. This is the program's largest known-defect exposure and
  the fix lane needs priority behind the gate work.
