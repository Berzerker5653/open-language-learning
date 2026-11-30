# LEARNER-REVIEW-M9-001 — experience review (days 241-270, RU + JA)

Pass-3 standing metrics from the run-1 helper (`sim/exp-extra.json` +
`sim/exp-metrics.json` day arrays), logs unchanged since the walk. Chain:
lts-m9 (chained from lts-m8; lts-m8 never mutated). Pack verification
INSTEAD of reinstall: installed packs byte-identical to HEAD dev tree
(diff -rq excl. media empty; repaired p18/p20 wavs md5-match repo) — chain
already carries ru 0.5.5 / ja 0.4.10 == HEAD since the M8 refresh.
Fidelity selfcheck re-run against the M8 official window_211_240 per-day
arrays: PASS exactly (ru 663/292, ja 596/300) before any number was trusted.
Profiles per contract pins, `--from-day 241 --profile-id` used; practice>0
all 60 days. Worklist ru 3842 / ja 3590.

## Supply & novelty — TWO ESCALATIONS TRIGGERED THIS MONTH

- **RU pool horizon (R-15): BREACHED — ESCALATION 1.** textnew **533** vs
  M8 663 / M7 703 / M6 729 — third consecutive decline, and the -130 step
  overshot the early-warning line straight through the floor. **533 < 550
  floor** → pool-depth audit escalation (contract trigger; POOL-DEPTH-
  AUDIT-001 opened). Zero-day runs: none (min-day 3, max starvation run 0;
  newitems_nonreview 291 flat 9-10/day; 30/30 novelty days). The starvation
  is *lexical-novelty* starvation: the SRS keeps serving (review 915/1210
  plan serves) but the fresh-text pool is thinning toward episodic-supply
  dependence.
- **JA sawtooth (R-18): BELOW BAND — ESCALATION 2.** supply card nominally
  10/day but **newitems_nonreview fell to 8,6,6,6,6 in days 266-270 —
  first month the ja queue itself throttles**, and textnew troughs hit
  **0 (days 268, 270) and 1 (days 266, 269)** — the band is 2-3 (M5 2,
  M6 2, M7 3, M8 2), so the trough DEEPENED below band, which is the exact
  contract escalation trigger. textnew total 469 (M8 596). Peak day 254=29.
- Path locks **static seventh month**: ru 823/158, ja 819/561 first==last
  day (R-9 carried).
- Practice opens: ru 1195 / ja 1159 (30/30 days both).

## Offer strip (FIX-M3-REVIEW-QUEUE-001, 7th confirmation window)

- ru: 14 unique units, max consecutive same-unit **1** — seventh
  consecutive green RU window (due 1072→1194, honest SRS accumulation,
  R-12 carried).
- **ja: 22 unique units, max run 2 (`ja.unit.politeness-basics`) — FIRST
  ja consecutive repeat** (M2-M8 all ≤1). One repeat event is far from the
  M3-era failure shape (which was multi-day lock); recorded as WATCH for
  M10, not escalation. ja due 1137→1298.
- RU strip composition unchanged: 11/14 units on-ramp label units (R-16).

## Drill repetition + FIRST DETERMINISTIC ORTH-AGING-GATE WINDOW

- RU ceiling **30x class persists**: brat/luk 30, muka 28 (M4-M7 class).
  Orth tail: **ru.orth.cyrillic.z 27** (M8 18 — it went UP), n 16, r 14,
  zh 14. repeat_items_gt2: ru **21** (M8 18).
- **JA ceiling back to 30x** (M8 22 on the same 0.4.10 pack — now
  comparable): ja.lex.city.shina, admin.yoyaku-jima, admin.maichi (the
  latter two are FIX-M6-row ids reused by the fixed surfaces).
  repeat_items_gt2: ja **7** (M8 9).
- **ORTHOGRAPHY AGING GATE (ORTH-ONRAMP-WEAK-AGING-GATE-001), first
  deterministic window: GATE VISIBLE IN JA.** ja.orth.* items NO LONGER
  top the repetition list — max **2x** (ja.orth.kata.u) vs **hira.rya 14x
  in M8** under the same pack. The M8 walk's below-bar rya has aged out of
  the top repetition band exactly as the shipped semantics predict.
  **OPEN QUESTION (R-16)**: the RU analogue did NOT improve —
  ru.orth.cyrillic.z squats at 27 (up from 18). RU orth items are
  `#orthography-recognition` drill tiles whose derived mastery apparently
  stays below the Independent+ bar in this sim's growth model, or the gate
  does not key RU tiles; needs a deterministic follow-up read of the gate
  vs RU tile mastery (recorded, no defect row without evidence).

## Fix-queue exposure (the carried story — see defect-ledger.md section)

All 7 FIX-M3 addendum-4 rows counted individually (not spot-checked);
6th-month queue still bleeding in the pre-fix sim chain: worst хо́лодное
68/30d; R-7 rotation returned короче́ 31/7d + слаще́ 28/8d from ZERO as
predicted. FIX-M7-JA かふく 43/2d, FIX-M8-JA rows bleeding hard (のうほうしょ
404/8d, とうか 270/7d). **ALL of FIX-M3/M7/M8-JA shipped repo-side on
2026-11-30 (commits 9be22007, e4997dd7, 95026717) while this card was in
flight** — exposure above is the pre-republish sim state; the queues clear
learner-side only at the republish window (owner-gated RU-REPUBLISH-055-001
/ JA-REPUBLISH-0410-001). FIX-M5/M6-JA re-confirmed ZERO (orth-tile
attribution proof in sim/exposure-orth-attribution.json).

## R-6/R-10 quantification (4th month)

**21/3590 = 0.6%** served all-hiragana long-vowel units — lowest yet
(M6 0.9%, M7 0.8%, M8 1.1%). Still an owner ruling, not a defect.

## Mechanical integrity (RUN 1, banked)

- Mech pass 100% coverage both packs (ru 140 fail / 114 warn, ja 94 / 35 —
  same paired-tooling classes as M5-M8, no new class).
- Keys-proof CLEAN: ru 2135 / ja 1923 graded submits, v1/v2/v3 all empty.
- ASR: RU 1182/1183 ok (0.08% — best yet; single flag is the already-
  dispositioned class, double-audited), JA 1556/1684 (7.6%, stable band).
  defect-ledger.md M9-D-019/020.
