//! EXPLAIN-PACK-001: the offline pack path, companion to `explain` (the
//! G4 AI path). One contract spans both: the explain writes no state and
//! is never a grade. The pack path reads the installed pack's own authored
//! content and the profile's pack selection, and writes nothing either
//! (pinned by `pack_explain_performs_zero_store_writes` below).

use crate::ctx::PACK_NOT_INSTALLED;
use serde::Serialize;
use std::path::Path;

// ---------------------------------------------------------------------------
// EXPLAIN-PACK-001: the offline pack path. The pack's own authored content
// answers Explain BEFORE any AI provider is consulted: no settings read, no
// consent, no network, and — like the AI path — ZERO store writes. The wire
// shape mirrors `PackExplainContent` in apps/desktop/src/app/explain-wiring.ts;
// every field is nullable because a pack carries what it carries, and the
// frontend composer never invents a missing half.
// ---------------------------------------------------------------------------

/// How the learner's wrong pick matched a sibling pack entry: `"gloss"`,
/// `"surface"`, `"sound"`, or `"reading"`; `None` when the pick merely
/// belongs to the family (a contrast member) or did not match anything.
#[derive(Debug, Serialize)]
pub(crate) struct PackPick {
    pub surface: Option<String>,
    pub gloss: Option<String>,
    pub sound: Option<String>,
    pub matched_as: Option<String>,
}

/// One item's pack-carried content, resolved by [`explain_pack_content_at`].
#[derive(Debug, Serialize)]
pub(crate) struct PackExplainContent {
    /// The pack carries a record for this item id at all.
    pub known: bool,
    /// `"lexicon"` | `"sentence"` | `"orthography"` | `"kanji"` | `"contrast"`.
    pub kind: Option<String>,
    /// The authored `explanation` field (PACK-SPEC-EXPLAIN-001), when present.
    pub explanation: Option<String>,
    pub surface: Option<String>,
    pub gloss: Option<String>,
    pub mnemonic: Option<String>,
    pub sound: Option<String>,
    pub description: Option<String>,
    /// The learner's wrong pick, resolved against the pack's own entries.
    pub picked: Option<PackPick>,
}

/// The resolver's answer for an item the pack does not carry: `known` false
/// is the honest fall-through signal to the AI path, never an error.
fn unknown_item() -> PackExplainContent {
    PackExplainContent {
        known: false,
        kind: None,
        explanation: None,
        surface: None,
        gloss: None,
        mnemonic: None,
        sound: None,
        description: None,
        picked: None,
    }
}

/// EXPLAIN-PACK-001: resolve one item against the ACTIVE pack's own content.
/// Family search order is fixed (lexicon → sentence → orthography → kanji →
/// contrast); the first family carrying the content id answers. A read error
/// propagates honestly — the frontend falls through to the AI path on any
/// error, and `known: false` is the fall-through for content the pack does
/// not carry. ZERO store writes (pinned below).
fn explain_pack_content_at(
    data: &Path,
    profile_id: &str,
    item_id: &str,
    picked: Option<&str>,
) -> Result<PackExplainContent, String> {
    let active = crate::packs::active_pack(data, profile_id)?;
    let Some(pack_id) = active.first() else {
        return Err("no language is set for this profile".to_string());
    };
    let Some(version) = lts_langpack::archive::current_version(pack_id, &data.join("packs")) else {
        return Err(PACK_NOT_INSTALLED.to_string());
    };
    // Runner item ids are "<content-id>#<dimension>"; content ids are
    // validated to never contain '#', so the content id is the prefix. A
    // bare content id passes through untouched.
    let content_id = item_id
        .split_once('#')
        .map_or(item_id, |(content, _)| content);
    let picked = picked.map(str::trim).filter(|p| !p.is_empty());

    if let Some(out) = lexicon_family(data, pack_id, &version, content_id, picked)? {
        return Ok(out);
    }
    if let Some(out) = sentence_family(data, pack_id, &version, content_id, picked)? {
        return Ok(out);
    }
    if let Some(out) = orthography_family(data, pack_id, &version, content_id, picked)? {
        return Ok(out);
    }
    if let Some(out) = kanji_family(data, pack_id, &version, content_id, picked)? {
        return Ok(out);
    }
    if let Some(out) = contrast_family(data, pack_id, &version, content_id, picked)? {
        return Ok(out);
    }
    Ok(unknown_item())
}

