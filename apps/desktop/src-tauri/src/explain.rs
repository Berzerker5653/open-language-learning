// ---------------------------------------------------------------------------
// G4-EXPLAIN-001 (AI-001 first slice): the opt-in instant explanation
// provider. Owner-locked posture (2026-11-23 scope decision): an explain is
// INFORMATION ONLY — never a grade, never mastery or scheduler evidence.
//
// Shape of the contract:
//   * Off by default. `ai-enabled` (bool, default false), `ai-base-url`
//     (string, default empty — the user pastes their own endpoint; no lab
//     port or cloud vendor is baked in), `ai-model` (string), and
//     `ai-consent` (bool, default false) are stored as ordinary per-profile
//     settings, revocable from Settings.
//   * `explain_card` is the only path to a provider: it refuses (with an
//     honest reason) unless the feature is on, a base URL exists, and the
//     learner has granted consent. The request goes to the OpenAI-compatible
//     `POST {base_url}/chat/completions` endpoint ONLY.
//   * Hard invariant: this module performs ZERO writes to any store. It
//     reads settings, speaks HTTP, and returns text. Nothing it sees lands
//     in the scheduler, mastery, practice, error-ledger, mined, or lookup
//     tables — pinned by `explain_path_performs_zero_store_writes` below.
//   * EXPLAIN-PACK-001: `explain_pack_content` is the offline pack path —
//     it reads installed pack content and the profile's pack selection and
//     writes nothing either (pinned by
//     `pack_explain_performs_zero_store_writes`). The AI path above stays
//     the fallback for content the pack does not carry.
// ---------------------------------------------------------------------------

use lts_storage::Store;
use serde::Serialize;
use std::path::Path;

/// Settings keys. Written only by the settings/consent commands below —
/// `explain_card` itself never writes, not even these.
const KEY_ENABLED: &str = "ai-enabled";
const KEY_BASE_URL: &str = "ai-base-url";
const KEY_MODEL: &str = "ai-model";
const KEY_CONSENT: &str = "ai-consent";

#[derive(Serialize)]
pub(crate) struct ExplainSettings {
    pub ai_enabled: bool,
    pub ai_base_url: String,
    pub ai_model: String,
    pub consent_granted: bool,
}

fn read_settings(store: &Store, profile_id: &str) -> ExplainSettings {
    let get = |key: &str| store.get_setting(profile_id, key).ok().flatten();
    ExplainSettings {
        // Off-by-default is the whole privacy posture: an unset or corrupt
        // value reads as OFF, never on.
        ai_enabled: get(KEY_ENABLED).and_then(|v| v.as_bool()).unwrap_or(false),
        ai_base_url: get(KEY_BASE_URL)
            .and_then(|v| v.as_str().map(String::from))
            .unwrap_or_default(),
        ai_model: get(KEY_MODEL)
            .and_then(|v| v.as_str().map(String::from))
            .unwrap_or_default(),
        consent_granted: get(KEY_CONSENT).and_then(|v| v.as_bool()).unwrap_or(false),
    }
}

fn explain_settings_at(data: &Path, profile_id: &str) -> Result<ExplainSettings, String> {
    let store = Store::open(data.join("profiles.db")).map_err(|e| e.to_string())?;
    Ok(read_settings(&store, profile_id))
}

#[tauri::command]
pub(crate) fn explain_settings(profile_id: String) -> Result<ExplainSettings, String> {
    explain_settings_at(&crate::data_dir(), &profile_id)
}

/// Store-side implementation shared by the Tauri command and the tests, so
/// normalization (trim + no trailing slash) is pinned once, not forked.
fn set_explain_settings_at(
    store: &Store,
    profile_id: &str,
    ai_enabled: Option<bool>,
    ai_base_url: Option<String>,
    ai_model: Option<String>,
) -> Result<ExplainSettings, String> {
    if let Some(url) = &ai_base_url {
        let trimmed = url.trim();
        if !(trimmed.starts_with("http://") || trimmed.starts_with("https://")) {
            return Err("the AI base URL must start with http:// or https://".to_string());
        }
    }
    if let Some(on) = ai_enabled {
        store
            .set_setting(profile_id, KEY_ENABLED, &serde_json::json!(on))
            .map_err(|e| e.to_string())?;
    }
    if let Some(url) = &ai_base_url {
        // Normalize once on store: no trailing slash, so every reader builds
        // `{base}/chat/completions` the same way.
        let stored = url.trim().trim_end_matches('/');
        store
            .set_setting(profile_id, KEY_BASE_URL, &serde_json::json!(stored))
            .map_err(|e| e.to_string())?;
    }
    if let Some(model) = &ai_model {
        store
            .set_setting(profile_id, KEY_MODEL, &serde_json::json!(model.trim()))
            .map_err(|e| e.to_string())?;
    }
    Ok(read_settings(store, profile_id))
}

