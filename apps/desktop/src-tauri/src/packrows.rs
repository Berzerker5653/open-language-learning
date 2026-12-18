//! Typed pack-content row shapes and the one lenient JSONL reader
//! (REFACTOR-RUST-INFRA-001 slice S2, review §2).
//!
//! Every content reader used to hand-parse each line into
//! `serde_json::Value` and re-extract fields with `and_then` chains —
//! thirteen-plus copies of the same skeleton, each re-deriving the
//! per-field fallbacks by hand. This module is the single home of:
//!
//! - [`read_jsonl`]: the lenient-parse contract, defined once. A line
//!   that is not valid JSON, or not valid `T`, is skipped; a single bad
//!   line in a sharded pack file never fails the read. The lenient-parse
//!   tests in the crate (which run against the real reference packs) are
//!   the semantic spec and stay green.
//! - The typed row structs (`LexRow`, `OrthRow`, `KanjiRow`,
//!   `ContrastRow`, `SentenceRow`, `StoryRow`, …) mirroring the pack
//!   JSONL/YAML schemas with `#[serde(default)]` on every field.
//! - The `*Entry` conversions from a row to the UI-facing struct of the
//!   same family (`LexEntry`, `OrthEntry`, …). Each conversion preserves
//!   EXACTLY the fallback the hand-written extractor applied per field:
//!   `status` defaults to `"draft"` where the extractor defaulted it
//!   (kanji `status` is required — a missing one skips the row), `sound`
//!   falls back to `reading`, empty-string filters stay where they were,
//!   and fields the extractor did NOT empty-filter stay unfiltered
//!   (sentence `text`, cloze targets, writing-prompt gloss).
//!
//! Language neutrality (docs/00) is untouched: nothing here names a
//! script or a language; every shape decision is pack data.

use serde::Deserialize;

use crate::{
    ContrastEntry, ContrastItem, ContrastProduction, KanjiEntry, LexEntry, OrthEntry, PhraseSlot,
    ProvenanceClaim, SentenceEntry, StoryEntry,
};

/// The one lenient JSONL contract: parse every line as `T`; a line that
/// is not valid JSON or not valid `T` (including empty and whitespace-only
/// lines, which every reader used to trim-and-skip by hand) is skipped.
pub(crate) fn read_jsonl<T: serde::de::DeserializeOwned>(text: &str) -> Vec<T> {
    text.lines()
        .filter_map(|line| serde_json::from_str::<T>(line).ok())
        .collect()
}

// ---------------------------------------------------------------------------
// Shared lexicon row shapes (`lexicon/*.jsonl`).
// ---------------------------------------------------------------------------

/// One declared form of a lexicon entry.
#[derive(Deserialize)]
pub(crate) struct FormRow {
    #[serde(default)]
    pub(crate) text: Option<String>,
    #[serde(default)]
    pub(crate) script: Option<String>,
    #[serde(default)]
    pub(crate) is_primary: Option<bool>,
}

/// One declared reading. A reading carrying `transliteration_system` is a
/// romanization, not a pronunciation (see [`pick_reading`]).
#[derive(Deserialize)]
pub(crate) struct ReadingRow {
    #[serde(default)]
    pub(crate) text: Option<String>,
    #[serde(default)]
    pub(crate) script: Option<String>,
    #[serde(default)]
    pub(crate) transliteration_system: Option<String>,
}

/// K-44: one declared phrase slot — a variable part of the surface form.
#[derive(Deserialize)]
pub(crate) struct SlotRow {
    #[serde(default)]
    pub(crate) text: Option<String>,
    #[serde(default)]
    pub(crate) alternatives: Vec<String>,
    #[serde(default)]
    pub(crate) label: Option<String>,
}

