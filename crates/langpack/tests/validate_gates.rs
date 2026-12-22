//! Gate and promotion fixtures: license/redistribution gates, review-promotion
//! enforcement and modality-deferred prerequisites — the codes emitted by
//! src/validate_gates.rs. Split from tests/validate.rs (REFACTOR-VALIDATE-TESTS-001).

mod common;
use common::*;

use lts_langpack::{Mode, Severity};

#[test]
fn draft_unresolved_reference_and_license_gates_block_install() {
    let diags = validate("valid-scaffold-draft", Mode::Install);
    let c = codes(&diags);
    assert!(
        c.contains(&"declared_unresolved_reference"),
        "declared unresolved refs reject promotion: {diags:?}"
    );
    assert!(
        c.contains(&"redistribution_blocked"),
        "license gate must fire: {diags:?}"
    );
    assert!(error_count(&diags) >= 2);
}

#[test]
fn deferred_modality_prerequisites_are_representable() {
    let diags = validate("valid-deferred-modality", Mode::Install);
    assert_eq!(
        error_count(&diags),
        0,
        "speaking-scoped prereqs in a speaking-deferred pack must not error: {diags:?}"
    );
}

#[test]
fn status_flip_with_review_record_is_clean() {
    // GitHub review flow: a PR that flips status must add the record.
    let diags = validate("valid-reviewed-item", Mode::Install);
    assert_eq!(
        error_count(&diags),
        0,
        "reviewed item with record must install: {diags:?}"
    );
    assert!(
        !codes(&diags).contains(&"review_promotion_unsupported"),
        "{diags:?}"
    );
}

#[test]
fn ai_only_approval_cannot_promote_to_verified() {
    let diags = validate("invalid-fake-promotion", Mode::Scaffold);
    assert!(
        codes(&diags).contains(&"review_promotion_unsupported"),
        "ai-assisted approval must not support `verified`: {diags:?}"
    );
    let install = validate("invalid-fake-promotion", Mode::Install);
    assert!(
        install
            .iter()
            .any(|d| d.code == "review_promotion_unsupported" && d.severity == Severity::Error),
        "install must hard-fail a fabricated promotion: {install:?}"
    );
}
