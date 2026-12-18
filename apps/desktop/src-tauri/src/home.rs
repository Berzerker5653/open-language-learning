//! The UX-002 home surface carved out of lib.rs (SPLIT-RUST-LIBRS-001
//! slice C): lexicon entry preparation, display settings, and the
//! capability progress helpers that share the section's banner range.
//! Pure move - only the 'pub(crate)' visibility the module boundary
//! requires was added (structs already had it; functions and the
//! DisplaySettings struct gained it). lib.rs keeps `mod home;` + a
//! pub(crate) re-export so every bare reference and the tests-mod
//! `use super::*` resolve unchanged.

use crate::{data_dir, orth_confusable_pair, packcache, packrows, packs, parse_dimension};
use serde::Serialize;
use std::path::{Path, PathBuf};

// ---------------------------------------------------------------------------
// UX-002: home, time-budget practice, capability progress
// ---------------------------------------------------------------------------

/// The versioned mastery policy is compiled in: the app behaves
/// identically offline and the policy version is pinned per release
/// (docs/03); persisted evidence re-derives deterministically.
pub(crate) const POLICY_YAML: &str =
    include_str!("../../../../docs/assessment/MASTERY_POLICY.yaml");

/// Confidence below which a seen item counts as a weak skill for
/// practice selection (docs/01 §Session design).
pub(crate) const WEAK_CONFIDENCE: f32 = 0.5;

/// Goal modality labels (pack schema) map onto exercised dimensions.
pub(crate) fn parse_goal_modality(s: &str) -> Option<lts_domain::ActivityModality> {
    use lts_domain::ActivityModality as M;
    Some(match s {
        "listening" => M::ComprehensionListening,
        "reading" => M::ComprehensionReading,
        "speaking" => M::ProductionSpeaking,
        "writing" => M::ProductionWriting,
        "interaction" => M::Interaction,
        _ => return None,
    })
}

/// Scheduler row item-id convention: "<content-id>#<dimension-kebab>".
pub(crate) fn split_item_id(id: &str) -> Option<(String, lts_domain::ActivityModality)> {
    let (content, dim) = id.split_once('#')?;
    Some((content.to_string(), parse_dimension(dim)?))
}

/// A lexicon entry reduced to what the UI and the practice runner need.
#[derive(serde::Serialize, Clone)]
pub(crate) struct LexEntry {
    pub(crate) id: String,
    pub(crate) surface: String,
    pub(crate) reading: Option<String>,
    pub(crate) romaji: Option<String>,
    pub(crate) gloss: String,
    /// K-42: review posture from the pack record (`status`), shown
    /// wherever content is presented; never affects grading/scheduling.
    pub(crate) status: String,
    /// K-44: first-class phrase records (`kind: "phrase"`) carry slot
    /// info: the fixed frame plus the variable parts a learner can
    /// swap. Data-driven — packs declare slots; the engine never
    /// parses the language itself.
    pub(crate) kind: String,
    pub(crate) slots: Vec<PhraseSlot>,
    /// JA-FUNCTION-WORD-LOOKUP-001: the pack's declared part-of-speech
    /// label, used only for the closed-class tie-break in span lookup
    /// (never for grading or scheduling).
    pub(crate) pos: Option<String>,
    /// Every non-transliteration (script-tagged) reading the pack
    /// declares. Span resolution matches a sentence's declared reading
    /// against ANY of these, so a reading annotation that writes the
    /// topic particle in its orthographic form (は for the word read
    /// わ) still resolves to the particle entry.
    pub(crate) readings: Vec<String>,
    /// IN-APP-IME-001 phase 2: every declared form of the entry that is
    /// NOT the primary surface and differs from it (a kanji form beside
    /// a kana surface, a variant spelling). Pure pack data — the IME
    /// candidate list is assembled from these, never from a baked-in
    /// word table in the engine.
    pub(crate) alt_forms: Vec<String>,
    /// EXPLAIN-PACK-001 / PACK-SPEC-EXPLAIN-001: the pack's authored
    /// explanation for this entry, when it carries one. Additive and
    /// optional — the serialized shape is unchanged when absent.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub(crate) explanation: Option<String>,
}

/// K-44: one variable part of a phrase, as declared by the pack.
#[derive(serde::Serialize, Clone)]
pub(crate) struct PhraseSlot {
    /// Exact substring of the surface form this slot occupies.
    pub(crate) text: String,
    /// What may replace it (pack-declared alternatives; may be empty
    /// when the pack only marks the slot).
    pub(crate) alternatives: Vec<String>,
    /// Optional human label ("the verb", "the time of day").
    pub(crate) label: Option<String>,
}

