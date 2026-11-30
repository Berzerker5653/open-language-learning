//! ORTH-ONRAMP-WEAK-AGING-GATE-001 measurement (the "gate the gate" step).
//!
//! Before the weak-skill rotation gate is wired, this measures whether
//! per-item derived confidence ACTUALLY RISES with correct
//! orthography-recognition answers on the real frozen policy and the real
//! `derive_mastery` path. The question from the card: month-5 data showed
//! kana/letter drills passing review 8/9 yet still landing in the weak
//! lane — is confidence derivation stuck, or is it working and something
//! else puts the rows in the weak lane?
//!
//! Event shapes mirror the production grade path in
//! `apps/desktop/src-tauri/src/lib.rs` (practice grade → AttemptDraft):
//! support 0 on a clean drill answer, prompt family
//! `<content_id>.drill-recognize` / `.drill-produce` rotating per day
//! (`orth_drill_family`, FIX-M1-PROGRESSION-001), no attempt group for
//! separate days. `WEAK_CONFIDENCE` is the desktop weak-lane threshold
//! (0.5, lib.rs) — copied here as a local const so this crate stays
//! dependency-clean.
//!
//! Output is transcribed into
//! `state/evidence/ORTH-ONRAMP-WEAK-AGING-GATE-001/measurement.md`
//! (run with `--nocapture`).

use lts_domain::{ActivityModality, ContentId, EventId, ProfileId, Score, SupportLevel};
use lts_learner_model::AttemptDraft;
use lts_learner_model::policy::Policy;
use std::path::PathBuf;

/// Desktop weak-lane threshold (apps/desktop/src-tauri/src/lib.rs).
const WEAK_CONFIDENCE: f32 = 0.5;

const HOUR: i64 = 3_600;
const DAY: i64 = 86_400;
/// The measurement clock ("now").
const T0: i64 = 1_795_200_000;

fn policy() -> Policy {
    let text = std::fs::read_to_string(
        PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../docs/assessment/MASTERY_POLICY.yaml"),
    )
    .unwrap();
    Policy::load(&text).unwrap()
}

fn rfc(secs: i64) -> String {
    // Days/Civil-from-days (Howard Hinnant's algorithm, std-only so this
    // crate stays dependency-clean).
    let days = secs.div_euclid(86_400);
    let rem = secs.rem_euclid(86_400);
    let z = days + 719_468;
    let era = if z >= 0 { z } else { z - 146_096 } / 146_097;
    let doe = z - era * 146_097;
    let yoe = (doe - doe / 1460 + doe / 36_524 - doe / 146_096) / 365;
    let y = yoe + era * 400;
    let doy = doe - (365 * yoe + yoe / 4 - yoe / 100);
    let mp = (5 * doy + 2) / 153;
    let d = doy - (153 * mp + 2) / 5 + 1;
    let m = if mp < 10 { mp + 3 } else { mp - 9 };
    let y = if m <= 2 { y + 1 } else { y };
    format!(
        "{y:04}-{m:02}-{d:02}T{:02}:{:02}:{:02}Z",
        rem / 3600,
        (rem % 3600) / 60,
        rem % 60
    )
}

/// One drill answer, shaped exactly like the production practice-grade
/// event for an orthography row (see header).
fn drill(content: &str, family: &str, age_days: i64, seq: usize) -> lts_domain::EvidenceEvent {
    let at = T0 - age_days * DAY - (seq as i64) * HOUR;
    AttemptDraft::new(
        vec![ContentId::parse(content).unwrap()],
        ActivityModality::OrthographyRecognition,
        ContentId::parse(content).unwrap(),
        "org.openlanguage.ja-jp.reference",
        "0.5.5",
    )
    .prompt_family(ContentId::parse(family).unwrap())
    .support(SupportLevel::new(0).unwrap(), vec![])
    .scored(Score::Correct)
    .finish(
        EventId::new(format!("m-{content}-{family}-{age_days}-{seq}")),
        rfc(at),
        ProfileId::new("measured"),
    )
}

