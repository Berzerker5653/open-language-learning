# ORTH-ONRAMP-WEAK-AGING-GATE-001 — confidence-derivation measurement (the "gate the gate" step)

Card mandated measuring, BEFORE wiring the rotation gate, whether per-item
derived confidence actually rises with correct orthography-recognition
answers (derive_pairs path). If a persistently-passing row stayed stuck
below `WEAK_CONFIDENCE` (0.5, apps/desktop/src-tauri/src/lib.rs), the real
defect would be confidence DERIVATION and the gate would be a mask.

## Method

Executable harness, run under the REAL frozen policy
(`docs/assessment/MASTERY_POLICY.yaml`, v0.2.0) and the REAL derivation path
(`lts_learner_model::derive::derive_mastery` — the same function
`derive_pairs` calls per (content, dimension) pair):

```
crates/learner-model/tests/orth_aging_measurement.rs
cargo test -p lts-learner-model --test orth_aging_measurement -- --nocapture
```

Event shapes mirror the production practice-grade path in
`apps/desktop/src-tauri/src/lib.rs` (`AttemptDraft` → `EvidenceEvent`):
support 0 on a clean drill answer, prompt family
`<content_id>.drill-recognize` / `.drill-produce` exactly as
`orth_drill_family` stamps them (FIX-M1-PROGRESSION-001), separate
attempt-days (no attempt-group collapsing).

## Measured (verbatim harness output)

```
M1a 1 correct (recognize)                        state=Introduced   conf=0.1467  weak_lane=true
M1b 2 correct, same family                       state=Supported    conf=0.2933  weak_lane=true
M1c 2 correct, 2 families                        state=Independent  conf=0.5633  weak_lane=false
M2a taught+passed, 0 days old                    state=Independent  conf=0.5633  weak_lane=false
M2b same row, 53 days later                      state=Independent  conf=0.4272  weak_lane=true
M3 single family, 0 days old                     state=Supported    conf=0.2933  weak_lane=true
M3 single family, 90 days old                    state=Supported    conf=0.1467  weak_lane=true
M4a two family-spread successes, 65/60d old      state=Independent  conf=0.4225  weak_lane=true
M4b + one success 5 days ago                     state=Retained     conf=0.7367  weak_lane=false
```

## Findings

1. **No derivation defect.** Confidence rises monotonically with correct
   drill answers (M1a→M1b→M1c: 0.147→0.293→0.563) and a fresh
   Independent row is ALREADY out of the weak lane (0.563 ≥ 0.5). The
   gate is not masking a stuck-confidence bug.
2. **The incident mechanism is confidence recency decay on a healthy
   ladder state.** The ladder holds `Independent` indefinitely
   (`regression.time_decay_in_mastery: false`), while the confidence
   heuristic's recency factor (full weight ≤30d, linear to 0.5 by 90d)
   drags the SAME passed row back under `WEAK_CONFIDENCE` after ~58 days
   (M2a vs M2b: 0.563 → 0.427). That is exactly the month-5 shape:
   drills that pass review 8/9 keep landing in the weak lane because
   nobody re-meets them — the weak lane was reporting "confidence is low
   and stale", not "the learner is weak".
3. **The population the gate must NOT withhold**: rows recorded with a
   single prompt family (legacy evidence predating the FIX-M1 drill-family
   rotation, or surfaces that never rotate) cap at `Supported` — rank
   0.40 < 0.5 means no recency configuration can lift them, and the gate
   (keyed on `MasteryState::Independent`) leaves them in the rotation
   (M3).
4. **Withhold-and-restore is real**: one fresh success lifts the aged row
   straight back out of the weak lane (M4a→M4b), because derivation is
   recomputed from the append-only evidence every plan — no deletion
   anywhere in the gate.

## Consequence for the gate design

Key the gate on the ladder STATE (`MasteryState::Independent`+), never on
the confidence number: state is the proficiency signal; confidence is the
very quantity that decays with age and re-admits passed drills to the weak
lane. This is what was implemented in
`apps/desktop/src-tauri/src/lib.rs::orth_aging_withheld`.
