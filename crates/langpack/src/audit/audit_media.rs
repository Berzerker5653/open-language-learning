//! Media integrity audit (ADR-0016, docs/10). Carved from `audit.rs` as a
//! pure move (REFACTOR-PACK-VALIDATE-001, review §4); the lemmas-sidecar
//! test moves with its section.

use crate::diagnose::{Diagnostic, Severity};
use crate::pack::Pack;
use serde_json::Value;
use std::collections::{HashMap, HashSet};
use std::fs;

impl Pack {
    /// Media integrity (ADR-0016, docs/10 security boundary "validate hashes
    /// before install"): every `media/manifest.jsonl` row must describe the
    /// bytes that are actually present. The manifest is a shipped pack's only
    /// provenance statement about its audio, so a drifted hash or a vanished
    /// asset would leave the app labelling audio from file presence — exactly
    /// what the manifest exists to prevent.
    ///
    /// A row whose declared `file` fails the safe component walk
    /// (`lts_security::paths::media_rel`) is the error `media_path_unsafe`
    /// and is never touched on disk — the declared path is itself
    /// untrusted input (sweep-pack-trust: a raw join made this audit a
    /// read oracle for any readable file).
    ///
    /// Posture is decided first, per pack: **unbuilt** (no declared asset
    /// present at all — a source checkout, where the `.wav` bytes are gitignored
    /// and regenerated) yields one aggregated `media_unbuilt` diagnostic instead
    /// of one per asset; **partially built** is an error in every mode, because a
    /// manifest that describes some but not all of the audio describes the pack
    /// falsely. `require_present` only decides the severity of the unbuilt case:
    /// install and build refuse it, scaffold reports it as info. A present asset
    /// whose bytes disagree with the manifest is an error in every mode.
    ///
    /// The manifest is also tied to the pack's own content items (K-65): when
    /// an item declares a speakable reading, its `model-output` audio row must
    /// record exactly that reading as `text` — audio has to be synthesized
    /// FROM the declared reading, never from the written form or a romaji
    /// transliteration. A row whose text is not the declared reading is the
    /// error `media_text_not_declared_reading` in every mode, because the
    /// manifest would otherwise promise the listener pronunciation the pack
    /// has no evidence for. Items that declare no reading at all are counted
    /// in an aggregated `media_item_without_reading` info: their audio can
    /// only be the written form, and authoring readings is human work.
    ///
    /// Coverage (K-90, ADR-0024): once the media directory is built, every
    /// addressable content item needs a row — with runtime synthesis removed
    /// from the app a missing row is permanent silence, so a built/partially
    /// built manifest that fails to cover an item is the aggregated error
    /// `media_asset_missing` in every mode, and a pack with addressable items
    /// but no media manifest at all is `media_manifest_absent` (an error in
    /// install mode, info in a source checkout).
    pub fn audit_media(&self, require_present: bool) -> Vec<Diagnostic> {
        let mut diags: Vec<Diagnostic> = Vec::new();
        let rows: Vec<&crate::pack::Instance> = self
            .instances
            .iter()
            .filter(|i| i.schema == "media-asset")
            .collect();
        // Content items the desktop resolver can address for audio — the SAME
        // enumeration scripts/generate-pack-audio.py targets() bakes (every
        // sentence, every contrast item as `{contrast-id}-{index}`, every
        // lexicon entry). Keep the two in lockstep: a divergence means the
        // coverage guard below stops matching what learners can actually play.
        // Speakable readings are script-tagged (`reading` fields; lexicon
        // `readings[]` entries with `script`); `transliteration_system`
        // entries are romanization scaffolds, never TTS input.
        let mut spoken: HashMap<String, Vec<String>> = HashMap::new();
        for inst in &self.instances {
            match inst.schema {
                "sentence" => {
                    if let Some(id) = inst.value.get("id").and_then(Value::as_str) {
                        let reading = inst.value.get("reading").and_then(Value::as_str);
                        spoken.insert(
                            id.to_string(),
                            reading.map(str::to_string).into_iter().collect(),
                        );
                    }
                }
                "phonology-contrast" => {
                    if let Some(cid) = inst.value.get("id").and_then(Value::as_str) {
                        if let Some(items) = inst.value.get("items").and_then(Value::as_array) {
                            for (i, item) in items.iter().enumerate() {
                                let reading = item.get("reading").and_then(Value::as_str);
                                spoken.insert(
                                    format!("{cid}-{i}"),
                                    reading.map(str::to_string).into_iter().collect(),
                                );
                            }
                        }
                    }
                }
                "lexicon-entry" => {
                    if let Some(id) = inst.value.get("id").and_then(Value::as_str) {
                        let readings: Vec<String> = inst
                            .value
                            .get("readings")
                            .and_then(Value::as_array)
                            .map(|a| {
                                a.iter()
                                    .filter(|r| r.get("script").is_some())
                                    .filter_map(|r| r.get("text").and_then(Value::as_str))
                                    .map(str::to_string)
                                    .collect()
                            })
                            .unwrap_or_default();
                        spoken.insert(id.to_string(), readings);
                    }
                }
                _ => {}
            }
        }
        if rows.is_empty() {
            if !spoken.is_empty() {
                diags.push(Diagnostic::new(
                    "media/manifest.jsonl",
                    String::new(),
                    "media_manifest_absent",
                    format!(
                        "the pack declares {} audio-addressable item(s) (sentences, contrast \
                         items, lexicon entries) but has no media/manifest.jsonl: nothing \
                         synthesizes at read time anymore (ADR-0024), so every listening \
                         feature on this pack would be silent; bake audio with \
                         scripts/generate-pack-audio.py (ADR-0016, ADR-0023)",
                        spoken.len()
                    ),
                    if require_present {
                        Severity::Error
                    } else {
                        Severity::Info
                    },
                ));
            }
            return diags;
        }
        let mut listed: HashSet<String> = HashSet::new();
        // Decide the posture before reporting anything: an unbuilt checkout is
        // expected, a half-built media directory is not.
        let mut planned: Vec<(&crate::pack::Instance, String)> = Vec::new();
        for row in &rows {
            let rel = match row.value.get("file").and_then(Value::as_str) {
                Some(rel) if !rel.is_empty() => rel.to_string(),
                _ => {
                    diags.push(Diagnostic::new(
                        &row.file,
                        row.pointer.clone(),
                        "media_row_unusable",
                        "media manifest row declares no file path",
                        Severity::Error,
                    ));
                    continue;
                }
            };
            // Declared paths are pack data: validate the component walk
            // BEFORE any filesystem access on the value. A raw join of a
            // `media/../..` row turned this audit into a read oracle that
            // disclosed the size and SHA-256 of any readable file.
            if lts_security::paths::media_rel(&rel).is_none() {
                diags.push(Diagnostic::new(
                    &row.file,
                    format!("{}/file", row.pointer),
                    "media_path_unsafe",
                    format!(
                        "{rel:?} is not a safe path strictly under media/; the audit will \
                         not touch the filesystem for a declared path that can leave the \
                         pack root"
                    ),
                    Severity::Error,
                ));
                continue;
            }
            if !listed.insert(rel.clone()) {
                diags.push(Diagnostic::new(
                    &row.file,
                    row.pointer.clone(),
                    "media_duplicate",
                    format!("{rel} is declared by more than one media manifest row"),
                    Severity::Error,
                ));
                continue;
            }
            planned.push((row, rel));
        }
        let present = planned
            .iter()
            .filter(|(_, rel)| self.root().join(rel).is_file())
            .count();
        let unbuilt = present == 0;
        if unbuilt {
            diags.push(Diagnostic::new(
                "media/manifest.jsonl",
                String::new(),
                "media_unbuilt",
                format!(
                    "the media manifest declares {} asset(s) and none of them are present; {}",
                    planned.len(),
                    if require_present {
                        "install and build must not proceed on audio this pack never built \
                         (run scripts/generate-pack-audio.py first, ADR-0016)"
                    } else {
                        "expected in a source checkout: the .wav bytes are gitignored and \
                         regenerated before install-mode gates and build (ADR-0016)"
                    }
                ),
                if require_present {
                    Severity::Error
                } else {
                    Severity::Info
                },
            ));
        }
        // Coverage (K-90/ADR-0024): with runtime synthesis deleted from the
        // app, a missing manifest row is no longer papered over at read time —
        // it is permanent silence. A built or partially built media directory
        // must cover EVERY addressable content item; the unbuilt posture above
        // already speaks for a checkout where nothing is generated yet.
        if !unbuilt {
            let covered: HashSet<String> = rows
                .iter()
                .filter_map(|r| r.value.get("id").and_then(Value::as_str))
                .map(str::to_string)
                .collect();
            let mut missing: Vec<&String> =
                spoken.keys().filter(|id| !covered.contains(*id)).collect();
            missing.sort();
            if !missing.is_empty() {
                let shown = missing
                    .iter()
                    .take(8)
                    .map(|s: &&String| s.as_str())
                    .collect::<Vec<_>>()
                    .join(", ");
                diags.push(Diagnostic::new(
                    "media/manifest.jsonl",
                    String::new(),
                    "media_asset_missing",
                    format!(
                        "{} audio-addressable item(s) have no media manifest row, so the app \
                         has no audio to play for them and nothing synthesizes at read time \
                         (ADR-0024): {shown}{}; regenerate with scripts/generate-pack-audio.py",
                        missing.len(),
                        if missing.len() > 8 {
                            " (first 8 shown)"
                        } else {
                            ""
                        }
                    ),
                    Severity::Error,
                ));
            }
        }
        for (row, rel) in planned {
            let path = self.root().join(&rel);
            let bytes = match fs::read(&path) {
                Ok(bytes) => bytes,
                Err(_) => {
                    if unbuilt {
                        continue;
                    }
                    diags.push(Diagnostic::new(
                        &row.file,
                        format!("{}/file", row.pointer),
                        "media_missing",
                        format!(
                            "{rel} is declared by the media manifest and absent while other \
                             declared assets are present: the media build is partial, so the \
                             manifest does not describe this pack (regenerate with \
                             scripts/generate-pack-audio.py, ADR-0016)"
                        ),
                        Severity::Error,
                    ));
                    continue;
                }
            };
            if let Some(declared) = row.value.get("bytes").and_then(Value::as_u64) {
                if declared != bytes.len() as u64 {
                    diags.push(Diagnostic::new(
                        &row.file,
                        format!("{}/bytes", row.pointer),
                        "media_size_mismatch",
                        format!(
                            "{rel} is {} bytes on disk, manifest declares {declared}",
                            bytes.len()
                        ),
                        Severity::Error,
                    ));
                }
            }
            if let Some(declared) = row.value.get("sha256").and_then(Value::as_str) {
                let got = lts_security::digests::hex_sha256(&bytes);
                if !got.eq_ignore_ascii_case(declared) {
                    diags.push(Diagnostic::new(
                        &row.file,
                        format!("{}/sha256", row.pointer),
                        "media_hash_mismatch",
                        format!(
                            "{rel} hashes to {got}, the media manifest declares {declared}; \
                             the shipped bytes are not the audited bytes"
                        ),
                        Severity::Error,
                    ));
                }
            }
        }
        if let Ok(entries) = fs::read_dir(self.root().join("media")) {
            for entry in entries.flatten() {
                let name = entry.file_name().to_string_lossy().into_owned();
                // `manifest.jsonl` carries provenance, `words.jsonl` is a
                // word-timing overlay (WORD-TIMING-001), `labels.jsonl` is a
                // grammar-label overlay (GRAMMAR-LABELS-001), `lemmas.jsonl`
                // is a lemmatizer overlay (READER-FLOW-001, built by
                // scripts/build-morphology-table.py), and `narrator.json`
                // declares the pack's single narrator for sentence audio
                // (VOICE-CONSISTENCY-001, read only by the bake tool): all
                // are declared data under media/, not audio assets needing
                // a manifest row.
                if name == "manifest.jsonl"
                    || name == "words.jsonl"
                    || name == "labels.jsonl"
                    || name == "lemmas.jsonl"
                    || name == "narrator.json"
                {
                    continue;
                }
                let rel = format!("media/{name}");
                if !listed.contains(&rel) {
                    diags.push(Diagnostic::new(
                        "media/manifest.jsonl",
                        "",
                        "media_unlisted",
                        format!(
                            "{rel} exists in the pack but no manifest row declares it, so its \
                             provenance would have to be inferred from file presence (ADR-0016)"
                        ),
                        Severity::Warning,
                    ));
                }
            }
        }
        // Audio↔reading tie (K-65): the learner heard the greeting as
        // "konichi ha" because the generator fed the engine an input form the
        // pinned Kokoro cannot speak as Japanese (romaji input is spelled out
        // letter by letter — measured 2026-10-08, see
        // docs/provenance/ja-jp-greeting-audio-k65.md). The rule that keeps
        // that from shipping: if the item declares a speakable reading, the
        // synthesized row's recorded `text` must be that reading.
        // Speakable readings are script-tagged (`reading` fields; lexicon
        // `readings[]` entries with `script`); `transliteration_system`
        // entries are romanization scaffolds, never TTS input.
        let mut without_reading: Vec<String> = Vec::new();
        for row in &rows {
            if row.value.get("provenance").and_then(Value::as_str) != Some("model-output") {
                continue;
            }
            let Some(id) = row.value.get("id").and_then(Value::as_str) else {
                continue;
            };
            let readings = match spoken.get(id) {
                Some(r) if r.is_empty() => {
                    without_reading.push(id.to_string());
                    continue;
                }
                Some(r) => r,
                None => continue, // row ids with no content item cannot be judged
            };
            let fed = row.value.get("text").and_then(Value::as_str);
            if !fed.is_some_and(|t| readings.iter().any(|r| r == t)) {
                diags.push(Diagnostic::new(
                    &row.file,
                    format!("{}/text", row.pointer),
                    "media_text_not_declared_reading",
                    format!(
                        "{id} ships synthesized audio whose recorded text is {fed:?}, but the \
                         item declares reading(s) {readings:?}: the generator must feed the \
                         declared reading and the manifest must record exactly what was fed \
                         (regenerate with scripts/generate-pack-audio.py, K-65)"
                    ),
                    Severity::Error,
                ));
            }
        }
        if !without_reading.is_empty() {
            let shown = without_reading
                .iter()
                .take(8)
                .cloned()
                .collect::<Vec<_>>()
                .join(", ");
            diags.push(Diagnostic::new(
                "media/manifest.jsonl",
                String::new(),
                "media_item_without_reading",
                format!(
                    "{} model-output asset(s) belong to items that declare no reading, so their \
                     audio can only be the written form and cannot be checked against a declared \
                     reading: {shown}{}; authoring readings is human linguistic work and stays a \
                     review-pending record (K-65)",
                    without_reading.len(),
                    if without_reading.len() > 8 {
                        " (first 8 shown)"
                    } else {
                        ""
                    }
                ),
                Severity::Info,
            ));
        }
        diags
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::pack::Mode;
    use std::path::PathBuf;

    /// READER-FLOW-001: `media/lemmas.jsonl` — the lemmatizer sidecar built
    /// by scripts/build-morphology-table.py — is declared data under media/,
    /// not an unlisted asset (same whitelist as words.jsonl/labels.jsonl;
    /// mirrors the labels.jsonl check in tests/grammar_labels.rs).
    #[test]
    fn lemmas_sidecar_needs_no_manifest_row() {
        fn copy_dir(from: &std::path::Path, to: &std::path::Path) {
            fs::create_dir_all(to).expect("create dir");
            for entry in fs::read_dir(from).expect("read dir").flatten() {
                let dest = to.join(entry.file_name());
                if entry.file_type().map(|t| t.is_dir()).unwrap_or(false) {
                    copy_dir(&entry.path(), &dest);
                } else {
                    fs::copy(entry.path(), &dest).expect("copy file");
                }
            }
        }
        let tmp = tempfile::tempdir().unwrap();
        let fixture = PathBuf::from(env!("CARGO_MANIFEST_DIR"))
            .join("../../tests/fixtures/packs/valid-minimal");
        copy_dir(&fixture, tmp.path());
        fs::write(
            tmp.path().join("media/lemmas.jsonl"),
            "{\"surface\":\"хлеба\",\"lemma\":\"хлеб\",\"tag\":\"NOUN,inan,masc sing,gent\"}\n",
        )
        .expect("write sidecar");
        let pack = Pack::load_dir(tmp.path()).expect("load pack");
        let diags = pack.validate(Mode::Scaffold, None);
        assert!(
            !diags
                .iter()
                .any(|d| d.code == "media_unlisted" && d.file.contains("lemmas")),
            "lemmas.jsonl needs no manifest row: {diags:?}"
        );
    }
}
