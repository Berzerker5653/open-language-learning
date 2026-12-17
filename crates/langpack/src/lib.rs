//! Pack loading, schema validation, and semantic checks (docs/04).
//!
//! Layout contract for schema 0.2 packs is defined in [`layout`]; schemas
//! live in `schemas/v0.2/` and are embedded at build time.

pub mod archive;
pub mod audit;
pub mod diagnose;
pub mod graph;
pub mod layout;
pub mod leximport;
pub mod migrate;
pub mod pack;
pub mod schema;
mod timings;
mod validate_gates;
mod validate_ids;
mod validate_media;
mod validate_schema;

pub use diagnose::{Diagnostic, Severity};
pub use pack::{
    GrammarLabel, Instance, Mode, Pack, WordSpan, parse_grammar_labels, parse_word_timings,
};
