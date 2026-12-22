//! Identity, reference and cross-file structure guarantees: id grammar/duplicates,
//! locale, declared/unresolved references, generation contract, unit capabilities,
//! scenario help + transfer guarantees, per-case orthography rows — the codes emitted
//! by src/validate_ids.rs. Split from tests/validate.rs (REFACTOR-VALIDATE-TESTS-001).

mod common;
use common::*;

use lts_langpack::{Mode, Pack, Severity};
use std::fs;
use std::path::PathBuf;

#[test]
fn scaffold_draft_is_accepted_as_scaffold_only() {
    let diags = validate("valid-scaffold-draft", Mode::Scaffold);
    assert_eq!(
        error_count(&diags),
        0,
        "draft must validate in scaffold mode: {diags:?}"
    );
    assert!(
        codes(&diags).contains(&"declared_unresolved_reference"),
        "draft must be flagged: {diags:?}"
    );
}

#[test]
fn migrated_prerequisites_warn_for_human_review() {
    let diags = validate("valid-migrated-prereq", Mode::Scaffold);
    assert_eq!(
        error_count(&diags),
        0,
        "migrated records are schema-valid: {diags:?}"
    );
    let d = diags
        .iter()
        .find(|d| d.code == "migrated_prerequisite")
        .expect("warning expected");
    assert_eq!(d.severity, Severity::Warning);
}

#[test]
fn bad_id_grammar_fails() {
    let diags = validate("invalid-id-grammar", Mode::Scaffold);
    assert!(codes(&diags).contains(&"id_grammar"), "{diags:?}");
    assert!(
        codes(&diags).contains(&"schema"),
        "schema must also reject: {diags:?}"
    );
    assert!(error_count(&diags) >= 2);
}

#[test]
fn duplicate_ids_fail() {
    let diags = validate("invalid-duplicate-ids", Mode::Scaffold);
    assert!(codes(&diags).contains(&"duplicate_id"), "{diags:?}");
    assert!(
        diags
            .iter()
            .any(|d| d.code == "duplicate_id" && d.file.contains("lexicon/entries.jsonl")),
        "v0.2 lexicon duplicates must be caught: {diags:?}"
    );
    assert!(error_count(&diags) >= 1);
}

#[test]
fn locale_mismatch_fails() {
    let diags = validate("invalid-locale-mismatch", Mode::Scaffold);
    assert!(codes(&diags).contains(&"locale_mismatch"), "{diags:?}");
}

#[test]
fn cloze_target_not_in_text_fails() {
    let diags = validate("invalid-cloze-target", Mode::Scaffold);
    assert!(
        codes(&diags).contains(&"cloze_target_not_in_text"),
        "{diags:?}"
    );
    assert_eq!(
        error_count(&diags),
        1,
        "only the cloze rule should fail: {diags:?}"
    );
}

#[test]
fn undeclared_reference_warns_in_scaffold_and_errors_in_install() {
    let diags = validate("invalid-undeclared-ref", Mode::Scaffold);
    let d = diags
        .iter()
        .find(|d| d.code == "unresolved_reference")
        .expect("warning expected");
    assert_eq!(d.severity, Severity::Warning);
    assert_eq!(error_count(&diags), 0);

    let diags = validate("invalid-undeclared-ref", Mode::Install);
    let d = diags
        .iter()
        .find(|d| d.code == "unresolved_reference")
        .expect("error expected");
    assert_eq!(d.severity, Severity::Error);
}

#[test]
fn generation_contract_envelopes_unit_content() {
    let diags = validate("invalid-generation-ref", Mode::Scaffold);
    assert!(
        codes(&diags).contains(&"content_outside_generation_contract"),
        "content outside the declared contract must fail: {diags:?}"
    );
}

