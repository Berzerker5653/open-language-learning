//! Schema-contract conformance fixtures: layout preamble, jsonschema pass,
//! manifest-level contract checks (engine range/scripts/unknown files) and the
//! clean-pack baselines. Split from tests/validate.rs (REFACTOR-VALIDATE-TESTS-001).

mod common;
use common::*;

use lts_langpack::{Mode, Pack, Severity};
use std::fs;

#[test]
fn valid_minimal_is_clean_in_both_modes() {
    for mode in [Mode::Scaffold, Mode::Install] {
        let diags = validate("valid-minimal", mode);
        assert_eq!(
            diags
                .iter()
                .filter(|d| d.severity != Severity::Info)
                .count(),
            0,
            "valid-minimal ({mode:?}): {diags:?}"
        );
    }
}

#[test]
fn valid_full_covers_every_content_type() {
    for mode in [Mode::Scaffold, Mode::Install] {
        let diags = validate("valid-full", mode);
        assert_eq!(
            diags
                .iter()
                .filter(|d| d.severity != Severity::Info)
                .count(),
            0,
            "valid-full ({mode:?}): {diags:?}"
        );
    }
}

#[test]
fn engine_version_compatibility_is_checked() {
    let pack = Pack::load_dir(&fixture("valid-full")).unwrap();
    let diags = pack.validate(Mode::Scaffold, Some("1.5.0"));
    assert!(
        !diags.iter().any(|d| d.code == "engine_incompatible"),
        "1.5.0 is inside [0.1.0, 2.0.0): {diags:?}"
    );
    let diags = pack.validate(Mode::Scaffold, Some("2.0.0"));
    assert!(
        diags.iter().any(|d| d.code == "engine_incompatible"),
        "2.0.0 is excluded: {diags:?}"
    );
}

#[test]
fn inverted_engine_range_fails() {
    let diags = validate("invalid-engine-range", Mode::Scaffold);
    assert!(codes(&diags).contains(&"engine_range"), "{diags:?}");
}

#[test]
fn sentence_content_validates_in_0_2() {
    let diags = validate("valid-full", Mode::Scaffold);
    assert_eq!(error_count(&diags), 0, "{diags:?}");
}

#[test]
fn bare_prerequisite_ids_fail_in_0_2() {
    let diags = validate("invalid-bare-prereq", Mode::Scaffold);
    assert!(
        codes(&diags).contains(&"schema"),
        "bare prereq must fail schema: {diags:?}"
    );
    let msg = diags
        .iter()
        .find(|d| d.code == "schema")
        .unwrap()
        .message
        .clone();
    assert!(
        msg.contains("object"),
        "diagnostic should explain the record shape: {msg}"
    );
}

#[test]
fn out_of_range_support_level_fails() {
    let diags = validate("invalid-support-level", Mode::Scaffold);
    assert!(codes(&diags).contains(&"schema"), "{diags:?}");
    let msgs: Vec<&str> = diags
        .iter()
        .filter(|d| d.code == "schema")
        .map(|d| d.message.as_str())
        .collect();
    assert!(
        msgs.iter().any(|m| m.contains("maximum")),
        "diagnostic should name the bound: {msgs:?}"
    );
}

#[test]
fn manifest_scripts_must_match_orthography_ids() {
    let diags = validate("invalid-script-unknown", Mode::Scaffold);
    assert!(codes(&diags).contains(&"script_unknown"), "{diags:?}");
}

#[test]
fn diagnostics_carry_actionable_locations() {
    let diags = validate("invalid-support-level", Mode::Scaffold);
    let d = diags.iter().find(|d| d.code == "schema").unwrap();
    assert_eq!(d.file, "curriculum/units/000-intro.yaml");
    assert!(
        d.path.contains("support_level"),
        "path should point at the offending field: {}",
        d.path
    );
}

#[test]
fn goals_sharding_accepted() {
    // K-23: goals may be split across curriculum/goals/*.yaml.
    let diags = validate("valid-goals-sharded", Mode::Scaffold);
    assert_eq!(
        error_count(&diags),
        0,
        "sharded goals must validate: {diags:?}"
    );
}