/// Pick matching: case-insensitive for ASCII, exact otherwise (Cyrillic,
/// kana, CJK carry no case).
fn pick_eq(needle: &str, hay: &str) -> bool {
    needle.eq_ignore_ascii_case(hay.trim())
}

fn lexicon_family(
    data: &Path,
    pack_id: &str,
    version: &str,
    content_id: &str,
    picked: Option<&str>,
) -> Result<Option<PackExplainContent>, String> {
    let entries = crate::home::lexicon_entries(data, pack_id, version)?;
    let Some(target) = entries.iter().find(|e| e.id == content_id) else {
        return Ok(None);
    };
    // A wrong pick is checked against the pack's own siblings: its gloss
    // first (the pick was usually the OTHER option's meaning), then its
    // surface.
    let mut pick = None;
    if let Some(p) = picked {
        pick = entries.iter().filter(|e| e.id != content_id).find_map(|e| {
            if pick_eq(p, &e.gloss) {
                Some(PackPick {
                    surface: Some(e.surface.clone()),
                    gloss: Some(e.gloss.clone()),
                    sound: None,
                    matched_as: Some("gloss".into()),
                })
            } else if pick_eq(p, &e.surface) {
                Some(PackPick {
                    surface: Some(e.surface.clone()),
                    gloss: Some(e.gloss.clone()),
                    sound: None,
                    matched_as: Some("surface".into()),
                })
            } else {
                None
            }
        });
    }
    Ok(Some(PackExplainContent {
        known: true,
        kind: Some("lexicon".into()),
        explanation: target.explanation.clone(),
        surface: Some(target.surface.clone()),
        gloss: Some(target.gloss.clone()),
        mnemonic: None,
        sound: None,
        description: None,
        picked: pick,
    }))
}

fn sentence_family(
    data: &Path,
    pack_id: &str,
    version: &str,
    content_id: &str,
    picked: Option<&str>,
) -> Result<Option<PackExplainContent>, String> {
    let entries = crate::sentence_entries(data, pack_id, version)?;
    let Some(target) = entries.iter().find(|e| e.id == content_id) else {
        return Ok(None);
    };
    let mut pick = None;
    if let Some(p) = picked {
        pick = entries.iter().filter(|e| e.id != content_id).find_map(|e| {
            if e.gloss.as_deref().is_some_and(|g| pick_eq(p, g)) {
                Some(PackPick {
                    surface: Some(e.text.clone()),
                    gloss: e.gloss.clone(),
                    sound: None,
                    matched_as: Some("gloss".into()),
                })
            } else if pick_eq(p, &e.text) {
                Some(PackPick {
                    surface: Some(e.text.clone()),
                    gloss: e.gloss.clone(),
                    sound: None,
                    matched_as: Some("surface".into()),
                })
            } else {
                None
            }
        });
    }
    Ok(Some(PackExplainContent {
        known: true,
        kind: Some("sentence".into()),
        explanation: target.explanation.clone(),
        surface: Some(target.text.clone()),
        gloss: target.gloss.clone(),
        mnemonic: None,
        sound: None,
        description: None,
        picked: pick,
    }))
}

fn orthography_family(
    data: &Path,
    pack_id: &str,
    version: &str,
    content_id: &str,
    picked: Option<&str>,
) -> Result<Option<PackExplainContent>, String> {
    let entries = crate::home::orth_entries(data, pack_id, version)?;
    let Some(target) = entries.iter().find(|e| e.id == content_id) else {
        return Ok(None);
    };
    // Letters are matched by SOUND first (the stage rule anchors alphabet
    // content in sounds), then by symbol.
    let mut pick = None;
    if let Some(p) = picked {
        pick = entries.iter().filter(|e| e.id != content_id).find_map(|e| {
            if pick_eq(p, &e.sound) {
                Some(PackPick {
                    surface: None,
                    gloss: None,
                    sound: Some(e.sound.clone()),
                    matched_as: Some("sound".into()),
                })
            } else if pick_eq(p, &e.symbol) {
                Some(PackPick {
                    surface: None,
                    gloss: None,
                    sound: None,
                    matched_as: Some("surface".into()),
                })
            } else {
                None
            }
        });
    }
    Ok(Some(PackExplainContent {
        known: true,
        kind: Some("orthography".into()),
        explanation: target.explanation.clone(),
        surface: Some(target.symbol.clone()),
        gloss: None,
        mnemonic: target.mnemonic.clone(),
        sound: Some(target.sound.clone()),
        description: None,
        picked: pick,
    }))
}

