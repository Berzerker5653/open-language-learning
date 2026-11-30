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
