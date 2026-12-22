//! PACK-SPEC-EXPLAIN-001: the optional `explanation` field.
//!
//! Pins the schema side of docs/PACK_AUTHORING_CONTRACT.md §Explanations:
//! the field validates in shape on every content type that carries it,
//! malformed shapes are rejected, and the valid-minimal fixture exercises
//! it through full-pack validation (see `validate_schema.rs::valid_minimal_is_clean`,
//! which runs the fixture in both modes after this card added the field).

use lts_langpack::schema::SchemaSet;
use serde_json::{Value, json};
use std::fs;

fn validate_line(schema: &str, row: &Value) -> usize {
    let set = SchemaSet::load().expect("embedded schema set loads");
    let validator = set
        .validator(schema, true)
        .unwrap_or_else(|err| panic!("validator `{schema}` must compile: {err}"));
    validator.iter_errors(row).count()
}

/// A minimal row satisfying each schema's required fields, with the given
/// `explanation` value inserted.
fn row(kind: &str, explanation: Value) -> Value {
    let mut row = match kind {
        "sentence" => json!({
            "id": "xx.sent.on-ramp.greet",
            "status": "draft",
            "text": "tola mara",
            "sources": ["fixture-explanation"],
        }),
        "orthography-unit" => json!({
            "id": "xx.orth.demo.kh",
            "status": "draft",
            "symbol": "х",
            "reading": "sound kh",
            "sources": ["fixture-explanation"],
        }),
        "kanji" => json!({
            "id": "xx.kanji.demo.garden",
            "status": "draft",
            "character": "庭",
            "meanings": ["garden"],
            "readings": ["にわ"],
            "radicals": ["广"],
            "sources": ["fixture-explanation"],
        }),
        // lexicon-entry (default)
        _ => json!({
            "id": "xx.lex.demo.tola",
            "status": "draft",
            "forms": [{"text": "tola", "is_primary": true}],
            "glosses": {"en-US": ["hello"]},
            "sources": ["fixture-explanation"],
        }),
    };
    row.as_object_mut()
        .expect("row object")
        .insert("explanation".to_string(), explanation);
    row
}

#[test]
fn explanation_validates_on_every_content_type_that_carries_it() {
    let good = "Tola is the hello you give when you meet someone — it is not a farewell.";
    for kind in ["lexicon-entry", "sentence", "orthography-unit", "kanji"] {
        let errors = validate_line(kind, &row(kind, json!(good)));
        assert_eq!(
            errors, 0,
            "`{kind}` must accept a well-formed explanation row, got {errors} schema errors"
        );
    }
}

#[test]
fn malformed_explanations_are_rejected() {
    // Control: the well-formed row passes.
    assert_eq!(
        validate_line(
            "lexicon-entry",
            &row("lexicon-entry", json!("well-formed anchor"))
        ),
        0
    );

    let malformed = [
        ("empty string", json!("")),
        ("integer", json!(42)),
        ("object", json!({"why": "nope"})),
        ("boolean", json!(true)),
        ("null", json!(null)),
    ];
    for (label, value) in malformed {
        let errors = validate_line("lexicon-entry", &row("lexicon-entry", value));
        assert!(
            errors >= 1,
            "`{label}` explanation must be rejected by lexicon-entry"
        );
    }

    // The strictness itself is unchanged: an unknown sibling field still fails.
    let mut unknown = row("lexicon-entry", json!("well-formed anchor"));
    unknown
        .as_object_mut()
        .expect("row object")
        .insert("explanations".to_string(), json!({"en-US": ["hello"]}));
    assert!(
        validate_line("lexicon-entry", &unknown) >= 1,
        "additionalProperties:false must still reject unknown fields"
    );
}

#[test]
fn valid_minimal_fixture_exercises_the_field() {
    // PACK-SPEC-EXPLAIN-001 acceptance: "a minimal fixture pack exercising
    // explanation fields passes langpack validation". `validate_schema.rs` runs this
    // fixture through full validation in both modes; this pin keeps the
    // fixture from silently losing the field.
    let path = concat!(
        env!("CARGO_MANIFEST_DIR"),
        "/../../tests/fixtures/packs/valid-minimal/lexicon/entries.jsonl"
    );
    let text = fs::read_to_string(path).expect("fixture lexicon readable");
    let mut with_explanation = 0usize;
    for line in text.lines().filter(|l| !l.trim().is_empty()) {
        let row: Value = serde_json::from_str(line).expect("fixture row is JSON");
        match row.get("explanation") {
            Some(Value::String(s)) if !s.is_empty() => with_explanation += 1,
            other => panic!("fixture explanation must be a non-empty string, got {other:?}"),
        }
    }
    assert!(
        with_explanation >= 1,
        "valid-minimal fixture must exercise at least one explanation field"
    );
}