fn kanji_family(
    data: &Path,
    pack_id: &str,
    version: &str,
    content_id: &str,
    picked: Option<&str>,
) -> Result<Option<PackExplainContent>, String> {
    let entries = crate::home::kanji_entries(data, pack_id, version)?;
    let Some(target) = entries.iter().find(|e| e.id == content_id) else {
        return Ok(None);
    };
    let mut pick = None;
    if let Some(p) = picked {
        pick = entries.iter().filter(|e| e.id != content_id).find_map(|e| {
            if e.readings.iter().any(|r| pick_eq(p, r)) {
                Some(PackPick {
                    surface: None,
                    gloss: None,
                    sound: None,
                    matched_as: Some("reading".into()),
                })
            } else if let Some(meaning) = e.meanings.iter().find(|m| pick_eq(p, m)) {
                Some(PackPick {
                    surface: Some(e.character.clone()),
                    gloss: Some(meaning.clone()),
                    sound: None,
                    matched_as: Some("gloss".into()),
                })
            } else if pick_eq(p, &e.character) {
                Some(PackPick {
                    surface: Some(e.character.clone()),
                    gloss: Some(e.meanings.join(", ")),
                    sound: None,
                    matched_as: Some("surface".into()),
                })
            } else {
                None
            }
        });
    }
    Ok(Some(PackExplainContent {
        known: true,
        kind: Some("kanji".into()),
        explanation: target.explanation.clone(),
        surface: Some(target.character.clone()),
        gloss: Some(target.meanings.join(", ")),
        mnemonic: target.mnemonic.clone(),
        sound: None,
        description: None,
        picked: pick,
    }))
}

fn contrast_family(
    data: &Path,
    pack_id: &str,
    version: &str,
    content_id: &str,
    picked: Option<&str>,
) -> Result<Option<PackExplainContent>, String> {
    let entries = crate::home::contrast_entries(data, pack_id, version)?;
    let Some(target) = entries.iter().find(|e| e.id == content_id) else {
        return Ok(None);
    };
    // Contrasts carry no gloss side to resolve a pick against
    // (PACK-SPEC-EXPLAIN-001: contrast rows do not carry `explanation`).
    // An in-family pick is honestly flagged as "a different option here",
    // and nothing more.
    let pick = picked.and_then(|p| {
        target
            .items
            .iter()
            .any(|item| pick_eq(p, &item.text))
            .then_some(PackPick {
                surface: None,
                gloss: None,
                sound: None,
                matched_as: None,
            })
    });
    Ok(Some(PackExplainContent {
        known: true,
        kind: Some("contrast".into()),
        explanation: None,
        surface: None,
        gloss: None,
        mnemonic: None,
        sound: None,
        description: Some(target.description.clone()),
        picked: pick,
    }))
}

#[tauri::command]
pub(crate) fn explain_pack_content(
    profile_id: String,
    item_id: String,
    picked: Option<String>,
) -> Result<PackExplainContent, String> {
    explain_pack_content_at(&crate::data_dir(), &profile_id, &item_id, picked.as_deref())
}

#[cfg(test)]
mod tests {
    use super::*;
    use lts_storage::Store;

    fn seed(data: &Path) -> String {
        let p = crate::create_local_profile(data, "ExplainTester").unwrap();
        p.id
    }

    // -----------------------------------------------------------------------
    // EXPLAIN-PACK-001: the offline pack path. The fixture pack is written
    // straight to the device layout the resolver reads — one lexicon entry
    // per explanation posture (authored, absent, whitespace-only), two
    // letters, two characters, one sentence, one contrast.
    // -----------------------------------------------------------------------

    const FIXTURE_PACK: &str = "org.openlanguage.explain-fixture";
    const FIXTURE_VERSION: &str = "0.0.1";

