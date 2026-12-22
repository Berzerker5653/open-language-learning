//! No-rot guards on the shipped real packs (languages/*, examples/*): seed
//! conformance, the single script-introduction declaration and the declared
//! help promise. Split from tests/validate.rs (REFACTOR-VALIDATE-TESTS-001).

mod common;
use common::*;

use lts_langpack::{Mode, Pack, Severity};
use std::path::PathBuf;

#[test]
fn japanese_draft_seed_validates_as_scaffold() {
    let root = PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../languages/ja-JP");
    let pack = Pack::load_dir(&root).unwrap();
    assert_eq!(pack.schema_version(), "0.2");
    let diags = pack.validate(Mode::Scaffold, None);
    assert_eq!(
        error_count(&diags),
        0,
        "seed draft must validate in scaffold mode: {diags:?}"
    );
    assert_eq!(
        diags
            .iter()
            .filter(|d| d.severity == Severity::Warning)
            .count(),
        0,
        "seed draft must be warning-clean: {diags:?}"
    );
    // The on-ramp transfer assessment is now authored (K-06); the pack
    // no longer declares unresolved references.
    assert!(
        !codes(&diags).contains(&"declared_unresolved_reference"),
        "migrated seed must not declare unresolved references: {diags:?}"
    );
}

#[test]
fn japanese_seed_is_install_eligible() {
    let root = PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../languages/ja-JP");
    let pack = Pack::load_dir(&root).unwrap();
    let diags = pack.validate(Mode::Install, None);
    // K-32: owner decision 2026-10-04 (LIC-001, pack content) licensed the
    // on-ramp pack CC BY 4.0; install-mode validation must now be clean.
    // Media presence is a build/release concern, not a licensing one
    // (ADR-0016): a CI checkout has no generated .wav bytes, and install-mode
    // validation reports that as a single `media_unbuilt` error. This test pins
    // the licensing/promotion gates; the media gate itself lives in
    // tests/media.rs and runs for real in scripts/build-catalog.sh.
    let errors = diags
        .iter()
        .filter(|d| d.severity == Severity::Error && d.code != "media_unbuilt")
        .count();
    assert_eq!(
        errors, 0,
        "licensed seed must pass install validation: {diags:?}"
    );
}

#[test]
fn japanese_declares_exactly_one_script_introduction_unit() {
    // K-67/ADR-0021: `script-introduction` is the app's only cue for
    // "teach this writing system first". Zero declarations is a valid
    // (feature-off) pack; two would give a fresh learner contradictory
    // starting sets, so the pack pins exactly one.
    let root = PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../languages/ja-JP");
    let pack = Pack::load_dir(&root).unwrap();
    let declared: Vec<&str> = pack
        .instances()
        .iter()
        .filter(|i| i.schema == "unit")
        .filter(|i| {
            i.value
                .get("capabilities")
                .and_then(|c| c.as_array())
                .is_some_and(|caps| caps.iter().any(|c| c == "script-introduction"))
        })
        .map(|i| i.value["id"].as_str().unwrap_or("?"))
        .collect();
    assert_eq!(
        declared,
        ["ja.unit.kana-hiragana-vowels-ko"],
        "ja-JP must declare exactly one script-introduction unit: {declared:?}"
    );
}

/// R08: the Russian on-ramp promises Cyrillic before anything else, so it
/// has to declare the same single cue. Without it a brand-new Russian
/// profile gets no first instruction at all, while the goals behind it stay
/// gated on evidence the learner was never pointed at.
#[test]
fn russian_declares_exactly_one_script_introduction_unit() {
    let root = PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../languages/ru-RU");
    let pack = Pack::load_dir(&root).unwrap();
    let declared: Vec<&str> = pack
        .instances()
        .iter()
        .filter(|i| i.schema == "unit")
        .filter(|i| {
            i.value
                .get("capabilities")
                .and_then(|c| c.as_array())
                .is_some_and(|caps| caps.iter().any(|c| c == "script-introduction"))
        })
        .map(|i| i.value["id"].as_str().unwrap_or("?"))
        .collect();
    assert_eq!(
        declared,
        ["ru.unit.on-ramp.cyrillic-a-o-m-t"],
        "ru-RU must declare exactly one script-introduction unit: {declared:?}"
    );
}

#[test]
fn shipped_packs_keep_the_declared_help_promise() {
    // No-rot guard: every pack that declares the U07 promise must actually
    // satisfy it (full validation for ja-JP/ru-RU is pinned above); this
    // parse-only check pins the declaration itself, never load full packs.
    let root = PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../..");
    for rel in [
        "languages/ja-JP/manifest.yaml",
        "languages/ru-RU/manifest.yaml",
        "examples/eo-community/manifest.yaml",
        "examples/ar-ma/manifest.yaml",
        "tools/pack-templates/example-pack/manifest.yaml",
    ] {
        let text = std::fs::read_to_string(root.join(rel)).unwrap_or_else(|e| panic!("{rel}: {e}"));
        let manifest: serde_yaml::Value =
            serde_yaml::from_str(&text).unwrap_or_else(|e| panic!("{rel}: {e}"));
        assert_eq!(
            manifest
                .get("capabilities")
                .and_then(|c| c.get("scenario_help"))
                .and_then(|v| v.as_bool()),
            Some(true),
            "{rel} must declare capabilities.scenario_help: true"
        );
    }
}