#[tauri::command]
pub(crate) fn set_explain_settings(
    profile_id: String,
    ai_enabled: Option<bool>,
    ai_base_url: Option<String>,
    ai_model: Option<String>,
) -> Result<ExplainSettings, String> {
    let store = Store::open(crate::data_dir().join("profiles.db")).map_err(|e| e.to_string())?;
    set_explain_settings_at(&store, &profile_id, ai_enabled, ai_base_url, ai_model)
}

#[tauri::command]
pub(crate) fn set_explain_consent(
    profile_id: String,
    granted: bool,
) -> Result<ExplainSettings, String> {
    let store = Store::open(crate::data_dir().join("profiles.db")).map_err(|e| e.to_string())?;
    store
        .set_setting(&profile_id, KEY_CONSENT, &serde_json::json!(granted))
        .map_err(|e| e.to_string())?;
    Ok(read_settings(&store, &profile_id))
}

/// Build the wire body for the OpenAI-compatible chat-completions call.
/// Kept pure so tests can pin the payload without any network.
fn chat_body(model: &str, card_text: &str, l1: &str, l2: &str) -> serde_json::Value {
    // An empty model string is sent as `default`: some local servers accept
    // any string, none of them get a vendor name invented for them here.
    let model = if model.trim().is_empty() {
        "default"
    } else {
        model.trim()
    };
    serde_json::json!({
        "model": model,
        "messages": [
            {
                "role": "system",
                "content": format!(
                    "You are the explain button in a language-learning app. The learner is a \
                     {l1} speaker learning {l2}. Explain the item below for the learner in {l1}: \
                     what it means and the one or two grammar points that matter most. Be brief. \
                     This is an information panel only: never grade the learner, never say \
                     correct or incorrect, and never encourage or discourage."
                ),
            },
            {
                "role": "user",
                "content": format!(
                    "Learning direction: {l1} → {l2}.\nItem to explain:\n{card_text}"
                ),
            },
        ],
        // A creative temperature is the opposite of what an explanation wants.
        "temperature": 0.0,
        "stream": false,
    })
}

/// The zero-write provider call. Every gate is checked BEFORE any socket is
/// opened, so a disabled/consentless app never touches the network at all.
fn explain_card_at(
    data: &Path,
    profile_id: &str,
    card_text: &str,
    l1: &str,
    l2: &str,
) -> Result<String, String> {
    let settings = explain_settings_at(data, profile_id)?;
    if !settings.ai_enabled {
        return Err(
            "AI explanations are off. Turn them on in Settings if you want them.".to_string(),
        );
    }
    if settings.ai_base_url.is_empty() {
        return Err(
            "No explanation endpoint is configured. Add your model's base URL in Settings."
                .to_string(),
        );
    }
    if !settings.consent_granted {
        // The UI asks first; this is the backstop so no caller can skip it.
        return Err("AI explanation consent has not been granted.".to_string());
    }
    let card_text = card_text.trim();
    if card_text.is_empty() {
        return Err("there is nothing on this card to explain".to_string());
    }
    let base = settings.ai_base_url.trim_end_matches('/');
    if !(base.starts_with("http://") || base.starts_with("https://")) {
        return Err("the configured AI base URL is not an http(s) endpoint".to_string());
    }
    let url = format!("{base}/chat/completions");
    let body = chat_body(&settings.ai_model, card_text, l1, l2);
    let response = ureq::AgentBuilder::new()
        // A stuck local server must never hang the exercise card.
        .timeout_connect(std::time::Duration::from_secs(10))
        .timeout_read(std::time::Duration::from_secs(60))
        .build()
        .post(&url)
        // ureq resolves without its `json` feature in this workspace (see
        // Cargo.lock), so the body rides as a plain JSON string.
        .set("content-type", "application/json")
        .send_string(
            &serde_json::to_string(&body)
                .expect("request body is a parsed JsonValue; serialization is infallible"),
        );
    let text = match response {
        Ok(resp) => resp.into_string().map_err(|_| {
            "the explanation endpoint replied with something unreadable".to_string()
        })?,
        Err(ureq::Error::Status(code, _)) => {
            return Err(format!(
                "the explanation endpoint answered HTTP {code} — nothing was stored"
            ));
        }
        Err(_) => {
            return Err(
                "the explanation endpoint could not be reached — nothing was stored".to_string(),
            );
        }
    };
    let value: serde_json::Value = serde_json::from_str(&text)
        .map_err(|_| "the explanation endpoint replied with something unreadable".to_string())?;
    let content = value
        .get("choices")
        .and_then(|c| c.get(0))
        .and_then(|c| c.get("message"))
        .and_then(|m| m.get("content"))
        .and_then(|c| c.as_str())
        .map(str::trim)
        .filter(|c| !c.is_empty());
    content
        .map(String::from)
        .ok_or_else(|| "the explanation endpoint returned an empty explanation".to_string())
}

