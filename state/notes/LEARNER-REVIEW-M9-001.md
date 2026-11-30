# LEARNER-REVIEW-M9-001 — audit the Month-9 learner experience (days 241-270, RU + JA)

Same frozen contract as LEARNER-REVIEW-M1..M8-001 (read
state/notes/LEARNER-REVIEW-M1-001.md first; it is the contract). Chained from
the M8 card per the owner's per-month program.

## M8-informed focus (defect distribution carried forward, 2026-11-30)

- **Fix-queue exposure remains the story**: FIX-M3-CONTENT-RU-002 enters its
  6th month `ready` and now carries M8 addendum-4 (7 rows — ledger
  M8-D-001..007: выхо́дные→выходны́е, the `Это ___ да` template, крова́ть
  transposition, Се́годня sentence-template stress x2, обяза́нности,
  де́длайн; see state/evidence/LEARNER-REVIEW-M8-001/defect-ledger.md).
  Before the content audit: if shipped, prove exact strings gone from served
  text; if not, re-count served-day exposure. M8 rotation was redistributed
  hard (worst хо́лодное 94/30d; короче́/слаще́ fell back to ZERO after 25 each
  in M7) — the worst string changes month to month, so count all rows, don't
  spot-check. FIX-M5/M6-JA-001 both SHIPPED — re-confirm 0 exposure at the
  republish window (catalog re-pin owner-gated via RU-REPUBLISH-055-001/
  JA-REPUBLISH-0410-001).
- **FIX-M7-CONTENT-JA-001 (かふく/回復)**: M8 exposure 16 hits / 2 days —
  still `ready` at M8 close. Count again; escalate the queue-position
  question if still unshipped in M9.
- **NEW from M8**: FIX-M8-CONTENT-JA-001 (16 rows M8-D-008..023 — wrong-
  reading とうか/ほけんじょう/のうほうしょ/さげん, non-words とらいおん/
  ちゅ/ぱてん/ますーじ/きょうふきん, the 気を中止します frame x2, きお/さいてい
  きお truncations with a BAKED audio manifest, コーヒーは国がありますか).
  Count its exposure like any other queue row.
- **RU pool horizon (R-15)**: 663 (M7 703, M6 729, two consecutive declining
  months, no new supply batch). Floor <550 or zero-ish day runs → escalate
  to pool-depth audit. A third ~-40 step lands inside the floor band, so
  treat a sub-620 read as the early-warning signal even if >550.
- **JA sawtooth (R-18)**: troughs back to the 2-3 band (min 2 x2 days),
  escalate only if deepening BELOW the band.
- Re-confirm FIX-M3-REVIEW-QUEUE-001 (6th window, cheap — 6 green) and drill
  ceilings (ru 30x class persists; ja 22x on the 0.4.10 pack is the new
  baseline, the M7 6x figure was old-pack and non-comparable). **M9 is the
  first deterministic observation window for ORTH-ONRAMP-WEAK-AGING-GATE-001**
  — record whether ja.orth.* items still top the repetition list (M8 saw
  hira.rya 14x below the mastery bar).
- **R-6/R-10 owner ruling still pending** — served-unit share now thrice
  quantified: 24/2712 (0.9%) M6, 25/3139 (0.8%) M7, 37/3472 (1.1%) M8. If
  the owner rules katakana, an addendum batch is required; if hiragana, the
  known-limit class stays parked.
