# REVIEW-FIX-JA-STORIES-QA-BAND-001 — two-axis review of the story-band gate change

## Origin
Planner pairing card for FIX-JA-STORIES-QA-BAND-001 (board t_cfd94e72, closed
2026-12-14; fix 915fdfda, ledger 356abbf3) — a lane that CHANGED A VALIDATOR
RULE (tools/qa_stories.py band resolution + section gating), so the review
leans hardest on gate integrity.

## Scope (frozen by the board card)
(a) SPEC: diff does exactly what the reviewed card asked, flag extras/omissions.
(b) STANDARDS: repo conventions + ledger hygiene + GATE INTEGRITY (skip keyed
on measurable pack script; skip loud; structural/band/budget-resolution checks
stay active for ja; Cyrillic packs still run the pymorphy3 sections).
Re-run the narrow gates personally; never edit the gate or tests to pass.

## Verdict (2026-12-14, board t_b83f6b83)
SPEC **PASS** / STANDARDS **PASS with one note** → review-record outcome
**approved-with-notes**. Full citations:
state/evidence/REVIEW-FIX-JA-STORIES-QA-BAND-001/verdicts.md; reviewer
re-runs in the same dir's verify.log; machine record review-record.jsonl.

Key independent proofs (not copied from the lane):
- old tool (worktree at 915fdfda^) vs new tool against the SAME current ru
  pack: stdout byte-identical; ru JSON pack_cyrillic=True, 0 skips.
- reviewer-authored positive control on a synthetic Cyrillic pack: the new
  tool still ERRORs uncovered_lemma + stress_conflict (exit 1) — the RU
  morphology sections stay armed.
- reviewer-authored fresh band re-derivation (pool_census ja-chain mapping):
  a2/a1/a1 MATCH the landed keys, per-sentence tables reproduce.
- skip predicate = any-Cyrillic scan of pack sentence text
  (tools/qa_stories.py:158), never a pack name; NOTE-level findings print
  (only INFO suppressed, :307); unknown_band check sits outside the gated
  loop (:262-264) and is pinned by a ja-style no-band pack test.

## Finding filed
F-1: scripts/test_qa_stories.py pins are green locally but absent from the
python CI job enumeration (scripts/ci.sh:123-131, ci.yml:394-401 pattern) →
FIX-QA-STORIES-CI-WIRING-001 (board card + state/notes/FIX-QA-STORIES-CI-WIRING-001.md).

## Not defects (recorded so the planner does not re-litigate)
- ja vocab-BUDGET counting stays vacuous until a kana/kanji-aware gate exists;
  named in the fix lane's follow-ups. Disabling the RU check there was the
  honest move; the band key is forward-compatible metadata, schema-validated.
- on-ramp < a1 ladder choice for "frontier-most" is disclosed in
  band-derivation.md and matches goals.yaml's band vocabulary.
