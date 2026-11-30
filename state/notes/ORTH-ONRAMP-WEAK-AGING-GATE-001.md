# ORTH-ONRAMP-WEAK-AGING-GATE-001 — implementation record

Implements the option-1 decision of JA-ONRAMP-KANA-DRILL-AGING-001
(board t_4772e729, DECISION section of `state/notes/`): on-ramp
orthography rows age out of the WEAK-SKILL review rotation once the
learner's per-item derived mastery reaches `MasteryState::Independent`;
the due-review lane stays untouched so genuinely decaying kana/letters
still resurface via spaced review.

## Measurement-first (mandatory step, done BEFORE wiring)

`state/evidence/ORTH-ONRAMP-WEAK-AGING-GATE-001/measurement.md` + the
executable harness `crates/learner-model/tests/orth_aging_measurement.rs`.
Verdict: **no confidence-derivation defect.** Fresh two-family correct
drill answers drive confidence 0.147→0.293→0.563 (out of the weak lane,
threshold 0.5). The month-5 incident mechanism is the confidence
heuristic's RECENCY decay (1.0→0.5 by 90 days) pulling a ladder-`Independent`
row back under the threshold after ~58 days without a re-encounter.
Consequence honored in the design: the gate keys on the LADDER STATE,
never on the confidence number.

## Implementation

`apps/desktop/src-tauri/src/lib.rs`:

- `orth_aging_withheld(derived, weak)` — pure predicate: withhold iff the
  content id starts with `ja.orth.` / `ru.orth.` AND the derived
  (content, orthography-recognition) pair is at
  `Independent | Flexible | Retained`. Fail-open when no derived pair
  exists. Prefix rule kept as the card specified (no cleaner pack-level
  flag found; pack orthography rows carry no marker field). Deliberate
  nuance recorded here: `ja.orth.kanji.*` shares the prefix and ages out
  too — reaching Independent on ANY orthography row means it is not a
  weak skill.
- Third `weak_skills.retain(...)` gate in `build_plan`, immediately after
  the band-lock (SESSION-SEQUENCE-001) and encounter-before-test
  (ENCOUNTER-BEFORE-TEST-001) retains — same withhold-and-restore shape,
  derived evidence never deleted; a mastery drop (regression/correction)
  returns the row to the rotation on its own.
- The due-review and progression lanes have no new predicate (asserted by
  the e2e test's DueReview assertion; `due_reviews.retain` lines untouched).

## Tests (all newly added; names for the ledger)

- `crates/learner-model/tests/orth_aging_measurement.rs` — M1–M4
  measurement harness (4 tests, green).
- `tests::onramp_orthography_rows_age_out_of_the_weak_lane_at_independent`
  — JA side: Independent withheld; Unseen/Introduced/Supported kept;
  decayed Independent returns; Flexible/Retained withheld too.
- `tests::ru_orthography_mirrors_the_gate_and_other_rows_are_untouched`
  — RU mirror (M5-D-011 shape) + scoping rails (lexicon rows,
  other-dimension mastery, fail-open).
- `tests::an_aged_independent_letter_leaves_the_weak_lane_but_keeps_its_due_review`
  — full-planner e2e on the letter-encounter fixture pack: the aged
  Independent letter is NOT routed `weak-skill` but IS still routed
  `due-review`. RED at HEAD (gate-off stub): served as
  `[DueReview, WeakSkill]` — the exact incident shape; green with the
  gate (`state/evidence/ORTH-ONRAMP-WEAK-AGING-GATE-001/gates.log`).

## Deviation note

Card allowed a pack-level flag alternative; none exists in the pack
schema (`OrthEntry` is id/symbol/reading/mnemonic), so the prefix rule
stands as specified. No other deviations.