fn pack_with_unit(unit_yaml: &str) -> (tempfile::TempDir, Pack) {
    let tmp = tempfile::tempdir().expect("tempdir");
    let seed =
        PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../tests/fixtures/packs/valid-minimal");
    copy_dir(&seed, tmp.path());
    let units = tmp.path().join("curriculum/units");
    std::fs::create_dir_all(&units).expect("units dir");
    std::fs::write(units.join("000-capability.yaml"), unit_yaml).expect("write unit");
    let pack = Pack::load_dir(tmp.path()).expect("load pack");
    (tmp, pack)
}

const CAP_UNIT_HEAD: &str = "\
id: es.unit.cap.intro
goal_id: es.goal.intro.greet
title: The letters to learn first
activities:
- id: es.activity.cap.encounter
  type: encounter-read
  modality: reading
  support_level: 5
";

const CAP_WITH_ITEMS: &str = "  content_refs: [es.lex.greet.hola]\n";

const CAP_DECLARE: &str = "capabilities:\n- script-introduction\n";

#[test]
fn capability_declaration_with_items_validates_clean() {
    let (_tmp, pack) = pack_with_unit(&format!("{CAP_UNIT_HEAD}{CAP_WITH_ITEMS}{CAP_DECLARE}"));
    for mode in [Mode::Scaffold, Mode::Install] {
        let diags = pack.validate(mode, None);
        assert_eq!(
            error_count(&diags),
            0,
            "capability + items must be clean ({mode:?}): {diags:?}"
        );
    }
}

#[test]
fn capability_without_items_is_exactly_one_error() {
    for mode in [Mode::Scaffold, Mode::Install] {
        let (_tmp, pack) = pack_with_unit(&format!("{CAP_UNIT_HEAD}{CAP_DECLARE}"));
        let diags = pack.validate(mode, None);
        let hits: Vec<&lts_langpack::Diagnostic> = diags
            .iter()
            .filter(|d| d.code == "unit_capability_items_missing")
            .collect();
        assert_eq!(
            hits.len(),
            1,
            "one capability, no items -> exactly one error ({mode:?}): {diags:?}"
        );
        assert_eq!(hits[0].severity, Severity::Error);
        assert!(
            hits[0].message.contains("es.unit.cap.intro")
                && hits[0].message.contains("script-introduction"),
            "diagnostic must name the unit and the capability: {}",
            hits[0].message
        );
        assert_eq!(error_count(&diags), 1, "no collateral errors: {diags:?}");
    }
}

#[test]
fn unknown_capability_string_fails_validation() {
    // A typo must not silently disable the feature. This reuses the
    // existing enum-violation path: the closed enum in the 0.2 unit
    // schema turns the unknown name into a `schema` Error on the
    // capability index (same path as out_of_range_support_level_fails).
    let yaml = format!("{CAP_UNIT_HEAD}{CAP_WITH_ITEMS}capabilities:\n- script-introdusion\n");
    let (_tmp, pack) = pack_with_unit(&yaml);
    let diags = pack.validate(Mode::Scaffold, None);
    let hits: Vec<&lts_langpack::Diagnostic> = diags
        .iter()
        .filter(|d| d.code == "schema" && d.path.ends_with("/capabilities/0"))
        .collect();
    assert_eq!(hits.len(), 1, "typo must be a schema error: {diags:?}");
    assert_eq!(hits[0].severity, Severity::Error);
    assert_eq!(error_count(&diags), 1, "{diags:?}");
}

#[test]
fn unit_without_capabilities_key_validates_as_before() {
    for mode in [Mode::Scaffold, Mode::Install] {
        let (_tmp, pack) = pack_with_unit(&format!("{CAP_UNIT_HEAD}{CAP_WITH_ITEMS}"));
        let diags = pack.validate(mode, None);
        assert_eq!(
            error_count(&diags),
            0,
            "no capabilities key must stay clean ({mode:?}): {diags:?}"
        );
        assert!(
            !diags
                .iter()
                .any(|d| d.code == "unit_capability_items_missing"),
            "the rule must not fire without the key: {diags:?}"
        );
    }
}