fn measure(
    label: &str,
    content: &str,
    events: &[lts_domain::EvidenceEvent],
) -> lts_learner_model::derive::DerivedMastery {
    let d = lts_learner_model::derive::derive_mastery(
        &policy(),
        content,
        ActivityModality::OrthographyRecognition,
        events,
        &[],
        &rfc(T0),
    )
    .unwrap();
    println!(
        "{label:<58} state={:<12} conf={:.4}  weak_lane={}",
        format!("{:?}", d.state),
        d.confidence,
        d.state != lts_domain::MasteryState::Unseen && d.confidence < WEAK_CONFIDENCE,
    );
    d
}

/// M1: does confidence RISE with correct orthography-recognition answers?
/// One → two → ladder-flip. If two clean, distinct-prompt successes did not
/// cross the weak threshold, the derivation would be the real defect.
#[test]
fn m1_confidence_rises_with_correct_drill_answers() {
    let a = measure(
        "M1a 1 correct (recognize)",
        "ja.orth.hira.gya",
        &[drill(
            "ja.orth.hira.gya",
            "ja.orth.hira.gya.drill-recognize",
            0,
            0,
        )],
    );
    let b = measure(
        "M1b 2 correct, same family",
        "ja.orth.hira.gya",
        &[
            drill("ja.orth.hira.gya", "ja.orth.hira.gya.drill-recognize", 1, 0),
            drill("ja.orth.hira.gya", "ja.orth.hira.gya.drill-recognize", 0, 0),
        ],
    );
    let c = measure(
        "M1c 2 correct, 2 families",
        "ja.orth.hira.gya",
        &[
            drill("ja.orth.hira.gya", "ja.orth.hira.gya.drill-recognize", 1, 0),
            drill("ja.orth.hira.gya", "ja.orth.hira.gya.drill-produce", 0, 0),
        ],
    );
    assert!(
        a.confidence < b.confidence,
        "1→2 answers must raise confidence"
    );
    assert!(
        b.confidence < c.confidence,
        "prompt diversity must raise confidence"
    );
    assert_eq!(a.state, lts_domain::MasteryState::Introduced);
    assert_eq!(b.state, lts_domain::MasteryState::Supported);
    assert_eq!(c.state, lts_domain::MasteryState::Independent);
    assert!(
        c.confidence >= WEAK_CONFIDENCE,
        "a fresh Independent row must already be OUT of the weak lane (conf {c:?})"
    );
}

/// M2: the month-5 incident shape. A row that was TAUGHT once and PASSED
/// its reviews, then ages without fresh evidence: the ladder keeps
/// `Independent` (policy `time_decay_in_mastery: false`) but the recency
/// factor drags confidence below `WEAK_CONFIDENCE` after ~58 days — which
/// is exactly why a passing drill keeps landing in the weak lane.
#[test]
fn m2_passing_row_reenters_weak_lane_by_age_alone() {
    let fresh = measure(
        "M2a taught+passed, 0 days old",
        "ja.orth.hira.gya",
        &[
            drill("ja.orth.hira.gya", "ja.orth.hira.gya.drill-recognize", 7, 0),
            drill("ja.orth.hira.gya", "ja.orth.hira.gya.drill-produce", 6, 0),
        ],
    );
    assert_eq!(fresh.state, lts_domain::MasteryState::Independent);
    assert!(fresh.confidence >= WEAK_CONFIDENCE);

    // Same evidence, seen 53 days later (answers 60/59 days old).
    let aged = lts_learner_model::derive::derive_mastery(
        &policy(),
        "ja.orth.hira.gya",
        ActivityModality::OrthographyRecognition,
        &[
            drill(
                "ja.orth.hira.gya",
                "ja.orth.hira.gya.drill-recognize",
                60,
                0,
            ),
            drill("ja.orth.hira.gya", "ja.orth.hira.gya.drill-produce", 59, 0),
        ],
        &[],
        &rfc(T0),
    )
    .unwrap();
    println!(
        "{:<58} state={:<12} conf={:.4}  weak_lane={}",
        "M2b same row, 53 days later",
        format!("{:?}", aged.state),
        aged.confidence,
        aged.confidence < WEAK_CONFIDENCE,
    );
    assert_eq!(
        aged.state,
        lts_domain::MasteryState::Independent,
        "the ladder must NOT decay by age (policy: time_decay_in_mastery false)"
    );
    assert!(
        aged.confidence < WEAK_CONFIDENCE,
        "age alone must be able to pull an Independent row under the weak threshold \
         (that is the incident shape): {aged:?}"
    );
}

