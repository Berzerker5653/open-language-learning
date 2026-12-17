//! Optional media sidecar parsing: word timings and grammar labels.
//!
//! Carved out of `pack` (REFACTOR-PACK-VALIDATE-001, review §4) — the
//! sidecar readers are parsing utilities, not pack-loading or validation
//! logic. `pack` re-exports the public items, so every existing path
//! (`lts_langpack::pack::*` and the lib.rs root re-export) resolves
//! unchanged.

use std::collections::BTreeMap;

/// One word of a clip's in-clip audio timing (WORD-TIMING-001). `w` is the
/// exact pack-text token (stress marks preserved); `s`/`e` are seconds within
/// the clip, monotonic by contract but never relied on by consumers.
#[derive(Clone, Debug, PartialEq, serde::Deserialize, serde::Serialize)]
pub struct WordSpan {
    pub w: String,
    pub s: f64,
    pub e: f64,
}

/// One `media/words.jsonl` row: clip id plus its word spans.
#[derive(Debug, serde::Deserialize)]
struct WordRow {
    id: String,
    words: Vec<WordSpan>,
}

/// GRAMMAR-LABELS-001: one token's compact learner label (noun/adjective:
/// case+number; verb: aspect+tense) precomputed at pack build time by
/// `scripts/build-grammar-labels.py`. `token` is the raw whitespace token
/// exactly as the sentence text splits it (punctuation intact), so the
/// app can verify alignment before attaching the label.
#[derive(Debug, Clone, PartialEq, serde::Deserialize)]
pub struct GrammarLabel {
    #[serde(rename = "t")]
    pub token: String,
    #[serde(rename = "l")]
    pub label: String,
}

/// One `media/labels.jsonl` row: sentence id plus its labeled tokens.
#[derive(Debug, serde::Deserialize)]
struct LabelRow {
    id: String,
    tokens: Vec<GrammarLabel>,
}

/// Parse the optional `media/labels.jsonl` sidecar (GRAMMAR-LABELS-001):
/// one sentence per line, labeled tokens in sentence order. Follows the
/// `parse_word_timings` posture exactly — a malformed row is an error
/// naming its line, never a half-trusted overlay.
pub fn parse_grammar_labels(text: &str) -> Result<BTreeMap<String, Vec<GrammarLabel>>, String> {
    let mut out: BTreeMap<String, Vec<GrammarLabel>> = BTreeMap::new();
    for (line, text) in text.lines().enumerate() {
        if text.trim().is_empty() {
            continue;
        }
        match serde_json::from_str::<LabelRow>(text) {
            Ok(row) => {
                out.insert(row.id, row.tokens);
            }
            Err(e) => return Err(format!("line {}: {e}", line + 1)),
        }
    }
    Ok(out)
}

/// Parse the optional `media/words.jsonl` sidecar (WORD-TIMING-001): one
/// `{"id": ..., "words": [{w, s, e}]}` row per clip. The file is an additive
/// overlay — packs without it load unchanged and yield an empty map. A
/// malformed row names its line so the failure is locatable.
pub fn parse_word_timings(text: &str) -> Result<BTreeMap<String, Vec<WordSpan>>, String> {
    let mut out: BTreeMap<String, Vec<WordSpan>> = BTreeMap::new();
    for (line, text) in text.lines().enumerate() {
        if text.trim().is_empty() {
            continue;
        }
        match serde_json::from_str::<WordRow>(text) {
            Ok(row) => {
                out.insert(row.id, row.words);
            }
            Err(e) => return Err(format!("line {}: {e}", line + 1)),
        }
    }
    Ok(out)
}