#[test]
fn scenario_rung_without_payload_is_undelivered_help() {
    for mode in [Mode::Scaffold, Mode::Install] {
        let (_tmp, pack) = pack_with_scenario(&u07_scenario("", U07_RUNGED_LADDER), true);
        let diags = pack.validate(mode, None);
        let hits: Vec<&lts_langpack::Diagnostic> = diags
            .iter()
            .filter(|d| d.code == "scenario_support_rung_undelivered")
            .collect();
        assert_eq!(
            hits.len(),
            1,
            "one undelivered rung -> exactly one error ({mode:?}): {diags:?}"
        );
        assert_eq!(hits[0].severity, Severity::Error);
        assert!(
            hits[0].message.contains("level 2")
                && hits[0].message.contains("es.scenario.u07.help.open"),
            "diagnostic must name the rung and the node: {}",
            hits[0].message
        );
    }
}

#[test]
fn scenario_intent_token_without_label_is_unlabelled_action() {
    // Help is delivered, so the only defect left is the bare token.
    for mode in [Mode::Scaffold, Mode::Install] {
        let (_tmp, pack) =
            pack_with_scenario(&u07_scenario(U07_HELP_DELIVERED, U07_RUNGED_LADDER), true);
        let diags = pack.validate(mode, None);
        let hits: Vec<&lts_langpack::Diagnostic> = diags
            .iter()
            .filter(|d| d.code == "scenario_action_label_missing")
            .collect();
        assert_eq!(
            hits.len(),
            1,
            "one unlabelled token -> exactly one error ({mode:?}): {diags:?}"
        );
        assert_eq!(hits[0].severity, Severity::Error);
        assert!(
            hits[0].message.contains("ask-time"),
            "diagnostic must name the token: {}",
            hits[0].message
        );
        assert_eq!(error_count(&diags), 1, "no collateral errors: {diags:?}");
    }
}

#[test]
fn scenario_choices_help_below_two_options_is_error() {
    let yaml = u07_scenario(
        "  support:\n    - level: 2\n      kind: choices\n      text: Pick a reply.\n      options: [What time is it?]\n",
        U07_RUNGED_LADDER,
    );
    let (_tmp, pack) = pack_with_scenario(&yaml, true);
    let diags = pack.validate(Mode::Scaffold, None);
    let hits: Vec<&lts_langpack::Diagnostic> = diags
        .iter()
        .filter(|d| d.code == "scenario_support_choices_small")
        .collect();
    assert_eq!(
        hits.len(),
        1,
        "one option in a choices payload -> exactly one error: {diags:?}"
    );
    assert_eq!(hits[0].severity, Severity::Error);
    assert!(
        hits[0].path.ends_with("/nodes/0/support/0/options"),
        "{}",
        hits[0].path
    );
}

#[test]
fn scenario_with_labels_and_delivered_help_validates_clean() {
    let (_tmp, pack) = pack_with_scenario(
        &u07_scenario(
            &format!("{U07_LABELLED}{U07_HELP_DELIVERED}"),
            U07_RUNGED_LADDER,
        ),
        true,
    );
    for mode in [Mode::Scaffold, Mode::Install] {
        let diags = pack.validate(mode, None);
        assert_eq!(
            error_count(&diags),
            0,
            "labelled + delivered help must be clean ({mode:?}): {diags:?}"
        );
    }
}

#[test]
fn scenario_without_rungs_or_labels_stays_valid_as_before() {
    // 0.1-era shape inside a 0.2 pack: no rung > 0, no action_labels
    // key -> neither U07 rule fires.
    let (_tmp, pack) = pack_with_scenario(&u07_scenario("", U07_INDEPENDENT_LADDER), true);
    for mode in [Mode::Scaffold, Mode::Install] {
        let diags = pack.validate(mode, None);
        assert_eq!(
            error_count(&diags),
            0,
            "ladder of rungs 0 must stay clean ({mode:?}): {diags:?}"
        );
        assert!(
            !diags.iter().any(|d| d.code.starts_with("scenario_support_")
                || d.code == "scenario_action_label_missing"),
            "the U07 rules must not fire without rungs or labels: {diags:?}"
        );
    }
}