#[test]
fn review_governance_paths_accepted() {
    // REVIEW-001: review/REVIEW_POLICY.yaml is governance metadata, not an
    // unknown file.
    let diags = validate("valid-review-dir", Mode::Scaffold);
    assert_eq!(
        error_count(&diags),
        0,
        "review policy must validate: {diags:?}"
    );
    assert!(
        !codes(&diags).contains(&"unknown_file"),
        "review/REVIEW_POLICY.yaml must not be flagged: {diags:?}"
    );
}

#[test]
fn stray_file_under_review_dir_flagged() {
    let diags = validate("invalid-review-stray", Mode::Scaffold);
    let flagged = diags
        .iter()
        .any(|d| d.code == "unknown_file" && d.file == "review/stray.yaml");
    assert!(flagged, "only known governance paths are exempt: {diags:?}");
}

#[test]
fn manifest_rejects_non_boolean_scenario_help() {
    let tmp = fixture_copy();
    add_scenario(tmp.path(), &u07_scenario("", U07_RUNGED_LADDER));
    let manifest = tmp.path().join("manifest.yaml");
    let text = std::fs::read_to_string(&manifest).expect("fixture manifest");
    std::fs::write(
        &manifest,
        text.replace(
            "  writing: true\n",
            "  writing: true\n  scenario_help: \"yes\"\n",
        ),
    )
    .expect("write non-bool scenario_help");
    // Load after the rewrite: `Pack` holds the parsed manifest from load time.
    let pack = Pack::load_dir(tmp.path()).expect("load pack");
    let diags = pack.validate(Mode::Scaffold, None);
    let hits: Vec<&lts_langpack::Diagnostic> = diags
        .iter()
        .filter(|d| d.code == "schema" && d.file == "manifest.yaml")
        .collect();
    assert_eq!(
        hits.len(),
        1,
        "non-bool must be a manifest schema error: {diags:?}"
    );
    assert_eq!(hits[0].severity, Severity::Error);
    assert_eq!(hits[0].path, "/capabilities/scenario_help");
    assert!(
        hits[0].message.contains("not of type"),
        "the error must be a type refusal at that path: {}",
        hits[0].message
    );
}

/// sweep-pack-trust: serde_yaml 0.9 has no recursion limit — `[[[[…`
/// overflowed the parser's stack, uncatchable. The pre-scan turns it
/// into an ordinary `parse_error` diagnostic; documents under the cap
/// still reach the parser (no false refusal on deeply nested flow data).
#[test]
fn deep_yaml_flow_nesting_is_a_diagnostic_not_a_stack_overflow() {
    let tmp = tempfile::tempdir().unwrap();
    copy_dir(&fixture("valid-minimal"), tmp.path());
    let deep = tmp.path().join("activities/scenarios/901-deep.yaml");
    fs::create_dir_all(deep.parent().unwrap()).unwrap();

    fs::write(&deep, format!("{}{}\n", "[".repeat(200), "]".repeat(200))).unwrap();
    let pack = Pack::load_dir(tmp.path()).expect("loading a hostile document must not crash");
    let diags = pack.validate(Mode::Scaffold, None);
    let hits: Vec<&lts_langpack::Diagnostic> = diags
        .iter()
        .filter(|d| d.code == "parse_error" && d.file == "activities/scenarios/901-deep.yaml")
        .collect();
    assert_eq!(
        hits.len(),
        1,
        "expected exactly one parse refusal: {diags:?}"
    );
    assert!(hits[0].message.contains("nesting"), "{:?}", hits[0]);

    // Under the cap, the document still parses.
    fs::write(&deep, format!("{}{}\n", "[".repeat(120), "]".repeat(120))).unwrap();
    let pack = Pack::load_dir(tmp.path()).unwrap();
    let diags = pack.validate(Mode::Scaffold, None);
    assert!(
        !diags
            .iter()
            .any(|d| d.code == "parse_error" && d.file == "activities/scenarios/901-deep.yaml"),
        "nesting under the cap must reach the parser: {diags:?}"
    );
}