/// One `lexicon/*.jsonl` row as the pack declares it. The UI-facing
/// [`LexEntry`] is derived from this row by [`lex_entry`].
#[derive(Deserialize)]
pub(crate) struct LexRow {
    #[serde(default)]
    pub(crate) id: Option<String>,
    #[serde(default)]
    pub(crate) forms: Vec<FormRow>,
    #[serde(default)]
    pub(crate) readings: Vec<ReadingRow>,
    /// Locale -> gloss list. Serde's map is sorted (BTreeMap), so
    /// `values().next()` is the same "first locale the pack ships" the
    /// `serde_json::Map` extraction used.
    #[serde(default)]
    pub(crate) glosses: std::collections::BTreeMap<String, Vec<String>>,
    #[serde(default)]
    pub(crate) kind: Option<String>,
    #[serde(default)]
    pub(crate) slots: Vec<SlotRow>,
    #[serde(default)]
    pub(crate) part_of_speech: Option<String>,
    #[serde(default)]
    pub(crate) status: Option<String>,
    /// EXPLAIN-PACK-001 / PACK-SPEC-EXPLAIN-001: the pack's authored
    /// explanation for this entry, when it carries one. Absent or empty =
    /// the pack carries none, and the explain path falls back to the item's
    /// other authored surfaces (gloss, mnemonic) — it never invents content.
    #[serde(default)]
    pub(crate) explanation: Option<String>,
}

/// The first gloss the pack ships, for label building. The caller applies
/// its own empty-filter (or not) exactly as the hand-written extractor did.
pub(crate) fn lex_first_gloss(
    glosses: &std::collections::BTreeMap<String, Vec<String>>,
) -> Option<&str> {
    glosses
        .values()
        .next()
        .and_then(|list| list.first())
        .map(String::as_str)
}

// ---------------------------------------------------------------------------
// Orthography rows (`orthography/*.jsonl`).
// ---------------------------------------------------------------------------

/// One written form of an orthography letter (e.g. ["А", "а"]).
#[derive(Deserialize)]
pub(crate) struct OrthFormRow {
    #[serde(default)]
    pub(crate) symbol: Option<String>,
}

/// One `orthography/*.jsonl` row as the pack declares it.
#[derive(Deserialize)]
pub(crate) struct OrthRow {
    #[serde(default)]
    pub(crate) id: Option<String>,
    #[serde(default)]
    pub(crate) symbol: Option<String>,
    #[serde(default)]
    pub(crate) reading: Option<String>,
    #[serde(default)]
    pub(crate) status: Option<String>,
    #[serde(default)]
    pub(crate) teaching_order: Option<i64>,
    #[serde(default)]
    pub(crate) sound: Option<String>,
    #[serde(default)]
    pub(crate) script: Option<String>,
    #[serde(default)]
    pub(crate) confusable_with: Vec<String>,
    #[serde(default)]
    pub(crate) forms: Vec<OrthFormRow>,
    #[serde(default)]
    pub(crate) mnemonic: Option<String>,
    /// EXPLAIN-PACK-001 / PACK-SPEC-EXPLAIN-001: authored explanation,
    /// sibling of `mnemonic` (empty counts as absent).
    #[serde(default)]
    pub(crate) explanation: Option<String>,
}

// ---------------------------------------------------------------------------
// Kanji rows (`kanji/*.jsonl`).
// ---------------------------------------------------------------------------

/// One `kanji/*.jsonl` row as the pack declares it. NOTE: unlike the other
/// families, kanji `status` is REQUIRED by the extractor — a row without
/// one is skipped, never defaulted.
#[derive(Deserialize)]
pub(crate) struct KanjiRow {
    #[serde(default)]
    pub(crate) id: Option<String>,
    #[serde(default)]
    pub(crate) character: Option<String>,
    #[serde(default)]
    pub(crate) meanings: Vec<String>,
    #[serde(default)]
    pub(crate) readings: Vec<String>,
    #[serde(default)]
    pub(crate) radicals: Vec<String>,
    #[serde(default)]
    pub(crate) mnemonic: Option<String>,
    /// EXPLAIN-PACK-001 / PACK-SPEC-EXPLAIN-001: authored explanation,
    /// sibling of `mnemonic` (empty counts as absent).
    #[serde(default)]
    pub(crate) explanation: Option<String>,
    #[serde(default)]
    pub(crate) status: Option<String>,
}

// ---------------------------------------------------------------------------
// Phonology contrast rows (`phonology/contrasts.jsonl`).
// ---------------------------------------------------------------------------

/// One member of a contrast set.
#[derive(Deserialize)]
pub(crate) struct ContrastItemRow {
    #[serde(default)]
    pub(crate) text: Option<String>,
}