/// Read every `lexicon/*.jsonl` of an installed pack, sorted for
/// determinism. The pack format allows multiple lexicon files
/// (`langpack` layout accepts any `lexicon/*.jsonl`); reading only
/// `entries.jsonl` would hide entries the scheduler still plans.
pub(crate) fn lexicon_texts(
    data: &Path,
    pack_id: &str,
    version: &str,
) -> Result<Vec<String>, String> {
    jsonl_dir_texts(data, pack_id, version, "lexicon")
}

/// Read every `*.jsonl` under an installed pack directory, in
/// file-name order. The pack format allows any directory to shard
/// across multiple files (docs/PACK_AUTHORING_CONTRACT chunking);
/// readers must see them all, not just `entries.jsonl`.
pub(crate) fn jsonl_dir_texts(
    data: &Path,
    pack_id: &str,
    version: &str,
    dir: &str,
) -> Result<Vec<String>, String> {
    let dir = data.join("packs").join(pack_id).join(version).join(dir);
    let label = dir.display().to_string();
    let mut files: Vec<PathBuf> = std::fs::read_dir(&dir)
        .map_err(|_| format!("pack {label} not found"))?
        .filter_map(|e| e.ok().map(|e| e.path()))
        .filter(|p| p.extension().and_then(|x| x.to_str()) == Some("jsonl"))
        .collect();
    files.sort();
    if files.is_empty() {
        return Err(format!("pack {label} not found"));
    }
    files
        .iter()
        .map(|p| std::fs::read_to_string(p).map_err(|_| format!("pack {label} not found")))
        .collect()
}

// Pack-declared readings are ranked by `packrows::pick_reading` (the one
// home of that rule since REFACTOR-RUST-INFRA-001 S2); the lexicon,
// writing-task, and dictation readers all call it there.

/// K-63-follow: the lexicon of an installed pack lives in an immutable version
/// directory, so parsing it is shared for the life of the process — the same
/// invariant `packcache` uses. Measured on the reference machine: reading and
/// parsing the 3,920 reference rows costs ~250 ms, and `home_state` was paying
/// it on every Home visit purely to attach display names that cannot change
/// under a running app.
pub(crate) static LEXICON_CACHE: std::sync::LazyLock<
    std::sync::Mutex<std::collections::HashMap<PathBuf, std::sync::Arc<Vec<LexEntry>>>>,
> = std::sync::LazyLock::new(|| std::sync::Mutex::new(Default::default()));

/// Parse an installed pack's lexicon into display/practice entries.
/// Malformed lines are skipped; ids are validated as content ids so
/// they can never become path components.
pub(crate) fn lexicon_entries(
    data: &Path,
    pack_id: &str,
    version: &str,
) -> Result<Vec<LexEntry>, String> {
    Ok(lexicon_index(data, pack_id, version)?.as_ref().clone())
}

/// The shared parse for one pack version, keyed by its version root. Load
/// failures are never cached: a half-installed pack is something a later call
/// can still see repaired, and a cached empty answer would hide that.
pub(crate) fn lexicon_index(
    data: &Path,
    pack_id: &str,
    version: &str,
) -> Result<std::sync::Arc<Vec<LexEntry>>, String> {
    let root = data.join("packs").join(pack_id).join(version);
    // Poison tolerance as in `packcache`: a panic in one parse must not take
    // every later lexicon read down with it.
    packcache::cached(&LEXICON_CACHE, &root, || {
        Ok(std::sync::Arc::new(parse_lexicon_entries(
            data, pack_id, version,
        )?))
    })
}

/// One read of `lexicon/*.jsonl`, in file-name order. Malformed lines are
/// skipped by the shared lenient reader (`packrows::read_jsonl`); ids are
/// validated as content ids so they can never become path components.
pub(crate) fn parse_lexicon_entries(
    data: &Path,
    pack_id: &str,
    version: &str,
) -> Result<Vec<LexEntry>, String> {
    let text = lexicon_texts(data, pack_id, version)?.join("\n");
    Ok(packrows::read_jsonl::<packrows::LexRow>(&text)
        .into_iter()
        .filter_map(packrows::lex_entry)
        .collect())
}