- **MANDATORY adjudication rule unchanged (M4-D-012/M5-D-007)**, M8 rubric
  stays (it produced 0/25 FP this month vs M7's 39%): (1) every RU stress
  claim MUST cite the Zalizniak-table placement number for the served
  surface; (2) every JA word claim MUST quote the jmdict entry (headword/
  gloss) — the M8 rule caught the compound-variant class that made 4/14 of
  M7's FPs AND refuted a loose controller spotcheck (のうほうしょ); (3)
  claims quoting strings absent from the raw served bytes are auto-FP.
- Carries: R-1..R-18 manifest updates, R-12 owner review-budget judgment,
  R-16 strip-label aging question (drill aging now deterministic — recheck),
  owner-intent pairs (D-013/M3-D-006/M4-D-007), R-7 dispute tokens
  rotation-dependent (zero in M8, will return).

## Method

Sim days 241-270 chained from `~/.hermes/sim-chains/lts-m8/{ru,ja}-data`
(copy to fresh lts-m9 dir, never mutate lts-m8; `scripts/sim_month1.py
--from-day 241 --profile-id <id>` MANDATORY flags; practice>0 sanity).
Profiles: RU `prof-1a922f83-a38e-4360-9936-05209a85d478`, JA
`prof-eb071f16-c8aa-4fea-b49f-ab4c6c7736f0`. Fidelity selfcheck of the month's
helper on the M8 official logs (state/evidence/LEARNER-REVIEW-M8-001/sim/raw,
window_211_240 per-day arrays) before trusting any number. Mech pass 100%,
per-chunk fresh-context verdicts (ja/ru disjoint lanes), keys_proof
granularity (day, contentId, modality), offer-strip + drill metrics pass-3.

## Acceptance

Same six bullets as M1-M8 (sim logs 241-270 both packs; mech pass 100%;
per-chunk verdicts; defect ledger with dispositions; residual manifest +
LEARNER-REVIEW-M10-001 created with this contract; gates.log under
state/evidence/LEARNER-REVIEW-M9-001/).

## RUN 1 HANDOFF (2026-11-30, board t_e8b2437d, iteration cap)

DONE this run (committed in this commit unless marked IN FLIGHT):
- Fresh chain `~/.hermes/sim-chains/lts-m9/{ru,ja}-data` (copy of lts-m8;
  lts-m8 never mutated). Pack-state verification INSTEAD of reinstall:
  installed packs byte-identical to HEAD dev tree (diff -rq excl. media: empty;
  repaired p18/p20 wavs md5-match repo). Chain already carries ru 0.5.5 /
  ja 0.4.10 == HEAD since the M8 refresh.
- Walk days 241-270 both packs, 60 raw logs, practice>0 all 60 days,
  WALK_COMPLETE markers in journal (units lts-m9-walk-{ru,ja}). Profiles per
  contract pins, --from-day 241 --profile-id used. Worklist: ru 3842 / ja 3590.
- FIDELITY GATE PASS before any number trusted: m9_helpers selfcheck
  reproduced M8 official window_211_240 per-day arrays EXACTLY (ru 663/292,
  ja 596/300).
- Mech pass 100% coverage both packs (ru 140 fail/114 warn, ja 94/35 —
  paired-tooling classes, M5-M8 posture). keys-proof CLEAN: ru 2135 /
  ja 1923 graded submits, v1/v2/v3 all empty.
- Exposure (sim/exposure.json): FIX-M3-RU 6th month served — worst
  хо́лодное 68/30d, в ку́хне 25/13d, короче́ 31/7d + слаще́ 28/8d BACK
  (were ZERO in M8 — rotation-dependent R-7, as predicted), еще́ 28/9d,
  тяжелее́ 30/7d, хорошее утро 11/7d; addendum-4 rows ALL bleeding
  (выхо́дные 4/2d, обяза́нности 8/2d, де́длайн 8/2d; крова́ть/Се́годня/
  Это___да template ZERO this month). FIX-M5/M6-JA: all defect surfaces ZERO
  with orth-tile attribution proof (exposure-orth-attribution.json —
  ぎゃ/にょ/ちゅ all under ja.orth.hira.* tiles or own plan entries, lexicon
  grep 0). FIX-M7-JA かふく **43 hits/2d (262,263)**. FIX-M8-JA: のうほうしょ
  404/8d, とうか 270/7d, ほけんじょう 116/5d, きょうふきん 92/3d, さげん 59/4d,
  ちゅ 42/11d (ATTRIBUTED LEGIT ORTH TILE — M8-D-014 defect tile shape NOT
  served this month: home_state hits are ja.orth.hira.chu items), きお-trunc
  29/2d, とらいおん/コーヒー-template/気を中止/ぱてん/ますーじ ZERO (rotation).
- Metrics: **RU textnew 533 — BELOW FLOOR 550** (M8 663, M7 703, M6 729 —
  third consecutive decline, -130 step) => CONTRACT ESCALATION: pool-depth
  audit. min-day 3, max starvation run 0. JA textnew 469, troughs **0 x2 days
  + 1 x2** — BELOW the 2-3 band => R-18 escalation trigger. Offer strip 7th
  window: ru 14 unique/max_run 1 GREEN; ja 22 unique/max_run **2**
  (ja.unit.politeness-basics) — first ja consecutive repeat, watch.
  Drill repetitions: ru 30x persists (brat/luk 30, muka 28, **ru.orth.cyrillic.z 27**);
  ja **ceiling back to 30x** (city.shina, admin.yoyaku-jima, admin.maichi —
  NOTE yoyaku-jima/maichi are FIX-M6-row ids reused by the fixed surfaces).
  **FIRST DETERMINISTIC ORTH-AGING WINDOW: ja.orth.* NO LONGER top the list**
  (max 2x; was hira.rya 14 in M8) — gate visible for ja; ru.orth.cyrillic.z
  squatting at 27 is the open question for R-16.
  R-6/R-10: **21/3590 = 0.6%** (M8 1.1%, M7 0.8%, M6 0.9% — 4th
  quantification, lowest yet; owner ruling STILL pending).
- ASR chain QUEUED on omarchy ~/lts-qa/lts-m9/m9_run_full.sh (waits
  CHAIN_DONE_M8 then ids present; pilot-20 -> ru 1183 -> ja 1684; md5 gate
  baked: scripts.md5=9b02b51c33bdcf0afedb3a929f30766f == repo HEAD, verified
  both sides this run; media trees + tmp/jmdict rsynced; CUDA_VISIBLE_DEVICES
  ='' verified in launch log; process alive 3202368).

REMAINING (RUN 2 recipe):
1. Pass-2: chunks READY (review/chunks/, 72 ru + 61 ja, 133 files + index)
   rubric READY (review/PASS2-RUBRIC.md, m9 paths). Run 6 fresh-context
   delegate lanes (ru 001-024 / 025-048 / 049-072; ja 001-020 / 021-041 /
   042-061), ja/ru disjoint children, each: read rubric + assigned chunks,
   write verdicts/<chunk>.md. NO-REVERIFY everything banked above.
2. Controller adjudication per M8 rubric (cite table placement / paste
   jmdict; absent-string auto-FP) -> defect-ledger.md (rows M9-D-001+;
   check FIX-M3 addendum-4 dups FIRST — rows already on the queue are
   NON-rows) + review/tally.json + raw-fixes.json.
3. Pass-3 experience-review.md (use sim/exp-metrics.json + exp-extra.json +
   walk logs; include the two ESCALATIONS: RU pool 533<550 and JA troughs
   below band; strip ja max_run 2 note; ORTH-aging observation writeup) +
   residual-uncertainty.md R-1..R-18 update (carry M8 shape).
4. FIX/audit card ceremony: RU+JA pool-depth audit (textnew escalation) as
   new card per card-first rule; queue-position escalation comment on
   FIX-M7-CONTENT-JA-001 board card (2nd month unshipped, 43 hits) and
   FIX-M8-CONTENT-JA-001 (new). LEARNER-REVIEW-M10-001 creation (copy M9
   contract shape, days 271-300, chained from lts-m9).
5. ASR tail: when M8 CHAIN_DONE lands the M9 chain runs pilot->ru->ja;
   collect asr-ru.jsonl/asr-ja.jsonl into sim/, ledger rows (M9-D-nnn),
   RU flags double-audit. Wake-cron for lts-m9-asr-ready if the tail needs
   to outlive the card.
6. gates.log (model on M8's shape incl. fidelity/pack-verification section),
   validate_handoff --require-explicit-ledger-records, task-state flip only
   at final close (currently in_progress), ledger commit, push,
   kanban_complete (no publish/tag).