/// The pack's optional production-scoring target.
#[derive(Deserialize)]
pub(crate) struct ProductionRow {
    #[serde(default)]
    pub(crate) measure: Option<String>,
    #[serde(default)]
    pub(crate) expected_ratio: Option<f64>,
    #[serde(default)]
    pub(crate) tolerance_low: Option<f64>,
    #[serde(default)]
    pub(crate) tolerance_high: Option<f64>,
}

/// One `phonology/contrasts.jsonl` row as the pack declares it.
#[derive(Deserialize)]
pub(crate) struct ContrastRow {
    #[serde(default)]
    pub(crate) id: Option<String>,
    #[serde(default)]
    pub(crate) description: Option<String>,
    #[serde(default)]
    pub(crate) feature_id: Option<String>,
    #[serde(default)]
    pub(crate) items: Vec<ContrastItemRow>,
    #[serde(default)]
    pub(crate) production: Option<ProductionRow>,
    #[serde(default)]
    pub(crate) status: Option<String>,
}

// ---------------------------------------------------------------------------
// Sentence rows (`sentences/*.jsonl`) and story docs (`stories/*.yaml`).
// ---------------------------------------------------------------------------

/// One `sentences/*.jsonl` row as the pack declares it.
#[derive(Deserialize)]
pub(crate) struct SentenceRow {
    #[serde(default)]
    pub(crate) id: Option<String>,
    #[serde(default)]
    pub(crate) text: Option<String>,
    #[serde(default)]
    pub(crate) reading: Option<String>,
    #[serde(default)]
    pub(crate) romaji: Option<String>,
    #[serde(default)]
    pub(crate) gloss: Option<String>,
    #[serde(default)]
    pub(crate) cloze_targets: Vec<String>,
    #[serde(default)]
    pub(crate) status: Option<String>,
    /// EXPLAIN-PACK-001 / PACK-SPEC-EXPLAIN-001: authored explanation for
    /// the sentence (empty counts as absent).
    #[serde(default)]
    pub(crate) explanation: Option<String>,
}

/// One `stories/*.yaml` document as the pack declares it (K-13).
#[derive(Deserialize)]
pub(crate) struct StoryRow {
    #[serde(default)]
    pub(crate) id: Option<String>,
    #[serde(default)]
    pub(crate) title: Option<String>,
    #[serde(default)]
    pub(crate) description: Option<String>,
    #[serde(default)]
    pub(crate) sentences: Vec<String>,
    #[serde(default)]
    pub(crate) status: Option<String>,
}

// ---------------------------------------------------------------------------
// Small single-purpose row shapes (id-only and claim readers).
// ---------------------------------------------------------------------------

/// A row that only contributes its `id` (content-id sweeps, media ids).
#[derive(Deserialize)]
pub(crate) struct IdRow {
    #[serde(default)]
    pub(crate) id: Option<String>,
}

/// One `assessments/definitions.jsonl` row's goal reference.
#[derive(Deserialize)]
pub(crate) struct GoalIdRow {
    #[serde(default)]
    pub(crate) goal_id: Option<String>,
}

/// One `media/manifest.jsonl` row (ADR-0016: the manifest is
/// authoritative for shipped audio).
#[derive(Deserialize)]
pub(crate) struct MediaManifestRow {
    #[serde(default)]
    pub(crate) id: Option<String>,
    #[serde(default)]
    pub(crate) file: Option<String>,
    #[serde(default)]
    pub(crate) provenance: Option<String>,
}

/// One claims-tally row: counted when it carries an `id`; its review
/// posture is `status`, else `review_status`, else "unlabeled".
#[derive(Deserialize)]
pub(crate) struct ClaimRow {
    #[serde(default)]
    pub(crate) id: Option<String>,
    #[serde(default)]
    pub(crate) status: Option<String>,
    #[serde(default)]
    pub(crate) review_status: Option<String>,
}