#[test]
fn pack_without_declared_help_promise_is_exempt_from_u07() {
    // ADR-0038: the shipped 0.4.2 archives published before the promise
    // carries `scenario_help`, and the CI install gate must accept them
    // unchanged — identical payload-less scenario, no manifest key.
    for mode in [Mode::Scaffold, Mode::Install] {
        let (_tmp, pack) = pack_with_scenario(&u07_scenario("", U07_RUNGED_LADDER), false);
        let diags = pack.validate(mode, None);
        assert!(
            !diags
                .iter()
                .any(|d| d.code == "scenario_support_rung_undelivered"
                    || d.code == "scenario_action_label_missing"
                    || d.code == "scenario_support_choices_small"),
            "an undeclared promise must never produce the U07 codes ({mode:?}): {diags:?}"
        );
        assert_eq!(
            error_count(&diags),
            0,
            "exemption adds no collateral errors ({mode:?}): {diags:?}"
        );
    }
}

// --- SCENARIO-TRANSFER-001 (finding S-04): a transfer requirement is
// a promise of practice, not a checkbox gate. A scenario requiring N
// transfers must carry completable payloads on at least N variants;
// packs that cannot honour it must set the requirement to 0. ---

fn transfer_scenario(required: u32, variants: &str) -> String {
    format!(
        "\
id: es.scenario.tr.honest
goal_id: es.goal.intro.greet
title: Buy a stamp
nodes:
- id: es.scenario.tr.honest.open
  prompt: Ask for a stamp.
  expected_actions: [ask-stamp]
  next: []
support_ladder:
- support_level: 0
  description: No supports
transfer_variants_required: {required}
{variants}"
    )
}

const TR_VARIANT_NO_PAYLOAD: &str = "\
transfer_variants:
- id: es.scenario.tr.honest.friend
  description: Ask a friend instead
";

const TR_VARIANT_RECALL: &str = "\
transfer_variants:
- id: es.scenario.tr.honest.friend
  description: Ask a friend instead
  payload:
    kind: recall
    prompt: Ask a friend for a stamp, casually.
    expected:
    - Stamp, please?
";

const TR_TWO_VARIANTS_ONE_PAYLOAD: &str = "\
transfer_variants:
- id: es.scenario.tr.honest.friend
  description: Ask a friend instead
  payload:
    kind: recall
    prompt: Ask a friend for a stamp, casually.
    expected:
    - Stamp, please?
- id: es.scenario.tr.honest.clerk
  description: Ask a different clerk
";

#[test]
fn a_transfer_requirement_without_payloads_is_rejected() {
    for mode in [Mode::Scaffold, Mode::Install] {
        let (_tmp, pack) = pack_with_scenario(&transfer_scenario(2, TR_VARIANT_NO_PAYLOAD), true);
        let diags = pack.validate(mode, None);
        let hits: Vec<&lts_langpack::Diagnostic> = diags
            .iter()
            .filter(|d| d.code == "scenario_transfer_payload_missing")
            .collect();
        assert_eq!(
            hits.len(),
            1,
            "exactly one payload-gap error ({mode:?}): {diags:?}"
        );
        assert_eq!(hits[0].severity, Severity::Error);
        assert!(
            hits[0]
                .message
                .contains("requires 2 transfer variant(s) but only 0"),
            "{}",
            hits[0].message
        );
        assert!(
            hits[0].path.ends_with("transfer_variants_required"),
            "{}",
            hits[0].path
        );
    }
}

