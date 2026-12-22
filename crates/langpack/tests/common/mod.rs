//! Shared fixture builders for the langpack validator conformance suites
//! (REFACTOR-VALIDATE-TESTS-001: moved out of tests/validate.rs byte-identically;
//! `#![allow(dead_code)]` is required because each integration-test binary links
//! the whole module and uses only part of it; helpers are `pub` inside this private
//! test-only module purely so `use common::*;` can re-export them).
#![allow(dead_code)]

use lts_langpack::{Mode, Pack, Severity};
use std::path::PathBuf;

pub fn fixture(name: &str) -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR"))
        .join("../../tests/fixtures/packs")
        .join(name)
}

pub fn validate(name: &str, mode: Mode) -> Vec<lts_langpack::Diagnostic> {
    let pack = Pack::load_dir(&fixture(name)).unwrap_or_else(|e| panic!("cannot load {name}: {e}"));
    pack.validate(mode, None)
}

pub fn codes(diags: &[lts_langpack::Diagnostic]) -> Vec<&str> {
    diags.iter().map(|d| d.code.as_str()).collect()
}

pub fn error_count(diags: &[lts_langpack::Diagnostic]) -> usize {
    diags
        .iter()
        .filter(|d| d.severity == Severity::Error)
        .count()
}

// --- K-67/ADR-0021: unit capability declarations ---
// A unit may declare `capabilities` (currently only `script-introduction`).
// A claim needs content; an unknown name must fail loudly; the absence of
// the key must change nothing. Each case drops one unit onto a temp copy
// of `valid-minimal` so the checks are pinned without freezing a whole
// fixture tree per case.

pub fn copy_dir(from: &std::path::Path, to: &std::path::Path) {
    std::fs::create_dir_all(to).expect("create dir");
    for entry in std::fs::read_dir(from).expect("read dir").flatten() {
        let dest = to.join(entry.file_name());
        if entry.file_type().map(|t| t.is_dir()).unwrap_or(false) {
            copy_dir(&entry.path(), &dest);
        } else {
            std::fs::copy(entry.path(), &dest).expect("copy file");
        }
    }
}

// --- U07 (review finding): scenario help must be delivered, tokens
// must never be learner-facing labels ---
// A ladder rung the learner can press is a promise: every rung > 0 in
// a 0.2 scenario needs a support payload on every node, every
// expected_actions token needs a learner-facing action_labels entry,
// and choices help needs at least two replies. Each case drops one
// scenario onto a temp copy of `valid-minimal` so the codes are pinned
// without freezing a whole fixture tree per case.

pub fn fixture_copy() -> tempfile::TempDir {
    let tmp = tempfile::tempdir().expect("tempdir");
    let seed =
        PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../tests/fixtures/packs/valid-minimal");
    copy_dir(&seed, tmp.path());
    tmp
}

pub fn add_scenario(dir: &std::path::Path, scenario_yaml: &str) {
    let dir = dir.join("activities/scenarios");
    std::fs::create_dir_all(&dir).expect("scenarios dir");
    std::fs::write(dir.join("000-help.yaml"), scenario_yaml).expect("write scenario");
}

pub fn pack_with_scenario(scenario_yaml: &str, help_declared: bool) -> (tempfile::TempDir, Pack) {
    let tmp = fixture_copy();
    if help_declared {
        // ADR-0038: the U07 codes only fire for packs that declared the
        // promise; the fixture manifest is otherwise shared unmodified.
        let manifest = tmp.path().join("manifest.yaml");
        let text = std::fs::read_to_string(&manifest).expect("fixture manifest");
        std::fs::write(
            &manifest,
            text.replace(
                "  writing: true\n",
                "  writing: true\n  scenario_help: true\n",
            ),
        )
        .expect("declare scenario_help");
    }
    add_scenario(tmp.path(), scenario_yaml);
    let pack = Pack::load_dir(tmp.path()).expect("load pack");
    (tmp, pack)
}

pub const U07_RUNGED_LADDER: &str = "\
support_ladder:
- support_level: 0
  description: No supports
- support_level: 2
  description: Key phrase card
transfer_variants_required: 0
";

pub const U07_INDEPENDENT_LADDER: &str = "\
support_ladder:
- support_level: 0
  description: No supports
transfer_variants_required: 0
";

pub fn u07_scenario(node_extra: &str, ladder: &str) -> String {
    format!(
        "\
id: es.scenario.u07.help
goal_id: es.goal.intro.greet
title: Ask the time
nodes:
- id: es.scenario.u07.help.open
  prompt: Ask a passer-by what time it is.
  expected_actions: [ask-time]
{node_extra}  next: []
{ladder}"
    )
}

// (Explicit \n escapes: a `"\`-continuation would strip the first
// line's two-space node indent, producing invalid YAML.)
pub const U07_HELP_DELIVERED: &str = "  support:\n    - level: 2\n      kind: gloss\n      text: Say the words that ask for the time.\n";

pub const U07_LABELLED: &str = "  action_labels:\n    ask-time: Ask what time it is\n";