#[tauri::command]
pub(crate) fn explain_card(
    profile_id: String,
    card_text: String,
    l1: String,
    l2: String,
) -> Result<String, String> {
    explain_card_at(&crate::data_dir(), &profile_id, &card_text, &l1, &l2)
}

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
        return Err(format!("pack {pack_id} is not installed"));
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

// ---------------------------------------------------------------------------
// Tests. Every provider call is answered by a local mock server on
// 127.0.0.1 (ephemeral port) — the suite never touches an external network,
// and the gate log says exactly that.
// ---------------------------------------------------------------------------

#[cfg(test)]
mod tests {
    use super::*;
    use std::io::{Read, Write};
    use std::net::{TcpListener, TcpStream};
    use std::sync::Arc;
    use std::sync::atomic::{AtomicUsize, Ordering};

    /// A one-shot local HTTP server: answers `status` with `body_json` and
    /// records how many requests arrived plus the last request body.
    struct MockEndpoint {
        base_url: String,
        hits: Arc<AtomicUsize>,
        last_body: Arc<std::sync::Mutex<String>>,
        joiner: Option<std::thread::JoinHandle<()>>,
    }

    impl MockEndpoint {
        fn start(status: u16, body_json: &'static str) -> MockEndpoint {
            let listener = TcpListener::bind("127.0.0.1:0").unwrap();
            let port = listener.local_addr().unwrap().port();
            let hits = Arc::new(AtomicUsize::new(0));
            let last_body = Arc::new(std::sync::Mutex::new(String::new()));
            let (hits_t, body_t) = (hits.clone(), last_body.clone());
            let joiner = std::thread::spawn(move || {
                // Keep serving so a test that fires twice is still measured.
                for stream in listener.incoming() {
                    let Ok(mut stream) = stream else { break };
                    let body = read_request(&mut stream);
                    hits_t.fetch_add(1, Ordering::SeqCst);
                    *body_t.lock().unwrap() = body;
                    let head = if status == 200 {
                        "HTTP/1.1 200 OK\r\nContent-Type: application/json\r\n"
                    } else {
                        "HTTP/1.1 500 Internal Server Error\r\nContent-Type: application/json\r\n"
                    };
                    let _ = stream.write_all(
                        format!(
                            "{head}Content-Length: {}\r\n\r\n{body_json}",
                            body_json.len()
                        )
                        .as_bytes(),
                    );
                    let _ = stream.flush();
                }
            });
            MockEndpoint {
                base_url: format!("http://127.0.0.1:{port}"),
                hits,
                last_body,
                joiner: Some(joiner),
            }
        }

        fn hits(&self) -> usize {
            self.hits.load(Ordering::SeqCst)
        }

        fn body(&self) -> String {
            self.last_body.lock().unwrap().clone()
        }
    }

    impl Drop for MockEndpoint {
        fn drop(&mut self) {
            if let Some(j) = self.joiner.take() {
                drop(j);
            }
        }
    }

    fn read_request(stream: &mut TcpStream) -> String {
        let mut buf = [0u8; 1];
        let mut head_bytes: Vec<u8> = Vec::new();
        // Headers end at the blank line.
        while !head_bytes.ends_with(b"\r\n\r\n") {
            if stream.read(&mut buf).unwrap_or(0) == 0 {
                break;
            }
            head_bytes.push(buf[0]);
        }
        let head = String::from_utf8_lossy(&head_bytes);
        let len = head
            .lines()
            .find_map(|l| {
                let l = l.to_ascii_lowercase();
                l.strip_prefix("content-length:")
                    .and_then(|v| v.trim().parse::<usize>().ok())
            })
            .unwrap_or(0);
        let mut body_bytes: Vec<u8> = Vec::new();
        while body_bytes.len() < len {
            if stream.read(&mut buf).unwrap_or(0) == 0 {
                break;
            }
            body_bytes.push(buf[0]);
        }
        // The body is UTF-8 JSON (the card text may be Cyrillic or kana):
        // decoding byte-as-char would latin-1-mojibake it and break the pins.
        String::from_utf8_lossy(&body_bytes).into_owned()
    }

