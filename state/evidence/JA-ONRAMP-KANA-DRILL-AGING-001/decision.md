# JA-ONRAMP-KANA-DRILL-AGING-001 — decision record

Date: 2026-11-29 · Board: t_4772e729 · Owner of decision: curriculum (default)

## Verdict
OPTION 1 — age on-ramp orthography rows out of the weak-skill review
rotation once per-item derived mastery reaches `Independent`.
Option 2 (rubric re-pin, annotate-only) rejected.

## Grounds
- M5 evidence: 9 bare-youon drills served, 8/9 accepted by pass-2 reviewers
  → the items are not weak; they squat the weak lane (`weak_share` 0.3).
- Option 2 hides the symptom from the audit but keeps the learner-facing
  defect: month-1 drills presented as month-6 weaknesses.
- Withhold-and-restore precedent exists on the exact route: band lock
  (SESSION-SEQUENCE-001) and encounter-before-test (ENCOUNTER-BEFORE-TEST-001)
  retain() gates in apps/desktop/src-tauri/src/lib.rs.
- Memory/due-review lane untouched → genuine kana decay still resurfaces via
  spaced review; only the false "weak-skill" label goes away.

## Fact-check correction
Card body pointed at `reading.rs` for review selection; that file is display
scaffolding only. The real surface is the `weak_skills` candidate build in
apps/desktop/src-tauri/src/lib.rs (≈3522 filter, ≈3599/3611 retain gates).

## Follow-through
Board card ORTH-ONRAMP-WEAK-AGING-GATE-001 implements the gate (engine
change, not a data patch), RU+JA symmetric, with a measurement-first step on
confidence derivation for orthography-recognition passes.