/// An orthography unit reduced to what the script-instruction runner
/// needs. Packs for any writing system can supply these; the engine
/// never interprets `script` beyond Unicode-script detection for the
/// kana-literacy roll-up (language neutrality, docs/00).
#[derive(Clone)]
pub(crate) struct OrthEntry {
    pub(crate) id: String,
    pub(crate) symbol: String,
    pub(crate) reading: String,
    pub(crate) status: String,
    /// K-66: the pack's own instruction sequence for this symbol
    /// (`orthography/*.jsonl` `teaching_order`). None when the pack
    /// does not sequence it; the pack's order, never an app-side one.
    pub(crate) teaching_order: Option<i64>,
    /// LETTER-UNIT-MODEL-001: a letter entity is { form, name, sound } —
    /// one grapheme, one sound, with a spoken name. `sound` defaults to
    /// the reading when the pack does not separate the two; the drill
    /// dimensions key on sound↔symbol, never on letter-property metadata.
    pub(crate) sound: String,
    /// The pack's script id for this row (`script`), used to resolve the
    /// script's `case` declaration (bicameral | unicameral).
    pub(crate) script: String,
    /// Rule 4: glyphs (typically Latin lookalikes) this letter will be
    /// confused with; drives confusable-pair drills and sequencing.
    pub(crate) confusable_with: Vec<String>,
    /// ORTHO-LETTER-UNITS-001: the letter's written forms (e.g. ["А", "а"])
    /// in the pack's display order. One entity per letter, forms as
    /// attributes — a per-case row (-upper/-lower) is a schema-level
    /// authoring bug, not a letter. Empty = single-form letter.
    pub(crate) forms: Vec<String>,
    /// ENCOUNTER-BEFORE-TEST-001: the pack's own teaching copy for this
    /// symbol ("False friend: looks like your В…" / "Friendly letter:…").
    /// Text-only: shown in the lesson encounter panel, never audio-consumed.
    pub(crate) mnemonic: Option<String>,
    /// EXPLAIN-PACK-001 / PACK-SPEC-EXPLAIN-001: authored explanation,
    /// sibling of `mnemonic` (empty counts as absent).
    pub(crate) explanation: Option<String>,
}

/// Parse an installed pack's `orthography/*.jsonl` units. A pack
/// without orthography instruction is not an error: empty list.
pub(crate) fn orth_entries(
    data: &Path,
    pack_id: &str,
    version: &str,
) -> Result<std::sync::Arc<Vec<OrthEntry>>, String> {
    let dir = data
        .join("packs")
        .join(pack_id)
        .join(version)
        .join("orthography");
    let mut out = Vec::new();
    let Ok(rd) = std::fs::read_dir(&dir) else {
        return Ok(std::sync::Arc::new(out));
    };
    let mut files: Vec<_> = rd
        .filter_map(|e| e.ok())
        .map(|e| e.path())
        .filter(|p| p.extension().and_then(|x| x.to_str()) == Some("jsonl"))
        .collect();
    files.sort();
    for path in files {
        let Ok(text) = std::fs::read_to_string(&path) else {
            continue;
        };
        out.extend(
            packrows::read_jsonl::<packrows::OrthRow>(&text)
                .into_iter()
                .filter_map(packrows::orth_entry),
        );
    }
    Ok(std::sync::Arc::new(out))
}

/// LETTER-UNIT-MODEL-001 (design authority
/// state/notes/LETTER-TEACHING-DESIGN-001.md rule 1/5): does this pack's
/// script HAVE an uppercase/lowercase dimension at all? Declared in
/// `language/orthography.yaml` per script; an undeclared or unmatched
/// script is `unicameral` — the safe default, because most of the
/// world's scripts have no case, and a wrong guess in that direction
/// can only ever REMOVE a drill dimension, never invent one.
pub(crate) fn orth_script_case(data: &Path, pack_id: &str, version: &str, script_id: &str) -> bool {
    let path = data
        .join("packs")
        .join(pack_id)
        .join(version)
        .join("language")
        .join("orthography.yaml");
    let Ok(text) = std::fs::read_to_string(&path) else {
        return false;
    };
    let Ok(doc) = serde_yaml::from_str::<serde_yaml::Value>(&text) else {
        return false;
    };
    doc.get("scripts")
        .and_then(|s| s.as_sequence())
        .and_then(|seq| {
            seq.iter().find_map(|e| {
                let id = e.get("id")?.as_str()?;
                (id == script_id && e.get("case")?.as_str()? == "bicameral").then_some(true)
            })
        })
        .unwrap_or(false)
}