    fn seed(data: &Path) -> String {
        let p = crate::create_local_profile(data, "ExplainTester").unwrap();
        p.id
    }

    fn ok_json() -> &'static str {
        r#"{"choices":[{"message":{"role":"assistant","content":"  It means \"hello\".  "}}]}"#
    }

    #[test]
    fn defaults_are_off_and_consentless() {
        let tmp = tempfile::tempdir().unwrap();
        let id = seed(tmp.path());
        let s = explain_settings_at(tmp.path(), &id).unwrap();
        assert!(!s.ai_enabled);
        assert_eq!(s.ai_base_url, "");
        assert!(!s.consent_granted);
    }

    #[test]
    fn settings_roundtrip_stores_user_typed_values() {
        let tmp = tempfile::tempdir().unwrap();
        let id = seed(tmp.path());
        let store = Store::open(tmp.path().join("profiles.db")).unwrap();
        let stored = {
            set_explain_settings_at(
                &store,
                &id,
                Some(true),
                Some("http://127.0.0.1:9/v1/".to_string()),
                Some(" my-model ".to_string()),
            )
            .unwrap()
        };
        assert!(stored.ai_enabled);
        assert_eq!(stored.ai_base_url, "http://127.0.0.1:9/v1");
        assert_eq!(stored.ai_model, "my-model");
        let again = explain_settings_at(tmp.path(), &id).unwrap();
        assert_eq!(again.ai_base_url, "http://127.0.0.1:9/v1");
    }

    // (Tests call the shared set_explain_settings_at from super — the same
    // code path the Tauri command runs, so pins exercise production logic.)

    fn arm(data: &Path, id: &str, url: &str, consent: bool) {
        let store = Store::open(data.join("profiles.db")).unwrap();
        set_explain_settings_at(
            &store,
            id,
            Some(true),
            Some(url.to_string()),
            Some("m".into()),
        )
        .unwrap();
        store
            .set_setting(id, KEY_CONSENT, &serde_json::json!(consent))
            .unwrap();
    }

    #[test]
    fn disabled_offers_no_network_and_is_honest() {
        let mock = MockEndpoint::start(200, ok_json());
        let tmp = tempfile::tempdir().unwrap();
        let id = seed(tmp.path());
        let e = explain_card_at(tmp.path(), &id, "привет", "en", "ru").unwrap_err();
        assert!(e.contains("off"), "{e}");
        assert_eq!(
            mock.hits(),
            0,
            "a disabled provider must never open a socket"
        );
    }

    #[test]
    fn empty_base_url_is_unavailable_without_network() {
        let mock = MockEndpoint::start(200, ok_json());
        let tmp = tempfile::tempdir().unwrap();
        let id = seed(tmp.path());
        let store = Store::open(tmp.path().join("profiles.db")).unwrap();
        set_explain_settings_at(&store, &id, Some(true), None, None).unwrap();
        let e = explain_card_at(tmp.path(), &id, "привет", "en", "ru").unwrap_err();
        assert!(e.contains("base URL"), "{e}");
        assert_eq!(mock.hits(), 0);
    }

    #[test]
    fn first_explain_requires_consent_and_sends_nothing() {
        let mock = MockEndpoint::start(200, ok_json());
        let tmp = tempfile::tempdir().unwrap();
        let id = seed(tmp.path());
        arm(tmp.path(), &id, &mock.base_url, false);
        let e = explain_card_at(tmp.path(), &id, "привет", "en", "ru").unwrap_err();
        assert!(e.to_lowercase().contains("consent"), "{e}");
        assert_eq!(mock.hits(), 0, "no consent means nothing may leave the app");
    }

    #[test]
    fn consented_explain_round_trips_and_names_direction() {
        let mock = MockEndpoint::start(200, ok_json());
        let tmp = tempfile::tempdir().unwrap();
        let id = seed(tmp.path());
        arm(tmp.path(), &id, &mock.base_url, true);
        let out = explain_card_at(tmp.path(), &id, "привет", "en", "ru").unwrap();
        assert_eq!(out, "It means \"hello\".", "content is trimmed");
        assert_eq!(mock.hits(), 1);
        let body = mock.body();
        assert!(
            body.contains("привет"),
            "the card text is what is sent: {body}"
        );
        assert!(body.contains("en → ru"), "the direction is named: {body}");
        assert!(
            !body.to_lowercase().contains("grade the learner as"),
            "{body}"
        );
    }

    #[test]
    fn unreachable_endpoint_is_an_honest_failure() {
        // A bound-then-closed port: a guaranteed connection failure offline.
        let port = {
            let l = TcpListener::bind("127.0.0.1:0").unwrap();
            l.local_addr().unwrap().port()
        };
        let tmp = tempfile::tempdir().unwrap();
        let id = seed(tmp.path());
        arm(tmp.path(), &id, &format!("http://127.0.0.1:{port}"), true);
        let e = explain_card_at(tmp.path(), &id, "привет", "en", "ru").unwrap_err();
        assert!(e.contains("could not be reached"), "{e}");
        assert!(e.contains("nothing was stored"), "{e}");
    }

    #[test]
    fn server_error_is_an_honest_failure() {
        let mock = MockEndpoint::start(500, r#"{"error":"boom"}"#);
        let tmp = tempfile::tempdir().unwrap();
        let id = seed(tmp.path());
        arm(tmp.path(), &id, &mock.base_url, true);
        let e = explain_card_at(tmp.path(), &id, "привет", "en", "ru").unwrap_err();
        assert!(e.contains("HTTP 500"), "{e}");
        assert!(e.contains("nothing was stored"), "{e}");
    }

    #[test]
    fn empty_explanation_content_is_a_failure_not_blank_ui() {
        let mock = MockEndpoint::start(200, r#"{"choices":[{"message":{"content":"   "}}]}"#);
        let tmp = tempfile::tempdir().unwrap();
        let id = seed(tmp.path());
        arm(tmp.path(), &id, &mock.base_url, true);
        let e = explain_card_at(tmp.path(), &id, "привет", "en", "ru").unwrap_err();
        assert!(e.contains("empty explanation"), "{e}");
    }

    /// G4-EXPLAIN-001 acceptance, the hard invariant: the explain path
    /// performs ZERO writes to the scheduler, mastery, practice, error-ledger,
    /// mined, or lookup stores. Snapshots are taken AFTER consent is armed
    /// (a legitimate settings write) so only the explain call itself is
    /// measured.
    #[test]
    fn explain_path_performs_zero_store_writes() {
        let mock = MockEndpoint::start(200, ok_json());
        let tmp = tempfile::tempdir().unwrap();
        let id = seed(tmp.path());
        arm(tmp.path(), &id, &mock.base_url, true);
        {
            let store = Store::open(tmp.path().join("profiles.db")).unwrap();
            // Give the stores non-empty contents so a write would show.
            store
                .save_scheduler_state(
                    &id,
                    &lts_storage::SchedulerRecord {
                        item_id: "g4-explain-probe".into(),
                        scheduler: "fsrs".into(),
                        params_json: "{}".into(),
                        due_at: "2026-11-26T00:00:00Z".into(),
                    },
                )
                .unwrap();
            store
                .record_word_lookup(
                    &id,
                    lts_storage::NewWordLookup {
                        id: "g4-explain-probe",
                        surface: "привет",
                        lemma: None,
                        story_id: "probe",
                        sentence_id: "probe",
                        created_at: "2026-11-26T00:00:00Z",
                    },
                )
                .unwrap();
            let before_sched = store.scheduler_state(&id).unwrap();
            let before_mastery = store.latest_mastery(&id).unwrap();
            let before_errors = store.error_ledger(&id).unwrap();
            let before_mined = store.mined_items(&id).unwrap();
            let before_lookups = store.word_lookups(&id).unwrap();
            explain_card_at(tmp.path(), &id, "привет", "en", "ru").unwrap();
            assert_eq!(store.scheduler_state(&id).unwrap(), before_sched);
            assert_eq!(store.latest_mastery(&id).unwrap(), before_mastery);
            assert_eq!(store.error_ledger(&id).unwrap(), before_errors);
            assert_eq!(store.mined_items(&id).unwrap(), before_mined);
            assert_eq!(store.word_lookups(&id).unwrap(), before_lookups);
        }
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
}
