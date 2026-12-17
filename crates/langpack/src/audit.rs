//! Source/license audit (PACK-003, docs/10).
//!
//! Split three ways by audit surface (REFACTOR-PACK-VALIDATE-001, review
//! §4): `audit_licenses` (source provenance completeness + license/
//! redistribution audit + attribution report), `audit_lexicon` (script
//! purity + stress), and `audit_media` (media integrity, ADR-0016). Each
//! surface is its own `impl Pack` block in its own file; this file is the
//! module root and re-exports the report type so the public path
//! `lts_langpack::audit::AttributionEntry` is unchanged.

mod audit_lexicon;
mod audit_licenses;
mod audit_media;

pub use audit_licenses::AttributionEntry;