/// LETTER-UNIT-MODEL-001 rule 2/6: the case/property vocabulary that may
/// NEVER appear in generated drill copy or scheduler state — for ANY
/// script, bicameral included (case is a form attribute shown jointly,
/// never a discrimination dimension). The pack audit
/// (tools/audit_learner_copy.py) stops this at pack validation; this
/// guard makes it structurally impossible for a task to be built even
/// from a pack that slipped through.
pub(crate) fn case_vocabulary_leak(s: &str) -> bool {
    let lowered = s.to_lowercase();
    [
        "uppercase",
        "lowercase",
        "letter name",
        "case pair",
        "requested case",
        "appearance",
    ]
    .iter()
    .any(|w| lowered.contains(w))
        || s.contains("h: ")
        || s.chars().last().is_some_and(|c| c == ':')
}

/// LETTER-UNIT-MODEL-001 rule 4: letters the learner will confuse with
/// Latin looks (В/Н/Р/С/У…) must never be introduced back-to-back.
/// Given the pack's teaching sequence, returns the ids of letters that
/// violate the stagger: any confusable letter closer than `min_gap`
/// teaching positions to another confusable letter. A pack with no
/// declared confusables passes vacuously.
pub(crate) fn orth_confusable_stagger_violations(
    entries: &[&OrthEntry],
    min_gap: i64,
) -> Vec<(String, String)> {
    let mut confusables: Vec<(i64, &OrthEntry)> = entries
        .iter()
        .copied()
        .filter(|e| !e.confusable_with.is_empty())
        .filter_map(|e| e.teaching_order.map(|o| (o, e)))
        .collect();
    confusables.sort_by_key(|(o, _)| *o);
    let mut violations = Vec::new();
    for (i, (order, a)) in confusables.iter().enumerate() {
        for (other_order, b) in confusables.iter().skip(i + 1) {
            if other_order - order < min_gap && orth_confusable_pair(a, b) {
                violations.push((a.id.clone(), b.id.clone()));
            }
        }
    }
    violations
}

/// K-16: a character-instruction item reduced to what the kanji drill
/// needs (Heisig/WaniKani-style). Packs declare the decomposition and
/// prompts; the engine drills meaning/reading recognition and never
/// interprets the language itself (language neutrality, docs/00).
pub(crate) struct KanjiEntry {
    pub(crate) id: String,
    pub(crate) character: String,
    pub(crate) meanings: Vec<String>,
    pub(crate) readings: Vec<String>,
    pub(crate) radicals: Vec<String>,
    pub(crate) mnemonic: Option<String>,
    /// EXPLAIN-PACK-001 / PACK-SPEC-EXPLAIN-001: authored explanation,
    /// sibling of `mnemonic` (empty counts as absent).
    pub(crate) explanation: Option<String>,
    pub(crate) status: String,
}

/// Parse an installed pack's `kanji/entries.jsonl`. A pack without
/// character instruction is not an error: empty list.
pub(crate) fn kanji_entries(
    data: &Path,
    pack_id: &str,
    version: &str,
) -> Result<std::sync::Arc<Vec<KanjiEntry>>, String> {
    let text = match jsonl_dir_texts(data, pack_id, version, "kanji") {
        Ok(texts) => texts.join("\n"),
        // A pack without character instruction is not an error.
        Err(_) => return Ok(std::sync::Arc::new(Vec::new())),
    };
    Ok(std::sync::Arc::new(
        packrows::read_jsonl::<packrows::KanjiRow>(&text)
            .into_iter()
            .filter_map(packrows::kanji_entry)
            .collect(),
    ))
}

/// A phonological contrast reduced to what the discrimination runner
/// needs (K-10). Packs declare the contrast set; the engine plays one
/// member and offers all members as choices. It never interprets the
/// phonology itself (language neutrality, docs/00).
#[derive(Clone)]
pub(crate) struct ContrastEntry {
    pub(crate) id: String,
    pub(crate) description: String,
    /// The phonological feature the pack declares this contrast drills
    /// (e.g. `ru.phon.obstruent-voicing`); empty when the pack omits it.
    /// Instruction and analysis dispatch read this instead of the engine
    /// assuming a language.
    pub(crate) feature_id: String,
    pub(crate) items: Vec<ContrastItem>,
    /// Optional production-scoring target declared by the pack (language-
    /// neutral number; the engine never infers phonology).
    pub(crate) production: Option<ContrastProduction>,
    pub(crate) status: String,
}

#[derive(Clone)]
pub(crate) struct ContrastItem {
    pub(crate) text: String,
}

#[derive(Clone)]
pub(crate) struct ContrastProduction {
    pub(crate) measure: String,
    pub(crate) expected_ratio: f64,
    pub(crate) tolerance_low: f64,
    pub(crate) tolerance_high: f64,
}

