# JA-ONRAMP-KANA-DRILL-AGING-001 — on-ramp kana/letter drills age into late-curriculum practice

Origin: FIX-M5-CONTENT-JA-001 (M5-D-005 row 2, bare-mora 「ぎゃ」) +
LEARNER-REVIEW-M5-001 M5-D-011 (RU cyrillic letter-name labels at day 122+).

## What was measured (not a data defect)
- Day-131 served item `ja.orth.hira.gya:orthographyrecognition` (reason
  weak-skill, kind review) is the ENGINE's designed review path for
  orthography rows taught in on-ramp unit `ja.unit.kana-hiragana-youon`
  (`languages/ja-JP/curriculum/units/014-kana-hiragana-youon.yaml`).
- Month-5 window served bare-youon kana drills 9 times (6
  orthography-recognition + 2 comprehension-listening + 1 recall-meaning,
  `state/evidence/LEARNER-REVIEW-M5-001/sim/raw/`), and pass-2 reviewers
  accepted 8 of them — only the one occurrence was flagged.
- The same shape exists RU-side (M5-D-011: 16-unit cyrillic letter-name
  rotation in the review strip at day 122+).
- No pack row is broken: `ja.orth.hira.gya` is correctly authored
  (symbol/reading/mnemonic) and legitimately taught. "Replace with ぎゃく /
  remove" (the raw verdict suggestion) would break the youon unit's teaching
  contract, so FIX-M5-CONTENT-JA-001 shipped it as known-limit and created
  this card instead.

## Decision needed (curriculum owner)
Pick one and record it here:
1. Age on-ramp orthography rows out of the weak-skill review rotation after
   a proficiency gate (e.g. once the letter-knowledge ladder is Independent,
   the `reading.rs:168` "on-ramp support" concept already exists engine-side).
2. Accept the spaced-review framing (kana drills stay forever; document as
   intended behavior and re-pin the learner-review rubric to annotate-only
   for orthography-recognition modality).

## Implementation sketch (for option 1)
Engine-side scheduler filter on `content_id` prefix `ja.orth.` /
`ru.orth.` with an age or mastery predicate — product-code card, NOT a data
patch. Keep both packs symmetric (RU letter labels share the mechanism).

## DECISION (2026-11-29, board t_4772e729): OPTION 1 — age out after a proficiency gate

On-ramp orthography rows leave the WEAK-SKILL rotation once per-item derived
mastery reaches `Independent`. The memory/due-review lane is untouched, so
genuinely decaying kana still returns through spaced review — the fix removes
the false "weak skill" framing, not the review path.

Why option 1 over option 2:
- Measured: 8 of 9 served drills passed review. These items are not weak;
  they occupy the scarce weak budget (`weak_share` 0.3, 40 s) that exists for
  skills the learner is actually still developing (planner.rs lane split).
- Option 2 only hides the symptom from the learner-review rubric while the
  learner-facing problem stays: month-6 learners keep seeing month-1 drills
  labeled as their weaknesses (docs/00 quality bar: capabilities unlock, not
  loss aversion).
- Option 1 has established code precedent: the weak-skill route already gets
  two withhold-and-restore retain() gates — band lock (SESSION-SEQUENCE-001)
  and encounter-before-test (ENCOUNTER-BEFORE-TEST-001) — with derived
  evidence left on disk. A third gate is the same shape.

Correction to the card body: the review-selection surface is NOT
`reading.rs` (that is display scaffolding only, `render_reading_display`).
The weak-skill candidate list is built by the caller of
`lts_scheduler::plan_session` in `apps/desktop/src-tauri/src/lib.rs`
(`weak_skills` filter on `confidence < WEAK_CONFIDENCE` ≈ lib.rs:3522, then
the two retain gates ≈ lib.rs:3599/3611). Gate the new predicate there.

Follow-up card: ORTH-ONRAMP-WEAK-AGING-GATE-001 (implementation; must first
verify per-item confidence actually rises with correct orthography-
recognition answers — if a persistently-passing drill stays below
WEAK_CONFIDENCE, the derivation, not the rotation, is the real defect).
