# REVIEW-ORTH-ONRAMP-WEAK-AGING-GATE-001 — two-axis review (Pocock)

Lane under review: ORTH-ONRAMP-WEAK-AGING-GATE-001 (board t_a656ef0f)
- code commit `cc63163a` — feat(scheduler): `orth_aging_withheld` third weak_skills retain gate + 3 lib tests + measurement harness
- evidence commit `a2e7bca8` — measurement.md (M1-M4), gates.log, impl note, task-state flip to done

Reviewer: hermes-default (ai-assisted). Date: 2026-11-30.

## Verdict: APPROVED-WITH-NOTES

No blocking defects. One documentation defect (chore-level) + one hardening
observation below; neither changes shipped behavior. Planner may open a small
chore card for DEFECT-1; no FIX card required for the observation.

## Axis A — SPEC: PASS

Contract (ROADMAP acceptance + parent decision JA-ONRAMP-KANA-DRILL-AGING-001
option 1, state/notes/JA-ONRAMP-KANA-DRILL-AGING-001.md DECISION section):
on-ramp orthography rows at Independent ladder mastery are withheld from the
weak-skill lane (withhold-and-restore), due-review and progression lanes
untouched, engine tests pin RU and JA behavior, measurement-first verdict
recorded in measurement.md.

- **Gate keys exactly on derived orthography-recognition mastery at
  Independent+**: `orth_aging_withheld` matches
  `d.dimension == OrthographyRecognition` AND
  `state in {Independent, Flexible, Retained}` on the derived pair, scoped to
  the `ja.orth.` / `ru.orth.` prefix family. Nothing else fires the gate.
- **Withhold-and-restore, row never deleted**: the only production change is
  one `weak_skills.retain(...)` line filtering the local candidate vector in
  `build_plan`; derived rows and scheduler rows are untouched. A mastery drop
  returns the row (test `..._returns_when_mastery_drops` + measurement M4a→M4b
  reproduce-verified). Same shape as the two precedent retain gates.
- **Due-review / progression lanes untouched**: diff is insertions-only
  (527+/0− across 3 lib.rs hunks + the new test file — enumerated, no hidden
  hunk); no `due_reviews` line changed. The e2e test pins the exact contract:
  the aged Independent letter is NOT routed `WeakSkill` but IS still routed
  `DueReview`.
- **Measurement-first acceptance satisfied honestly**: the card allowed the
  answer to be "the derivation is the real defect" — the lane measured, found
  no derivation defect (fresh Independent conf 0.563 ≥ 0.5 already clears the
  lane), identified the true mechanism (recency decay, ~58 d to cross under
  0.5), and keyed the gate on ladder STATE accordingly. This is the honest
  negative result, not a masked premise.
- **Nothing out of scope**: code commit touches exactly
  `apps/desktop/src-tauri/src/lib.rs` + `crates/learner-model/tests/orth_aging_measurement.rs`.
  Fixture helpers (`install_letter_encounter_pack`, `seed_due_letter_row`)
  already existed at HEAD — not smuggled in.

Independent reachability audits performed by the review (SPEC depth):

1. **Cross-dimension withhold (checked, unreachable):** the predicate ignores
   `weak.dimension`, so a weak candidate on (orth content, other dimension)
   would be withheld by an Independent OrthographyRecognition pair. Measured
   as unreachable in current packs: the drill allocator gives `orth_ids` ONLY
   `OrthographyRecognition` (lib.rs dims table, kanji rows are a separate
   `ja.kanji.*` namespace with [RecallMeaning, OrthographyRecognition]), and
   the recall-meaning builder REFUSES orth targets — pinned by
   `ru-placement.journey.tsx:51` (`builder-refused:recall-meaning:ru.orth.cyrillic.`).
   So every weak candidate on orth content is OrthoRecognition-dimension, and
   the predicate's dimension key on the DERIVED pair is sufficient. See
   OBSERVATION-1 for defense-in-depth.
2. **`ja.orth.kanji.*` prefix alias (checked):** verified against pack data —
   the only `ja.orth.kanji` id in the repo is the SCRIPT declaration in
   `languages/ja-JP/language/orthography.yaml` (+ manifest scripts list), not a
   drillable content row; kanji drill rows are `ja.kanji.*`
   (`kanji/*.jsonl`). The gate therefore never withholds any kanji content.
   See DEFECT-1 for the stale comment claiming otherwise.

## Axis B — STANDARDS: PASS

- Commit hygiene: separate code (`cc63163a`) and ledger/evidence (`a2e7bca8`)
  commits; the ledger commit touches only evidence/notes/task-state. Task-scoped,
  message asserts only verifications recorded in gates.log.
- Ledger legality: task-state record legal (`done`, attempts 1, `updated`
  date-only, three existing evidence paths — verified on disk); ROADMAP
  `optional_tasks` pairing present; `validate_handoff.py
  --require-explicit-ledger-records` re-run at review HEAD: PASSED
  (pre-existing STORY-LISTEN-001 WARN unrelated).
- No weakened tests: zero deletions in the lane; all 7 new tests are additive.
- `cargo fmt --all --check` re-run green; targeted re-runs of the 3 lib tests
  (3 passed, 271 filtered — matching gates.log counts exactly) and the
  measurement harness reproduced ALL nine transcribed confidence/state values
  byte-identically to measurement.md (see verify.log).
- Red-at-HEAD methodology honestly labeled: gates.log opens by declaring the
  red run used a `#[cfg(test)]` no-op stub (dead-code warning corroborates),
  not literal HEAD; the reproduced routing `[DueReview, WeakSkill]` is the
  month-5 incident shape. Accepted as evidence.
- CODING_STANDARDS.md §B "confidence kept separate from correctness" is
  positively honored: the design explicitly demotes the confidence heuristic to
  a lane-selector and keys proficiency on the ladder state, with the
  justification measured rather than asserted.

## DEFECT-1 (docs accuracy, chore-level — planner may card)

The code comment (`orth_aging_withheld` doc), `state/notes/ORTH-ONRAMP-WEAK-AGING-GATE-001.md`
(§Implementation), and the task-state notes prose all assert a "deliberate
nuance": `ja.orth.kanji.*` shares the prefix and ages out too. That namespace
does not exist as content (kanji drill rows are `ja.kanji.*`; `ja.orth.kanji`
is a script declaration only). Behaviorally inert, but the comments promise
coverage that cannot be exercised and would mislead a future reviewer auditing
kanji handling; the unit-test fixture `ja.orth.kanji.one` is a synthetic rail on
a phantom namespace. Fix = correct the three prose sites to state the prefix
covers on-ramp letter/kana content (`ja.orth.hira/kata.*`, `ru.orth.cyrillic.*`)
and that kanji drill rows (`ja.kanji.*`) are deliberately OUT of scope.

## OBSERVATION-1 (hardening, no action required now)

If a future pack ever declares gradeable practice on orth rows in a second
dimension (the way kanji rows carry RecallMeaning), the missing
`weak.dimension == OrthographyRecognition` guard would over-withhold that
candidate. Currently unreachable (audit above). Candidate for a future
defense-in-depth chore if pack scope grows; not worth a FIX card today.

## Reviewer's process note

The measurement-first step changed the design (gate keyed on ladder STATE
because confidence is the decaying quantity itself). That reasoning is
recorded in measurement.md §Consequence and mirrored in the code comment —
exactly the evidence chain the contract asked for.