/// One `sources.jsonl` provenance row (the pack's own claims about where
/// its content came from). Display-only; never upgrades trust.
#[derive(Deserialize)]
pub(crate) struct SourceRow {
    #[serde(default)]
    pub(crate) id: Option<String>,
    #[serde(default)]
    pub(crate) title: Option<String>,
    #[serde(default)]
    pub(crate) url: Option<String>,
    #[serde(default)]
    pub(crate) retrieved: Option<String>,
    #[serde(default)]
    pub(crate) content_hash: Option<String>,
    #[serde(default)]
    pub(crate) license: Option<SourceLicenseRow>,
    #[serde(default)]
    pub(crate) access: Option<SourceAccessRow>,
    #[serde(rename = "use", default)]
    pub(crate) use_: Option<SourceUseRow>,
}

#[derive(Deserialize)]
pub(crate) struct SourceLicenseRow {
    #[serde(default)]
    pub(crate) spdx: Option<String>,
    #[serde(default)]
    pub(crate) text_url: Option<String>,
}

#[derive(Deserialize)]
pub(crate) struct SourceAccessRow {
    #[serde(default)]
    pub(crate) mode: Option<String>,
    #[serde(default)]
    pub(crate) notes: Option<String>,
}

#[derive(Deserialize)]
pub(crate) struct SourceUseRow {
    #[serde(default)]
    pub(crate) attribution_text: Option<String>,
    #[serde(default)]
    pub(crate) notes: Option<String>,
    /// Schema-defaulting to true (the row's own declaration wins when present).
    #[serde(default)]
    pub(crate) attribution_required: Option<bool>,
    #[serde(default)]
    pub(crate) redistribution_allowed: Option<bool>,
}

// ---------------------------------------------------------------------------
// Row -> UI-entry conversions (the per-field fallbacks, audited once).
// ---------------------------------------------------------------------------

/// Pack-declared readings, ranked for the two jobs the app has: showing a
/// pronunciation hint, and choosing the string to hand the speech engine.
///
/// A reading carrying `transliteration_system` is a romanization, not a
/// pronunciation, so it is never returned. Otherwise the reading written in
/// a *different* script from the primary form is the one that explains a
/// logographic surface — and it is also the only form the bake engine is
/// ever fed (K-65: the declared reading, never the surface or a romaji).
///
/// Which scripts exist is the pack's business: nothing here names a script
/// (the reading-selection `"hiragana"` literal this replaced was itself a
/// language rule living in the engine — K-67 moves that kind of choice into
/// pack data).
pub(crate) fn pick_reading(
    readings: &[ReadingRow],
    primary_script: Option<&str>,
) -> Option<String> {
    let usable: Vec<&ReadingRow> = readings
        .iter()
        .filter(|r| r.transliteration_system.is_none())
        .collect();
    let chosen = usable
        .iter()
        .find(|r| primary_script.is_some_and(|s| r.script.as_deref() != Some(s)))
        .or(usable.first())?;
    chosen
        .text
        .as_deref()
        .filter(|t| !t.is_empty())
        .map(String::from)
}

