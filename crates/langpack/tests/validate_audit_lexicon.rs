//! The audit_lexicon surface: script purity + stress defects on a hostile pack;
//! the clean pack stays empty. Source/license audit lives in tests/audit.rs.
//! Split from tests/validate.rs (REFACTOR-VALIDATE-TESTS-001).

mod common;
use common::*;

use lts_langpack::{Pack, Severity};

#[test]
fn lexicon_script_contamination_and_stress_defects_are_caught() {
    let pack = Pack::load_dir(&fixture("invalid-lexicon-script")).unwrap();
    let diags = pack.audit_lexicon();
    let c = codes(&diags);
    assert!(
        c.contains(&"lexicon_script_contamination"),
        "precomposed accents, Hangul, and Latin-in-kana must be flagged: {diags:?}"
    );
    assert!(
        diags
            .iter()
            .any(|d| d.code == "lexicon_stress_multiple" && d.severity == Severity::Error),
        "double stress mark must be an error: {diags:?}"
    );
    assert!(
        c.contains(&"lexicon_form_no_target_script"),
        "romaji-only primary form must be flagged: {diags:?}"
    );
    // The clean demo pack must stay clean under the same audit.
    let clean = Pack::load_dir(&fixture("eo-demo")).unwrap();
    assert!(
        clean.audit_lexicon().is_empty(),
        "eo-demo must pass audit-lexicon: {:?}",
        clean.audit_lexicon()
    );
}