    fn seed_explain_pack(data: &Path) {
        let root = data.join("packs").join(FIXTURE_PACK).join(FIXTURE_VERSION);
        for dir in ["lexicon", "sentences", "orthography", "kanji", "phonology"] {
            std::fs::create_dir_all(root.join(dir)).unwrap();
        }
        std::fs::write(
            data.join("packs").join(FIXTURE_PACK).join("current"),
            FIXTURE_VERSION,
        )
        .unwrap();
        std::fs::write(
            root.join("lexicon/entries.jsonl"),
            "{\"id\":\"fx.lex.bread\",\"forms\":[{\"text\":\"хлеб\",\"is_primary\":true}],\"glosses\":{\"en\":[\"bread\"]}}\n{\"id\":\"fx.lex.milk\",\"forms\":[{\"text\":\"молоко\",\"is_primary\":true}],\"glosses\":{\"en\":[\"milk\"]},\"explanation\":\"Молоко is the drink you pour on cereal.\"}\n{\"id\":\"fx.lex.blank\",\"forms\":[{\"text\":\"сыр\",\"is_primary\":true}],\"glosses\":{\"en\":[\"cheese\"]},\"explanation\":\"   \"}\n",
        )
        .unwrap();
        std::fs::write(
            root.join("sentences/entries.jsonl"),
            "{\"id\":\"fx.sent.bread\",\"text\":\"Я ем хлеб.\",\"gloss\":\"I eat bread.\"}\n",
        )
        .unwrap();
        std::fs::write(
            root.join("orthography/entries.jsonl"),
            "{\"id\":\"fx.orth.a\",\"symbol\":\"а\",\"reading\":\"a\",\"sound\":\"ah\"}\n{\"id\":\"fx.orth.o\",\"symbol\":\"о\",\"reading\":\"o\",\"sound\":\"oh\"}\n",
        )
        .unwrap();
        std::fs::write(
            root.join("kanji/entries.jsonl"),
            "{\"id\":\"fx.kanji.moon\",\"character\":\"月\",\"meanings\":[\"moon\"],\"readings\":[\"つき\"],\"status\":\"draft\",\"mnemonic\":\"the crescent shape\"}\n{\"id\":\"fx.kanji.water\",\"character\":\"水\",\"meanings\":[\"water\"],\"readings\":[\"みず\"],\"status\":\"draft\"}\n",
        )
        .unwrap();
        std::fs::write(
            root.join("phonology/contrasts.jsonl"),
            "{\"id\":\"fx.phon.voicing\",\"description\":\"voiced against voiceless\",\"items\":[{\"text\":\"б\"},{\"text\":\"п\"}]}\n",
        )
        .unwrap();
    }

    /// A profile with the fixture pack selected, ready for resolver calls.
    fn seed_explain_learner(data: &Path) -> String {
        seed_explain_pack(data);
        let id = seed(data);
        let store = Store::open(data.join("profiles.db")).unwrap();
        store
            .set_active_pack(&id, FIXTURE_PACK, FIXTURE_VERSION)
            .unwrap();
        id
    }

    #[test]
    fn pack_explain_authored_explanation_wins_verbatim() {
        let tmp = tempfile::tempdir().unwrap();
        let id = seed_explain_learner(tmp.path());
        // The "#meaning" suffix is the runner's scheduler item-id shape;
        // the resolver strips it to the content id.
        let out = explain_pack_content_at(tmp.path(), &id, "fx.lex.milk#meaning", None).unwrap();
        assert!(out.known);
        assert_eq!(out.kind.as_deref(), Some("lexicon"));
        assert_eq!(
            out.explanation.as_deref(),
            Some("Молоко is the drink you pour on cereal.")
        );
        assert_eq!(out.surface.as_deref(), Some("молоко"));
        assert_eq!(out.gloss.as_deref(), Some("milk"));
    }

    #[test]
    fn pack_explain_absent_explanation_falls_back_to_the_authored_surfaces() {
        let tmp = tempfile::tempdir().unwrap();
        let id = seed_explain_learner(tmp.path());
        let out = explain_pack_content_at(tmp.path(), &id, "fx.lex.bread#meaning", None).unwrap();
        assert!(out.known);
        assert!(
            out.explanation.is_none(),
            "no authored explanation: the field stays null, never invented"
        );
        assert_eq!(out.surface.as_deref(), Some("хлеб"));
        assert_eq!(out.gloss.as_deref(), Some("bread"));
    }