/// M3: the population the gate must NOT withhold. Drills recorded with a
/// single prompt family (e.g. evidence predating FIX-M1-PROGRESSION-001's
/// family rotation, or a surface that never rotates) cap at `Supported`:
/// confidence never crosses the weak threshold and can never be raised by
/// recency alone. The gate keys on `MasteryState::Independent`, so these
/// rows keep their rotation.
#[test]
fn m3_single_family_rows_cap_at_supported_and_stay_weak() {
    let near = measure(
        "M3 single family, 0 days old",
        "ru.orth.cyr.m",
        &[
            drill("ru.orth.cyr.m", "ru.orth.cyr.m.drill-recognize", 1, 0),
            drill("ru.orth.cyr.m", "ru.orth.cyr.m.drill-recognize", 0, 0),
        ],
    );
    assert_eq!(near.state, lts_domain::MasteryState::Supported);
    assert!(near.confidence < WEAK_CONFIDENCE);
    // No recency configuration lifts Supported over the threshold: the
    // Supported rank 0.40 < WEAK_CONFIDENCE and every factor is <= 1.
    let floor = measure(
        "M3 single family, 90 days old",
        "ru.orth.cyr.m",
        &[
            drill("ru.orth.cyr.m", "ru.orth.cyr.m.drill-recognize", 91, 0),
            drill("ru.orth.cyr.m", "ru.orth.cyr.m.drill-recognize", 90, 0),
        ],
    );
    assert!(floor.confidence <= near.confidence);
    assert!(floor.confidence < WEAK_CONFIDENCE);
}

/// M4: the decay-and-return cycle the gate relies on. A row that dipped
/// weak-by-age (Independent, confidence < 0.5) comes back out of the weak
/// lane with one fresh success — proving the gate is withhold-and-restore,
/// not a one-way door: restore happens on its own as soon as the evidence
/// (state or recency) recovers.
#[test]
fn m4_weak_by_age_row_returns_with_fresh_success() {
    let dipped = measure(
        "M4a two family-spread successes, 65/60 days old",
        "ja.orth.hira.gya",
        &[
            drill(
                "ja.orth.hira.gya",
                "ja.orth.hira.gya.drill-recognize",
                65,
                0,
            ),
            drill("ja.orth.hira.gya", "ja.orth.hira.gya.drill-produce", 60, 0),
        ],
    );
    assert_eq!(dipped.state, lts_domain::MasteryState::Independent);
    assert!(dipped.confidence < WEAK_CONFIDENCE);

    let returned = measure(
        "M4b + one success 5 days ago",
        "ja.orth.hira.gya",
        &[
            drill(
                "ja.orth.hira.gya",
                "ja.orth.hira.gya.drill-recognize",
                65,
                0,
            ),
            drill("ja.orth.hira.gya", "ja.orth.hira.gya.drill-produce", 60, 0),
            drill("ja.orth.hira.gya", "ja.orth.hira.gya.drill-recognize", 5, 0),
        ],
    );
    assert_eq!(
        returned.state,
        lts_domain::MasteryState::Retained,
        "the fresh success lands 55 days after the ladder's establishment point, \
         so it is the delayed re-check the `retained` rung is defined for"
    );
    assert!(
        returned.confidence >= WEAK_CONFIDENCE,
        "the aged weak row must leave the weak lane once re-met"
    );
}