#[test]
fn a_partially_payloaded_requirement_is_still_a_gap() {
    // Required 2, two variants, ONE payload: the second required
    // transfer is still a checkbox — rejected.
    for mode in [Mode::Scaffold, Mode::Install] {
        let (_tmp, pack) =
            pack_with_scenario(&transfer_scenario(2, TR_TWO_VARIANTS_ONE_PAYLOAD), true);
        let diags = pack.validate(mode, None);
        let hits: Vec<&lts_langpack::Diagnostic> = diags
            .iter()
            .filter(|d| d.code == "scenario_transfer_payload_missing")
            .collect();
        assert_eq!(hits.len(), 1, "({mode:?}): {diags:?}");
        assert!(
            hits[0].message.contains("but only 1"),
            "{}",
            hits[0].message
        );
    }
}

#[test]
fn payloads_behind_every_required_transfer_validate_clean() {
    // Branch A: a pack that carries the practice may keep the promise.
    for mode in [Mode::Scaffold, Mode::Install] {
        let (_tmp, pack) = pack_with_scenario(&transfer_scenario(1, TR_VARIANT_RECALL), true);
        let diags = pack.validate(mode, None);
        assert!(
            !diags
                .iter()
                .any(|d| d.code == "scenario_transfer_payload_missing"),
            "({mode:?}): {diags:?}"
        );
        assert_eq!(error_count(&diags), 0, "({mode:?}): {diags:?}");
    }
}

#[test]
fn a_removed_requirement_validates_clean() {
    // Branch B: requirement 0 with payload-less description-only
    // variants is honest — nothing is promised, nothing is gated.
    for mode in [Mode::Scaffold, Mode::Install] {
        let (_tmp, pack) = pack_with_scenario(&transfer_scenario(0, TR_VARIANT_NO_PAYLOAD), true);
        let diags = pack.validate(mode, None);
        assert!(
            !diags
                .iter()
                .any(|d| d.code == "scenario_transfer_payload_missing"),
            "({mode:?}): {diags:?}"
        );
        assert_eq!(error_count(&diags), 0, "({mode:?}): {diags:?}");
    }
}

fn copy_tree(from: &std::path::Path, to: &std::path::Path) {
    fs::create_dir_all(to).unwrap();
    for entry in fs::read_dir(from).unwrap() {
        let entry = entry.unwrap();
        let dst = to.join(entry.file_name());
        if entry.file_type().unwrap().is_dir() {
            copy_tree(&entry.path(), &dst);
        } else {
            fs::copy(entry.path(), &dst).unwrap();
        }
    }
}

#[test]
fn per_case_orthography_entity_is_refused_at_bake() {
    // ORTHO-LETTER-UNITS-001 (docs/04 Orthography): a letter carries its
    // printed case forms as `forms`; an -upper/-lower row id splits ONE
    // letter into per-case entities and fails the bake.
    let tmp = tempfile::tempdir().unwrap();
    copy_tree(&fixture("ja-demo"), tmp.path());
    let units = tmp.path().join("orthography/units.jsonl");
    let mut text = fs::read_to_string(&units).unwrap();
    if !text.ends_with('\n') {
        text.push('\n');
    }
    text.push_str("{\"id\":\"ja.orth.hira.a-upper\",\"status\":\"review-needed\",\"script\":\"hiragana\",\"symbol\":\"\\u3042\",\"reading\":\"a\",\"sources\":[\"ai-drafted-kana\"]}\n");
    fs::write(&units, &text).unwrap();
    let pack = Pack::load_dir(tmp.path()).unwrap();
    let diags = pack.validate(Mode::Scaffold, None);
    assert!(
        codes(&diags).contains(&"per_case_orthography_entity"),
        "per-case row id must be refused: {:?}",
        codes(&diags)
    );
    // And the merged shape (the letter with forms) stays clean of that code.
    let clean = Pack::load_dir(&fixture("ja-demo")).unwrap();
    assert!(
        !codes(&clean.validate(Mode::Scaffold, None)).contains(&"per_case_orthography_entity"),
        "the unsplit fixture must not carry the code"
    );
}