/// A lexicon entry reduced to what the UI and the practice runner need.
/// Malformed rows (missing/invalid id, no usable surface form, no gloss)
/// are skipped — exactly the rows the hand-written extractor skipped.
pub(crate) fn lex_entry(row: LexRow) -> Option<LexEntry> {
    let id = row.id?;
    if lts_domain::ContentId::parse(&id).is_err() {
        return None;
    }
    let primary = row
        .forms
        .iter()
        .find(|f| f.is_primary.unwrap_or(false))
        .or(row.forms.first());
    let surface = primary
        .and_then(|f| f.text.as_deref())
        .filter(|t| !t.is_empty())?;
    let reading = pick_reading(&row.readings, primary.and_then(|f| f.script.as_deref()));
    let gloss = lex_first_gloss(&row.glosses)?.to_string();
    if gloss.is_empty() {
        return None;
    }
    // K-44: phrase records declare slots — variable parts of the
    // surface form. A slot's `text` must occur verbatim in the
    // surface (same verbatim rule as sentence cloze targets);
    // malformed slots are skipped, never guessed at.
    let kind = row.kind.unwrap_or_else(|| "word".to_string());
    let slots: Vec<PhraseSlot> = row
        .slots
        .iter()
        .filter_map(|s| {
            let text = s.text.as_deref()?;
            if text.is_empty() || !surface.contains(text) {
                return None;
            }
            Some(PhraseSlot {
                text: text.to_string(),
                alternatives: s.alternatives.clone(),
                label: s.label.clone(),
            })
        })
        .collect();
    let readings: Vec<String> = row
        .readings
        .iter()
        .filter(|r| r.transliteration_system.is_none())
        .filter_map(|r| r.text.as_deref())
        .filter(|t| !t.is_empty())
        .map(String::from)
        .collect();
    // IN-APP-IME-001 phase 2: the entry's other declared forms (kanji
    // forms beside a kana surface, variants) in declaration order,
    // duplicates and the surface itself excluded. The IME candidate
    // lookup reads exactly these — a candidate always traces back to
    // the entry id that carries it.
    let mut alt_forms: Vec<String> = row
        .forms
        .iter()
        .filter_map(|f| f.text.as_deref())
        .filter(|t| !t.is_empty() && *t != surface)
        .map(String::from)
        .collect();
    alt_forms.dedup();
    Some(LexEntry {
        id,
        surface: surface.to_string(),
        reading,
        romaji: row
            .readings
            .iter()
            .find(|r| r.transliteration_system.is_some())
            .and_then(|r| r.text.clone()),
        gloss,
        status: row.status.unwrap_or_else(|| "draft".to_string()),
        kind,
        slots,
        pos: row.part_of_speech,
        readings,
        alt_forms,
        // EXPLAIN-PACK-001: the pack's authored explanation when it carries
        // one; empty or whitespace-only counts as absent, so the composer
        // never renders a blank explanation.
        explanation: row.explanation.filter(|s| !s.trim().is_empty()),
    })
}

/// An orthography unit reduced to what the script-instruction runner
/// needs. LETTER-UNIT-MODEL-001: `sound` defaults to the reading when the
/// pack does not separate the two.
pub(crate) fn orth_entry(row: OrthRow) -> Option<OrthEntry> {
    let id = row.id?;
    if lts_domain::ContentId::parse(&id).is_err() {
        return None;
    }
    let symbol = row.symbol.filter(|s| !s.is_empty())?;
    let reading = row.reading.filter(|s| !s.is_empty())?;
    Some(OrthEntry {
        id,
        sound: row
            .sound
            .filter(|s| !s.is_empty())
            .unwrap_or_else(|| reading.clone()),
        reading,
        status: row.status.unwrap_or_else(|| "draft".to_string()),
        teaching_order: row.teaching_order,
        script: row.script.unwrap_or_default(),
        confusable_with: row.confusable_with,
        forms: row
            .forms
            .into_iter()
            .filter_map(|f| f.symbol)
            .filter(|s| !s.is_empty())
            .collect(),
        mnemonic: row.mnemonic.filter(|s| !s.is_empty()),
        // EXPLAIN-PACK-001: whitespace-only counts as absent.
        explanation: row.explanation.filter(|s| !s.trim().is_empty()),
        symbol,
    })
}

/// A character-instruction item reduced to what the kanji drill needs
/// (Heisig/WaniKani-style). Kanji `status` is required: a row without one
/// is skipped, exactly as the hand-written extractor did.
pub(crate) fn kanji_entry(row: KanjiRow) -> Option<KanjiEntry> {
    let KanjiRow {
        id,
        character,
        meanings,
        readings,
        radicals,
        mnemonic,
        explanation,
        status,
    } = row;
    let id = id?;
    if lts_domain::ContentId::parse(&id).is_err() {
        return None;
    }
    let character = character?;
    let status = status?;
    if character.is_empty() {
        return None;
    }
    if meanings.is_empty() || readings.is_empty() {
        return None;
    }
    Some(KanjiEntry {
        id,
        character,
        meanings,
        readings,
        radicals,
        mnemonic: mnemonic.filter(|s| !s.is_empty()),
        // EXPLAIN-PACK-001: empty or whitespace-only counts as absent.
        explanation: explanation.filter(|s| !s.trim().is_empty()),
        status,
    })
}