    #[test]
    fn pack_explain_whitespace_explanation_counts_absent() {
        let tmp = tempfile::tempdir().unwrap();
        let id = seed_explain_learner(tmp.path());
        let out = explain_pack_content_at(tmp.path(), &id, "fx.lex.blank#meaning", None).unwrap();
        assert!(out.known);
        assert!(
            out.explanation.is_none(),
            "whitespace-only is authored-absent, not copy"
        );
        assert_eq!(out.gloss.as_deref(), Some("cheese"));
    }

    #[test]
    fn pack_explain_wrong_pick_resolves_against_a_sibling_gloss() {
        let tmp = tempfile::tempdir().unwrap();
        let id = seed_explain_learner(tmp.path());
        let out =
            explain_pack_content_at(tmp.path(), &id, "fx.lex.bread#meaning", Some("milk")).unwrap();
        let pick = out.picked.expect("the pick resolves against the pack");
        assert_eq!(pick.matched_as.as_deref(), Some("gloss"));
        assert_eq!(pick.surface.as_deref(), Some("молоко"));
    }

    #[test]
    fn pack_explain_wrong_pick_resolves_against_a_sibling_surface() {
        let tmp = tempfile::tempdir().unwrap();
        let id = seed_explain_learner(tmp.path());
        let out = explain_pack_content_at(tmp.path(), &id, "fx.lex.bread#meaning", Some("молоко"))
            .unwrap();
        let pick = out.picked.expect("the pick resolves against the pack");
        assert_eq!(pick.matched_as.as_deref(), Some("surface"));
        assert_eq!(pick.gloss.as_deref(), Some("milk"));
    }

    #[test]
    fn pack_explain_unresolved_pick_is_null_not_guessed() {
        let tmp = tempfile::tempdir().unwrap();
        let id = seed_explain_learner(tmp.path());
        let out = explain_pack_content_at(tmp.path(), &id, "fx.lex.bread#meaning", Some("water"))
            .unwrap();
        assert!(
            out.picked.is_none(),
            "a pick outside the pack stays unresolved — the composer says so honestly"
        );
    }

    #[test]
    fn pack_explain_orthography_pick_matches_the_other_letters_sound() {
        let tmp = tempfile::tempdir().unwrap();
        let id = seed_explain_learner(tmp.path());
        let out = explain_pack_content_at(tmp.path(), &id, "fx.orth.o#sound", Some("ah")).unwrap();
        assert_eq!(out.kind.as_deref(), Some("orthography"));
        let pick = out.picked.expect("the sound resolves");
        assert_eq!(pick.matched_as.as_deref(), Some("sound"));
    }

    #[test]
    fn pack_explain_kanji_pick_matches_another_characters_reading() {
        let tmp = tempfile::tempdir().unwrap();
        let id = seed_explain_learner(tmp.path());
        let out = explain_pack_content_at(tmp.path(), &id, "fx.kanji.water#reading", Some("つき"))
            .unwrap();
        assert_eq!(out.kind.as_deref(), Some("kanji"));
        let pick = out.picked.expect("the reading resolves");
        assert_eq!(pick.matched_as.as_deref(), Some("reading"));
    }

    #[test]
    fn pack_explain_sentence_family_maps_text_and_gloss() {
        let tmp = tempfile::tempdir().unwrap();
        let id = seed_explain_learner(tmp.path());
        let out =
            explain_pack_content_at(tmp.path(), &id, "fx.sent.bread#production-writing", None)
                .unwrap();
        assert_eq!(out.kind.as_deref(), Some("sentence"));
        assert_eq!(out.surface.as_deref(), Some("Я ем хлеб."));
        assert_eq!(out.gloss.as_deref(), Some("I eat bread."));
    }

    #[test]
    fn pack_explain_contrast_pick_is_flagged_as_a_member() {
        let tmp = tempfile::tempdir().unwrap();
        let id = seed_explain_learner(tmp.path());
        let out =
            explain_pack_content_at(tmp.path(), &id, "fx.phon.voicing#discrimination", Some("п"))
                .unwrap();
        assert_eq!(out.kind.as_deref(), Some("contrast"));
        assert_eq!(out.description.as_deref(), Some("voiced against voiceless"));
        let pick = out.picked.expect("a member pick resolves");
        assert!(
            pick.matched_as.is_none(),
            "contrast members carry no gloss side — the composer names them as options"
        );
        // A non-member pick stays unresolved, honestly.
        let out2 =
            explain_pack_content_at(tmp.path(), &id, "fx.phon.voicing#discrimination", Some("в"))
                .unwrap();
        assert!(out2.picked.is_none());
    }

