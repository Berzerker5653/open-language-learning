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