/// A phonological contrast reduced to what the discrimination runner
/// needs (K-10). A contrast needs at least two non-empty member texts;
/// `production` is kept only when it declares both `measure` and
/// `expected_ratio` (tolerances default 0.85/1.25).
pub(crate) fn contrast_entry(row: ContrastRow) -> Option<ContrastEntry> {
    let id = row.id?;
    if lts_domain::ContentId::parse(&id).is_err() {
        return None;
    }
    let items: Vec<ContrastItem> = row
        .items
        .into_iter()
        .filter_map(|i| i.text)
        .filter(|t| !t.is_empty())
        .map(|text| ContrastItem { text })
        .collect();
    if items.len() < 2 {
        return None;
    }
    let production = row.production.and_then(|p| {
        let measure = p.measure?;
        let expected_ratio = p.expected_ratio?;
        Some(ContrastProduction {
            measure,
            expected_ratio,
            tolerance_low: p.tolerance_low.unwrap_or(0.85),
            tolerance_high: p.tolerance_high.unwrap_or(1.25),
        })
    });
    Some(ContrastEntry {
        id,
        description: row
            .description
            .unwrap_or_else(|| "phonological contrast".to_string()),
        feature_id: row.feature_id.unwrap_or_default(),
        items,
        production,
        status: row.status.unwrap_or_else(|| "draft".to_string()),
    })
}

/// K-12: pack-declared sentence content. NOTE: sentence `text` is required
/// but NOT empty-filtered, and cloze targets keep empty strings — exactly
/// as the hand-written extractor did.
pub(crate) fn sentence_entry(row: SentenceRow) -> Option<SentenceEntry> {
    let id = row.id?;
    if lts_domain::ContentId::parse(&id).is_err() {
        return None;
    }
    let text = row.text?;
    Some(SentenceEntry {
        id,
        text,
        reading: row.reading,
        romaji: row.romaji,
        gloss: row.gloss,
        cloze_targets: row.cloze_targets,
        status: row.status.unwrap_or_else(|| "draft".to_string()),
        // EXPLAIN-PACK-001: empty or whitespace-only counts as absent.
        explanation: row.explanation.filter(|s| !s.trim().is_empty()),
    })
}

/// K-13: a graded-reading story. Sentences that are not valid content ids
/// are dropped from the sequence (the story itself is kept).
pub(crate) fn story_entry(row: StoryRow) -> Option<StoryEntry> {
    let id = row.id?;
    if lts_domain::ContentId::parse(&id).is_err() {
        return None;
    }
    let sentences = row
        .sentences
        .into_iter()
        .filter(|s| lts_domain::ContentId::parse(s).is_ok())
        .collect();
    Some(StoryEntry {
        id,
        title: row.title.unwrap_or_default(),
        description: row.description,
        sentences,
        status: row.status.unwrap_or_else(|| "draft".to_string()),
    })
}

/// The pack's own provenance claim for one `sources.jsonl` row, rendered
/// as declared (missing sub-fields are empty strings, never composed).
pub(crate) fn source_claim(row: SourceRow) -> Option<ProvenanceClaim> {
    let SourceRow {
        id,
        title,
        url,
        retrieved,
        content_hash,
        license,
        access,
        use_,
    } = row;
    let id = id?;
    if id.is_empty() {
        return None;
    }
    Some(ProvenanceClaim {
        id,
        title: title.unwrap_or_default(),
        url: url.unwrap_or_default(),
        license: license
            .as_ref()
            .and_then(|l| l.spdx.clone())
            .unwrap_or_default(),
        access: access
            .as_ref()
            .and_then(|a| a.mode.clone())
            .unwrap_or_default(),
        license_text_url: license
            .as_ref()
            .and_then(|l| l.text_url.clone())
            .unwrap_or_default(),
        attribution_text: use_
            .as_ref()
            .and_then(|u| u.attribution_text.clone())
            .unwrap_or_default(),
        retrieved: retrieved.unwrap_or_default(),
        content_hash: content_hash.unwrap_or_default(),
        access_notes: access
            .as_ref()
            .and_then(|a| a.notes.clone())
            .unwrap_or_default(),
        use_notes: use_
            .as_ref()
            .and_then(|u| u.notes.clone())
            .unwrap_or_default(),
        attribution_required: use_
            .as_ref()
            .and_then(|u| u.attribution_required)
            .unwrap_or(true),
        redistribution_allowed: use_
            .as_ref()
            .and_then(|u| u.redistribution_allowed)
            .unwrap_or(false),
    })
}
