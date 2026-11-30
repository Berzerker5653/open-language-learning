# LEARNER-REVIEW-M8-001 — experience review (days 211-240, RU + JA)

Pass-3 standing metrics from the run-1 helper (`sim/exp-extra.json` +
`sim/exp-metrics.json` day arrays), logs unchanged since the walk. Chain:
lts-m8 (chained from lts-m7; never mutated lts-m7). Packs refreshed to HEAD
dev packs **ru 0.5.5 / ja 0.4.10** via install_pack with the HEAD-rebuilt
`lts-serve`. Fidelity selfcheck re-run against M7 official logs (window_181_210
per-day arrays): PASS exactly (ru 703/282, ja 435/300) before any number was
trusted.

## Supply & novelty (the carried watch items)

- **RU pool horizon (R-15): HOLDING.** textnew **663** in days 211-240 vs
  M7 703 / M6 729 / M5 507 / M4 652. Min-day 7, **no zero-day runs**
  (three consecutive 7-day days 237-239 are low, not zero), 30/30 novelty
  days, newitems_nonreview 292 flat 9-10/day. No new supply batch landed;
  second consecutive month of slow steady decline from the 729 batch.
  Floor <550 NOT breached (663 is 113 above it); no pool-audit escalation
  per contract trigger. Carry as watch — a third declining month without
  supply would reach the floor band.
- **JA sawtooth (R-18): back to the old band, not below it.** supply flat
  10/day (300/30-30 days), textnew 596, per-day troughs min **2** on two
  days (M7 min 3, M5 min 2, M6 min 2 — inside the historical band), peak
  106 (day 216; M7 56). Escalation trigger (troughs *deepening* below the
  band) NOT met.
- Path locks **static sixth month**: ru 823/158, ja 819/561 first==last day
  (R-9 carried).
- Practice opens: ru 1200 / ja 1196 (30/30 days both).

## Offer strip (FIX-M3-REVIEW-QUEUE-001, 6th confirmation window)

- ru: 14 unique units, max consecutive same-unit **1**; ja: 25 unique units,
  max run **1**. **Sixth consecutive green window** — the fix holds at
  growing queue depth (ru due 921→1068, ja due 960→1130; honest SRS
  accumulation tracking 10/day supply, R-12 carried).
- RU strip composition: 11/14 units are on-ramp label units (cyrillic-*/
  numbers/classroom/self-intro/everyday/personal-details) — R-16 note
  carried; STRIP aging-out still unjudged (drill aging shipped; strip is a
  different surface).

## Drill repetition

- RU ceiling **30x class persists**: palatalization brat/luk 30, stress
  muka 28 — same scheduler class as M4-M7. Orth tail: r 20, z 18, n 13,
  soft-sign 9.
- **JA ceiling 22** (ja.lex.city.shina comprehension-listening; M7 measured
  6). HONEST COMPARABILITY NOTE: the M7 6-ceiling was measured on the frozen
  OLD-pack walk; this walk runs packs ru 0.5.5/ja 0.4.10 post-republish-
  candidate content, so the jump is NOT a causal regression claim — item
  identity also shifted (the fixed チャーハン row keeps the legacy `shina`
  id). Second entry: **ja.orth.hira.rya 14x despite the shipped
  ORTH-ONRAMP-WEAK-AGING-GATE-001** — the aging gate keys on binary mastery
  at Independent+, and this walk's sim skill growth left rya below the gate;
  recorded as a note, not a defect (gate shipped after M7 walk; first
  deterministic measurement window is M9).
- repeat_items_gt2: ru 18, ja 9.

## Modality onboarding

- ru first-modality days unchanged (contrast/orth day 1; writing/listening/
  recall/encoding day 16). ja all modalities day 1 (chain-state artifact —
  carried unchanged).

## Keys-proof & mechanical integrity

- Graded submits: ru **2223** / ja **2080** occurrences, occurrence-key
  coverage CLEAN (v1 exhausted / v2 wrong-text-accepted / v3 key-flip
  rotation all empty). Grading clean.
- Mech pass coverage 100% both packs (ru worklist 3983 items, ja 3472,
  0 unchecked); failure classes paired-tooling as before (ru 184 fail/81
  warn, ja 98/28 — M7-D-012 posture unchanged).

## Pass-2 fresh-context lanes + controller adjudication

- 9 lanes (ja/ru disjoint), 135 chunks, 3216 items: ru 1522 ok / 8 raw fix
  claims, ja 1385 ok / 17 raw. Controller adjudication per M4-D-012/M5-D-007
  + the hardened M8 rubric: **23 valid new rows (7 ru, 16 ja), 1 existing-
  queue duplicate, 1 controller reclass to known-limit, 0 FP**. Quote
  integrity 25/25 lane-quoted strings found verbatim in served raw bytes
  (M7 FP rate was 39% — the hardening (cite table placement / paste jmdict /
  raw-byte quoting) worked this month). Includes one CONTROLLER CORRECTION
  of the M7 spotcheck (のうほうしょ 'variant' dismissal refuted by direct
  jmdict scan of 納付書). Full evidence: review/tally.json + verdicts/.

## Fix-queue exposure (the month's story again)

- **FIX-M3-CONTENT-RU-002 (ready, 5th month)** — addendum-2/3 served-day
  exposure (sim/exposure.json): хо́лодное **94/30d** (worst this month),
  в ку́хне 32/21d, Хорошее утро 26/16d, обе́д 20/8d, еще́ 8/3d, Добро́ 3/3d,
  трина́дцать/побе́да/при́вычно/непри́вычно/прие́мная 4/2d each, плате́ж/
  сче́т/а́кция 2/1d each. **Zero this month**: короче́/слаще́ (were 25 each
  in M7 — R-7 dispute tokens went quiet), ябло́ко, за́висит, по́может,
  поме́шает, пи́ем, го́стья, иначе, Вечеро́м, я́иц, врачи́ха, вы́берите,
  тяжелее́. Exposure magnitude is the same bleed, redistributed by rotation.
  This is now the program's largest known-defect exposure for the 5th
  month; fix lane needs priority behind the gate work.
- **FIX-M5-CONTENT-JA-001 (SHIPPED)**: all 8 remaining defect surfaces
  **ZERO** in the fresh 0.4.10-pack walk (ぎゃ 69 hits are the legitimate
  `ja.orth.hira.gya` lesson tile — attribution proof in
  sim/exposure-orth-attribution.json). CONFIRMED RESOLVED.
- **FIX-M6-CONTENT-JA-001 (SHIPPED)**: all 13 defect surfaces ZERO (にょ 71
  hits = `ja.orth.hira.nyo` tile + 1 kana-drill occurrence, lexicon grep 0;
  attribution in exposure-orth-attribution.json). CONFIRMED RESOLVED.
  Republish-window confirmation is repo-side only (catalog re-pin stays
  owner-gated via RU-REPUBLISH-055-001 / JA-REPUBLISH-0410-001).
- **FIX-M7-CONTENT-JA-001 (ready)**: かふく **16 hits / 2 days** (230-231)
  — new queue row, counted in ledger.

## R-6/R-10 served-unit share, properly quantified

- M8: **37/3472 = 1.1%** all-hiragana long-vowel loanword surfaces
  (M7 official 25/3139 = 0.8%; M6 re-measure 24/2712 = 0.9%). Class stable
  and small at served-text level; owner katakana-vs-hiragana ruling still
  the only gate that resolves the family (ますーじ-style pack misspellings
  are tracked separately as defects, not policy).