    #[test]
    fn pack_explain_unknown_item_is_known_false_not_an_error() {
        let tmp = tempfile::tempdir().unwrap();
        let id = seed_explain_learner(tmp.path());
        let out = explain_pack_content_at(tmp.path(), &id, "fx.lex.nope#meaning", None).unwrap();
        assert!(!out.known);
        assert!(out.kind.is_none());
        assert!(out.explanation.is_none());
    }

    #[test]
    fn pack_explain_without_an_active_pack_is_an_honest_error() {
        let tmp = tempfile::tempdir().unwrap();
        let id = seed(tmp.path()); // a profile with no pack selection
        let e = explain_pack_content_at(tmp.path(), &id, "fx.lex.bread#meaning", None).unwrap_err();
        assert!(e.contains("no language is set"), "{e}");
    }

    /// EXPLAIN-PACK-001 D-4, the hard invariant on the pack path: the same
    /// zero-write posture as the AI path. Snapshots are taken AFTER the
    /// fixture seeding (a legitimate store write) so only the resolver call
    /// itself is measured.
    #[test]
    fn pack_explain_performs_zero_store_writes() {
        let tmp = tempfile::tempdir().unwrap();
        let id = seed_explain_learner(tmp.path());
        {
            let store = Store::open(tmp.path().join("profiles.db")).unwrap();
            store
                .save_scheduler_state(
                    &id,
                    &lts_storage::SchedulerRecord {
                        item_id: "explain-pack-probe".into(),
                        scheduler: "fsrs".into(),
                        params_json: "{}".into(),
                        due_at: "2026-12-17T00:00:00Z".into(),
                    },
                )
                .unwrap();
            store
                .record_word_lookup(
                    &id,
                    lts_storage::NewWordLookup {
                        id: "explain-pack-probe",
                        surface: "хлеб",
                        lemma: None,
                        story_id: "probe",
                        sentence_id: "probe",
                        created_at: "2026-12-17T00:00:00Z",
                    },
                )
                .unwrap();
            let before_sched = store.scheduler_state(&id).unwrap();
            let before_mastery = store.latest_mastery(&id).unwrap();
            let before_errors = store.error_ledger(&id).unwrap();
            let before_mined = store.mined_items(&id).unwrap();
            let before_lookups = store.word_lookups(&id).unwrap();
            explain_pack_content_at(tmp.path(), &id, "fx.lex.bread#meaning", Some("milk")).unwrap();
            assert_eq!(store.scheduler_state(&id).unwrap(), before_sched);
            assert_eq!(store.latest_mastery(&id).unwrap(), before_mastery);
            assert_eq!(store.error_ledger(&id).unwrap(), before_errors);
            assert_eq!(store.mined_items(&id).unwrap(), before_mined);
            assert_eq!(store.word_lookups(&id).unwrap(), before_lookups);
        }
    }

    /// FIX-WIREID-ENGINE-ERROR-PROSE-001: banked OBS-3 from the APPROVED
    /// review REVIEW-UX-WIREID-PACK-BANNERS-001. The pack resolver's
    /// not-installed refusal is the canonical `ctx` token with no raw pack
    /// id embedded — today the ONLY frontend caller swallows every rejection
    /// into the AI-path fallthrough (`runPackExplain`), so this string is a
    /// developer surface, not learner copy; it still must not carry the wire
    /// id, because the invariant "no `not installed` engine message embeds
    /// an id" is what keeps the whole class scannable by one grep.
    #[test]
    fn pack_explain_reports_pack_not_installed_without_the_pack_id() {
        let tmp = tempfile::tempdir().unwrap();
        let data = tmp.path();
        let id = seed(data);
        let store = Store::open(data.join("profiles.db")).unwrap();
        // Selected pack with no version directory under `packs/`.
        store
            .set_active_pack(&id, "org.openlanguage.wireid-probe", "9.9.9")
            .unwrap();
        let err = explain_pack_content_at(data, &id, "fx.lex.bread#meaning", None).unwrap_err();
        assert_eq!(
            err, PACK_NOT_INSTALLED,
            "the resolver speaks the ctx preamble token, got: {err}"
        );
        assert!(
            !err.contains("wireid-probe"),
            "the raw pack id never rides this message: {err}"
        );
    }
}