/// Parse an installed pack's `phonology/contrasts.jsonl`. A pack
/// without perceptual training is not an error: empty list.
pub(crate) fn contrast_entries(
    data: &Path,
    pack_id: &str,
    version: &str,
) -> Result<std::sync::Arc<Vec<ContrastEntry>>, String> {
    let text = match jsonl_dir_texts(data, pack_id, version, "phonology") {
        Ok(texts) => texts.join("\n"),
        // A pack without perceptual training is not an error.
        Err(_) => return Ok(std::sync::Arc::new(Vec::new())),
    };
    Ok(std::sync::Arc::new(
        packrows::read_jsonl::<packrows::ContrastRow>(&text)
            .into_iter()
            .filter_map(packrows::contrast_entry)
            .collect(),
    ))
}

/// K-41: true when any reading in the pack carries a U+0301 combining
/// stress mark. Data-driven: no language literals — any pack whose
/// readings use combining stress gets stress-aware rendering.
pub(crate) fn pack_has_stress_marks(data: &Path, pack_id: &str, version: &str) -> bool {
    lexicon_texts(data, pack_id, version)
        .map(|texts| texts.iter().any(|t| t.contains('\u{0301}')))
        .unwrap_or(false)
}

/// K-41: per-profile display settings. `stress-mode`: "auto" (default,
/// highlight when the pack's data carries stress marks) | "on" | "off".
/// Display-only; never touches grading or scheduling.
#[derive(Serialize)]
pub(crate) struct DisplaySettings {
    pub(crate) stress_mode: String,
    pub(crate) pack_has_stress: bool,
    /// GRAMMAR-LABELS-001: global show/hide for the interlinear grammar
    /// labels. ON by default (the card's acceptance: labels by default, a
    /// toggle to hide). Display-only, exactly like `stress_mode` — grading
    /// and scheduling never consult it.
    pub(crate) grammar_labels: bool,
}

#[tauri::command]
pub(crate) fn display_settings(profile_id: String) -> Result<DisplaySettings, String> {
    display_settings_at(&data_dir(), &profile_id)
}

pub(crate) fn display_settings_at(
    data: &Path,
    profile_id: &str,
) -> Result<DisplaySettings, String> {
    let store = lts_storage::Store::open(data.join("profiles.db")).map_err(|e| e.to_string())?;
    let stress_mode = store
        .get_setting(profile_id, "stress-mode")
        .ok()
        .flatten()
        .and_then(|v| v.as_str().map(String::from))
        .filter(|s| s == "on" || s == "off")
        .unwrap_or_else(|| "auto".to_string());
    let active = packs::active_pack(data, profile_id)?;
    let packs_root = data.join("packs");
    let pack_has_stress = active
        .first()
        .and_then(|p| lts_langpack::archive::current_version(p, &packs_root).map(|v| (p, v)))
        .map(|(p, v)| pack_has_stress_marks(data, p, &v))
        .unwrap_or(false);
    Ok(DisplaySettings {
        stress_mode,
        pack_has_stress,
        // GRAMMAR-LABELS-001: unset means ON — labels are shown by default
        // and the toggle hides them. A non-bool stored value falls back to
        // the default, same posture as an invalid stress-mode.
        grammar_labels: store
            .get_setting(profile_id, "grammar-labels")
            .ok()
            .flatten()
            .and_then(|v| v.as_bool())
            .unwrap_or(true),
    })
}

#[tauri::command]
pub(crate) fn set_display_settings(
    profile_id: String,
    stress_mode: String,
    grammar_labels: Option<bool>,
) -> Result<DisplaySettings, String> {
    set_display_settings_at(&data_dir(), &profile_id, &stress_mode, grammar_labels)
}

pub(crate) fn set_display_settings_at(
    data: &Path,
    profile_id: &str,
    stress_mode: &str,
    grammar_labels: Option<bool>,
) -> Result<DisplaySettings, String> {
    let mode = match stress_mode {
        "on" | "off" | "auto" => stress_mode,
        _ => return Err("stress-mode must be auto, on, or off".to_string()),
    };
    let store = lts_storage::Store::open(data.join("profiles.db")).map_err(|e| e.to_string())?;
    store
        .set_setting(profile_id, "stress-mode", &serde_json::json!(mode))
        .map_err(|e| e.to_string())?;
    // GRAMMAR-LABELS-001: an omitted `grammar_labels` leaves the stored
    // choice alone, so the existing stress-mode caller stays valid.
    if let Some(on) = grammar_labels {
        store
            .set_setting(profile_id, "grammar-labels", &serde_json::json!(on))
            .map_err(|e| e.to_string())?;
    }
    display_settings_at(data, profile_id)
}
