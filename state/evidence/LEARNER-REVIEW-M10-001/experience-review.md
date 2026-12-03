# LEARNER-REVIEW-M10-001 — experience review (days 271-300, RU + JA)

Pass-3 standing metrics from `sim/exp-extra.json` + `sim/exp-metrics.json`
day arrays, logs unchanged since the walk. Chain: lts-m10-{ru,ja} (copies
of lts-m9; lts-m9 never mutated). Fidelity selfcheck of m10_helpers on the
M9 official window_241_270 arrays reproduced EXACTLY (ru 533/291,
ja 469/282) before any number was trusted. RU pack trust gap closed
manually (hand-built 0.5.5 = HEAD text + hardlinked media; supply-row
audio absent BY DESIGN, ADR-0024); JA via engine install_pack 0.4.13 +
uncommitted audio merge (text byte-identical to HEAD). Profiles per
contract pins; --from-day 271; practice sanity texts_sample=40 all 60
days; worklist ru 4484 / ja 3526.

## Supply & novelty — BOTH M9 ESCALATIONS RECOVERED

- **RU pool horizon (R-15): RECOVERED.** textnew **591** vs M9 533 /
  M8 663 — back ABOVE the 550 floor (first non-declining month;
  CONTENT-SUPPLY-RU-001 landed mid-window). newitems_nonreview 294,
  9-10/day all 30 days, zero starvation days. NOT fully recovered to
  M7-M8 levels — watch one more month before closing R-15.
- **JA sawtooth (R-18): RECOVERED.** textnew 527 (M9 469), trough days
  min **6** — back inside/above the 2-3 band floor, and the nonreview
  queue served **10/day every day** (M9 throttled to 6-8 late-window).
  CONTENT-SUPPLY-JA-001 wave visible from day ~276 (peak 85).
- Path locks **static eighth month**: ru 823/158, ja 819/561 first==last (R-9).
- Practice opens: ru 1194 / ja 1196 (30/30 days).

## Offer strip (FIX-M3-REVIEW-QUEUE-001, 8th window)

- ru: 16 unique units, max run **2** (`ru.unit.a1.personal-details-07`)
  — one repeat event after seven consecutive all-1 windows: WATCH for
  M11 (M9 ja precedent: one event != lock shape), due 1202→1365.
- **ja: 29 unique units, max run 1 — GREEN.** The M9 max_run-2
  (politeness-basics) did not repeat; watch closed. due 1302→1426.

## Drill repetition + orth-aging

- RU ceiling 30x class persists (brat/luk 30, muka 28). Orth tail:
  **ru.orth.cyrillic.z 24** (M9 27 — first DECLINE, still top orth
  tile; repeat_items_gt2 ru **12** vs M9 21).
- JA ceiling 30x (shina/yoyaku-jima/maichi — two are FIX-M6-row ids
  reused by fixed surfaces); ja.orth top 23 (kanji.admin.hen) — aging
  gate semantics unchanged from M9 (ja orth out of top band holds;
  R-16 RU-side open question carried).

## Fix-queue exposure — SEE DEFECT LEDGER C1/C2 (headline, NEGATIVE)

Republish LANDED (0.5.6 + 0.4.13, 2026-12-01) and the published archives
are byte-identical to HEAD across all 957/992 text files — so the walk
exposure IS the published-archive proof. FIX-M3 addendum-4 rows were
NEVER fixed repo-side and rode the new archives (13+ surfaces live in
0.5.6; neither sidecar nor allowlist covers them). M9-D JA rows likewise
rode 0.4.13 (8 of 15 surfaces live incl. とうきょとどけ 103 hits).
FIX-M7/M8/M5/M6-JA surfaces: ZERO-confirmed. Queue position re-asserted
for M11 with escalation.

## R-6/R-10 quantification (5th month)

21/3526 = **0.6%** served all-hiragana long-vowel units (M9 0.6%, band
0.6-1.1%). Owner ruling still pending.

## Mechanical integrity

- Mech pass 100% coverage both packs: ru 92 fail / 150 warn (worklist
  4484), ja 12 / 35 (3526) — paired-tooling classes only (answer.
  key-conflict + item.shape-drift pairs; M5-M9 posture, no new class).
- Keys-proof CLEAN: ru **2248** / ja **1934** graded submits; v1/v2/v3
  all empty.
- ASR (omarchy ~/lts-m10, md5-gate 9b02b51c == HEAD, pilot-20 LANDED
  before full chain): ru **1413/1413 ok (100.0% — first perfect month)**;
  ja **1400/1486 ok (94.2%; 68 ratio + 18 duration flags, stable band
  vs 7.6% M9)**. ja summary-print KeyError('ratio') = known cosmetic
  post-print, rows intact (M9 record).
