//! The SETTINGS-001 surface carved out of lib.rs (SPLIT-RUST-LIBRS-001
//! slice B): the microphone/romanisation/kana-keyboard/output-device
//! settings commands, the profile export/import/delete promises, and the
//! goal-lock helpers that share the section's banner range. Pure move -
//! only the 'pub(crate)' visibility the module boundary requires was
//! added (six over-wide signatures re-wrapped by rustfmt; token streams
//! identical). lib.rs keeps `mod settings;` + a pub(crate) re-export so
//! every bare reference and the tests-mod `use super::*` resolve
//! unchanged. The section's self-contained test moved with its subject;
//! the fixture-coupled subject tests stay in lib.rs and resolve through
//! the re-export (measured, recorded in the notes).

use crate::{
    PackGoal, PackGoals, PackPrereq, PackUnit, data_dir, now_secs, pack_goal_files,
    parse_dimension, parse_state, resume_profile_at, rfc3339_utc,
};
use std::path::{Path, PathBuf};

// ---------------------------------------------------------------------------
// SETTINGS-001: the Settings surface — microphone decision, romanisation
// display, and the profile-data promises the privacy notice makes
// (export/delete). Every command follows the `*_at(&data_dir(), …)`
// testability pattern: the UI supplies only a profile id, validated
// against the store; paths never cross the IPC boundary (docs/07).
// ---------------------------------------------------------------------------

// REFACTOR-RUST-INFRA-001 S4 (review section 2): the five per-profile pairs
// below differ only by key string - the same validate/open/read-or-write/
// read-back skeleton five times, and the device Null-clearing rule twice.
// The skeleton now lives once in the read_setting_*/write_setting_* helpers;
// each pair keeps its own vocabulary (strict enum on write, filtered enum +
// default on read) and its read-back, so every stored shape, default and
// error message is byte-identical.

/// The settings preamble (S4): validate the profile against the store,
/// then open the store - the skeleton every pair used to carry itself.
fn settings_store(data: &Path, profile_id: &str) -> Result<lts_storage::Store, String> {
    resume_profile_at(data, profile_id)?;
    lts_storage::Store::open(data.join("profiles.db")).map_err(|e| e.to_string())
}

/// Raw string read: `None` when the key is unset or holds a non-string -
/// the honest absence, never a guess.
fn read_setting_str(data: &Path, profile_id: &str, key: &str) -> Result<Option<String>, String> {
    let store = settings_store(data, profile_id)?;
    Ok(store
        .get_setting(profile_id, key)
        .ok()
        .flatten()
        .and_then(|v| v.as_str().map(String::from)))
}

/// Bool read: an unset or non-bool stored value reads as `default` - the
/// fail-safe posture every bool setting takes (the opt-in microphone
/// reads false).
fn read_setting_bool(
    data: &Path,
    profile_id: &str,
    key: &str,
    default: bool,
) -> Result<bool, String> {
    let store = settings_store(data, profile_id)?;
    Ok(store
        .get_setting(profile_id, key)
        .ok()
        .flatten()
        .and_then(|v| v.as_bool())
        .unwrap_or(default))
}

/// Raw write: one home for the write and its error mapping.
fn write_setting_value(
    data: &Path,
    profile_id: &str,
    key: &str,
    value: &serde_json::Value,
) -> Result<(), String> {
    let store = settings_store(data, profile_id)?;
    store
        .set_setting(profile_id, key, value)
        .map_err(|e| e.to_string())
}

/// String write.
fn write_setting_str(data: &Path, profile_id: &str, key: &str, value: &str) -> Result<(), String> {
    write_setting_value(data, profile_id, key, &serde_json::json!(value))
}

/// Bool write.
fn write_setting_bool(data: &Path, profile_id: &str, key: &str, value: bool) -> Result<(), String> {
    write_setting_value(data, profile_id, key, &serde_json::json!(value))
}

/// Device write (the K-64/K-88 pair): trims the chosen id, and the
/// Null-clearing rule lives here once - clearing stores an explicit null
/// rather than deleting the row: "use the system default" is a decision
/// the learner made, and it must survive a restart the same way choosing
/// a device does.
fn write_setting_device(
    data: &Path,
    profile_id: &str,
    key: &str,
    device_id: Option<String>,
) -> Result<(), String> {
    let value = match device_id {
        Some(id) if !id.trim().is_empty() => serde_json::json!(id.trim()),
        _ => serde_json::Value::Null,
    };
    write_setting_value(data, profile_id, key, &value)
}

/// The profile's microphone decision. Unset (profile created but
/// onboarding not completed) reads as off: the microphone is opt-in and
/// the UI must not request `getUserMedia` when this is false.
pub(crate) fn microphone_enabled_at(data: &Path, profile_id: &str) -> Result<bool, String> {
    read_setting_bool(data, profile_id, "microphone-enabled", false)
}

pub(crate) fn set_microphone_enabled_at(
    data: &Path,
    profile_id: &str,
    enabled: bool,
) -> Result<bool, String> {
    write_setting_bool(data, profile_id, "microphone-enabled", enabled)?;
    microphone_enabled_at(data, profile_id)
}

#[tauri::command]
pub(crate) fn get_microphone_enabled(profile_id: String) -> Result<bool, String> {
    microphone_enabled_at(&data_dir(), &profile_id)
}

#[tauri::command]
pub(crate) fn set_microphone_enabled(profile_id: String, enabled: bool) -> Result<bool, String> {
    set_microphone_enabled_at(&data_dir(), &profile_id, enabled)
}

/// K-64: the capture device this profile chose. `None` means "system
/// default" — the honest absence, not a guess. The id is only meaningful to
/// the webview that enumerated it, so the engine remembers it and validates
/// nothing beyond the profile existing; whether the device is still plugged
/// in is answered at capture time, in the learner's own language.
pub(crate) fn microphone_device_at(
    data: &Path,
    profile_id: &str,
) -> Result<Option<String>, String> {
    read_setting_str(data, profile_id, "microphone-device")
}

pub(crate) fn set_microphone_device_at(
    data: &Path,
    profile_id: &str,
    device_id: Option<String>,
) -> Result<Option<String>, String> {
    write_setting_device(data, profile_id, "microphone-device", device_id)?;
    microphone_device_at(data, profile_id)
}

#[tauri::command]
pub(crate) fn get_microphone_device(profile_id: String) -> Result<Option<String>, String> {
    microphone_device_at(&data_dir(), &profile_id)
}

#[tauri::command]
pub(crate) fn set_microphone_device(
    profile_id: String,
    device_id: Option<String>,
) -> Result<Option<String>, String> {
    set_microphone_device_at(&data_dir(), &profile_id, device_id)
}

/// K-88: the output device this profile chose, mirroring the microphone
/// pair. `None` means "system default" — the honest absence. The id comes
/// from the webview's own enumerateDevices and is only meaningful there;
/// the engine remembers it and validates nothing beyond the profile
/// existing. Whether the device is still present is answered at playback
/// time, in the learner's own language.
pub(crate) fn playback_device_at(data: &Path, profile_id: &str) -> Result<Option<String>, String> {
    read_setting_str(data, profile_id, "playback-device")
}

pub(crate) fn set_playback_device_at(
    data: &Path,
    profile_id: &str,
    device_id: Option<String>,
) -> Result<Option<String>, String> {
    // Same discipline as the microphone: the Null-clearing rule lives once
    // in write_setting_device, because "use the system default" is a
    // decision, not an oversight.
    write_setting_device(data, profile_id, "playback-device", device_id)?;
    playback_device_at(data, profile_id)
}

#[tauri::command]
pub(crate) fn get_playback_device(profile_id: String) -> Result<Option<String>, String> {
    playback_device_at(&data_dir(), &profile_id)
}

#[tauri::command]
pub(crate) fn set_playback_device(
    profile_id: String,
    device_id: Option<String>,
) -> Result<Option<String>, String> {
    set_playback_device_at(&data_dir(), &profile_id, device_id)
}

/// Romaji display preference. The values are exactly what the READ-001
/// reader (`reader_display`) consumes — "always" and "off" are
/// special-cased there and anything else falls back to auto — matching
/// `user_modes: [auto, always, off]` in the JA orthography policy.
pub(crate) fn romaji_mode_at(data: &Path, profile_id: &str) -> Result<String, String> {
    Ok(read_setting_str(data, profile_id, "romaji-mode")?
        .filter(|s| s == "always" || s == "off")
        .unwrap_or_else(|| "auto".to_string()))
}

pub(crate) fn set_romaji_mode_at(
    data: &Path,
    profile_id: &str,
    mode: &str,
) -> Result<String, String> {
    let mode = match mode {
        "auto" | "always" | "off" => mode,
        _ => return Err("romaji-mode must be auto, always, or off".to_string()),
    };
    write_setting_str(data, profile_id, "romaji-mode", mode)?;
    romaji_mode_at(data, profile_id)
}

#[tauri::command]
pub(crate) fn get_romaji_mode(profile_id: String) -> Result<String, String> {
    romaji_mode_at(&data_dir(), &profile_id)
}

#[tauri::command]
pub(crate) fn set_romaji_mode(profile_id: String, mode: String) -> Result<String, String> {
    set_romaji_mode_at(&data_dir(), &profile_id, &mode)
}

/// In-app kana keyboard (issue #2, phase 1): a per-profile choice of how
/// the app turns keystrokes into target-language text. "off" is the
/// status quo — the platform IME and zero interception by this app.
/// "romaji-kana" activates the app's own converter on the learner's text
/// fields so no system layout or IME change is required.
pub(crate) fn kana_keyboard_at(data: &Path, profile_id: &str) -> Result<String, String> {
    Ok(read_setting_str(data, profile_id, "kana-keyboard")?
        .filter(|s| s == "romaji-kana")
        .unwrap_or_else(|| "off".to_string()))
}

pub(crate) fn set_kana_keyboard_at(
    data: &Path,
    profile_id: &str,
    mode: &str,
) -> Result<String, String> {
    let mode = match mode {
        "off" | "romaji-kana" => mode,
        _ => return Err("kana-keyboard must be off or romaji-kana".to_string()),
    };
    write_setting_str(data, profile_id, "kana-keyboard", mode)?;
    kana_keyboard_at(data, profile_id)
}

#[tauri::command]
pub(crate) fn get_kana_keyboard(profile_id: String) -> Result<String, String> {
    kana_keyboard_at(&data_dir(), &profile_id)
}

#[tauri::command]
pub(crate) fn set_kana_keyboard(profile_id: String, mode: String) -> Result<String, String> {
    set_kana_keyboard_at(&data_dir(), &profile_id, &mode)
}

/// The privacy notice promises "You can export … your local profile data
/// at any time": write the versioned `ExportBundle` JSON under
/// `<data>/exports/` and return the path. Recording *metadata* is
/// excluded by default (`ExportOptions::default`), and recording files
/// are never part of a bundle (crates/storage/src/export.rs).
pub(crate) fn profile_export_at(data: &Path, profile_id: &str) -> Result<String, String> {
    resume_profile_at(data, profile_id)?;
    let store = lts_storage::Store::open(data.join("profiles.db")).map_err(|e| e.to_string())?;
    let bundle = store
        .export_profile(
            profile_id,
            &rfc3339_utc(now_secs()),
            &lts_storage::ExportOptions::default(),
        )
        .map_err(|e| e.to_string())?;
    let dir = data.join("exports");
    std::fs::create_dir_all(&dir).map_err(|e| e.to_string())?;
    // The id comes from the store, but keep the filename to safe chars.
    let safe: String = profile_id
        .chars()
        .map(|c| {
            if c.is_ascii_alphanumeric() || c == '-' || c == '_' {
                c
            } else {
                '_'
            }
        })
        .collect();
    let stamp = rfc3339_utc(now_secs()).replace(':', "");
    let path = dir.join(format!("{safe}-{stamp}.json"));
    let json = serde_json::to_string_pretty(&bundle).map_err(|e| e.to_string())?;
    std::fs::write(&path, json).map_err(|e| e.to_string())?;
    Ok(path.to_string_lossy().into_owned())
}

#[tauri::command]
pub(crate) fn profile_export(profile_id: String) -> Result<String, String> {
    profile_export_at(&data_dir(), &profile_id)
}

/// What a backup on disk contains and what restoring it would mean,
/// computed read-only before anything is written (review finding R06: the
/// learner must be able to see what a restore will do, and what it did).
#[derive(serde::Serialize, Debug)]
pub(crate) struct ImportPreview {
    pub(crate) format_version: u32,
    pub(crate) supported: bool,
    pub(crate) source_profile_name: String,
    pub(crate) exported_at: String,
    pub(crate) events: usize,
    pub(crate) corrections: usize,
    pub(crate) goals: usize,
    pub(crate) mastery: usize,
    pub(crate) saved_words: usize,
    pub(crate) scheduled_items: usize,
    pub(crate) pack_installs: usize,
    pub(crate) selected_packs: usize,
    pub(crate) recordings: usize,
    pub(crate) warnings: Vec<String>,
}

/// What actually landed after a restore, read back from the store rather
/// than echoed from the bundle's own claims.
#[derive(serde::Serialize)]
pub(crate) struct ImportOutcome {
    pub(crate) profile_id: String,
    pub(crate) display_name: String,
    pub(crate) events: usize,
    pub(crate) goals: usize,
    pub(crate) saved_words: usize,
    pub(crate) scheduled_items: usize,
    pub(crate) warnings: Vec<String>,
}

pub(crate) fn parse_mode(mode: &str) -> Result<lts_storage::ImportMode, String> {
    match mode {
        "new" => Ok(lts_storage::ImportMode::NewProfile),
        "overwrite" => Ok(lts_storage::ImportMode::Overwrite),
        other => Err(format!("unknown restore mode '{other}'")),
    }
}

pub(crate) fn read_bundle(path: &Path) -> Result<lts_storage::ExportBundle, String> {
    let text = std::fs::read_to_string(path)
        .map_err(|e| format!("could not read that backup file: {e}"))?;
    serde_json::from_str(&text)
        .map_err(|e| format!("that file is not a readable profile backup: {e}"))
}

pub(crate) fn preview_bundle(
    bundle: &lts_storage::ExportBundle,
    mode: &lts_storage::ImportMode,
) -> ImportPreview {
    let supported = bundle.format_version >= lts_storage::MIN_SUPPORTED_FORMAT_VERSION
        && bundle.format_version <= lts_storage::EXPORT_FORMAT_VERSION;
    let mut warnings = Vec::new();
    if !supported {
        warnings.push(format!(
            "this backup uses data format version {}, which this version of the app cannot read",
            bundle.format_version
        ));
    }
    if bundle.evidence.is_empty() {
        warnings.push("this backup contains no recorded attempts".into());
    }
    if bundle.mined_items.is_empty() {
        warnings.push("this backup contains no saved words".into());
    }
    let recordings = bundle.recordings.as_ref().map_or(0, |rows| rows.len());
    if recordings > 0 {
        warnings.push(format!(
            "{recordings} recording entries are listed; captured audio is never written into a backup, so the audio itself will not be restored"
        ));
    }
    if matches!(mode, lts_storage::ImportMode::Overwrite) {
        warnings.push("restoring replaces the existing profile with this backup's contents".into());
    }
    ImportPreview {
        format_version: bundle.format_version,
        supported,
        source_profile_name: bundle.profile.display_name.clone(),
        exported_at: bundle.exported_at.clone(),
        events: bundle.evidence.len(),
        corrections: bundle.corrections.len(),
        goals: bundle.goals.len(),
        mastery: bundle.mastery_snapshots.len(),
        saved_words: bundle.mined_items.len(),
        scheduled_items: bundle.scheduler_state.len(),
        pack_installs: bundle.pack_installations.len(),
        selected_packs: bundle.selected_packs.len(),
        recordings,
        warnings,
    }
}

/// sweep-profile-import-path: these commands used to read any absolute
/// path the webview named. Grepping `apps/desktop/src` (App.tsx
/// `previewRestore`, the free-text `settings-restore-path` field,
/// settings.tsx placeholder "path shown by Export profile data") shows
/// no native file dialog ever picks this path — a session-grant would
/// have no dialog pick to record. Containment is therefore the
/// enforceable invariant: the backup must live inside the app data
/// directory, exactly where `profile_export` writes it
/// (`<data>/exports/`). Canonicalizing both sides first means `..`
/// segments and symlinks planted inside the data dir cannot escape the
/// prefix check.
pub(crate) fn resolve_bundle_path(data: &Path, path: &str) -> Result<PathBuf, String> {
    let resolved =
        std::fs::canonicalize(path).map_err(|e| format!("could not read that backup file: {e}"))?;
    let root = std::fs::canonicalize(data)
        .map_err(|_| "the app data directory is unavailable".to_string())?;
    if !resolved.starts_with(&root) {
        return Err(format!(
            "that path is outside the app data directory ({}); use the path shown by Export profile data",
            root.display()
        ));
    }
    Ok(resolved)
}

pub(crate) fn profile_import_preview_at(
    data: &Path,
    path: &str,
    mode: &str,
) -> Result<ImportPreview, String> {
    let mode = parse_mode(mode)?;
    let bundle = read_bundle(&resolve_bundle_path(data, path)?)?;
    Ok(preview_bundle(&bundle, &mode))
}

#[tauri::command]
pub(crate) fn profile_import_preview(path: String, mode: String) -> Result<ImportPreview, String> {
    profile_import_preview_at(&data_dir(), &path, &mode)
}

pub(crate) fn profile_import_at(
    data: &Path,
    path: &str,
    mode: &str,
) -> Result<ImportOutcome, String> {
    let mode = parse_mode(mode)?;
    let bundle = read_bundle(&resolve_bundle_path(data, path)?)?;
    let preview = preview_bundle(&bundle, &mode);
    if !preview.supported {
        return Err(format!(
            "unsupported backup format version {}",
            bundle.format_version
        ));
    }
    let store = lts_storage::Store::open(data.join("profiles.db")).map_err(|e| e.to_string())?;
    let profile_id = store
        .import_profile(&bundle, &mode)
        .map_err(|e| format!("the restore was rejected and nothing was changed: {e}"))?;
    // Report the restored state as the store actually holds it.
    let profile = store
        .get_profile(&profile_id)
        .map_err(|e| e.to_string())?
        .ok_or_else(|| "the restored profile could not be read back".to_string())?;
    Ok(ImportOutcome {
        profile_id: profile_id.clone(),
        display_name: profile.display_name,
        events: store
            .evidence_count(&profile_id)
            .map_err(|e| e.to_string())? as usize,
        goals: store.goals(&profile_id).map_err(|e| e.to_string())?.len(),
        saved_words: store
            .mined_items(&profile_id)
            .map_err(|e| e.to_string())?
            .len(),
        scheduled_items: store
            .scheduler_state(&profile_id)
            .map_err(|e| e.to_string())?
            .len(),
        warnings: preview.warnings,
    })
}

#[tauri::command]
pub(crate) fn profile_import(path: String, mode: String) -> Result<ImportOutcome, String> {
    profile_import_at(&data_dir(), &path, &mode)
}

/// The other half of that promise. `Store::delete_profile` is idempotent
/// at the SQL level, so the profile is validated first: deleting an
/// already-deleted or unknown profile errors instead of silently
/// succeeding. Recording files are caller-owned; this build never
/// persists captured audio (attempts live in memory only).
pub(crate) fn profile_delete_at(data: &Path, profile_id: &str) -> Result<(), String> {
    resume_profile_at(data, profile_id)?;
    let store = lts_storage::Store::open(data.join("profiles.db")).map_err(|e| e.to_string())?;
    store.delete_profile(profile_id).map_err(|e| e.to_string())
}

#[tauri::command]
pub(crate) fn profile_delete(profile_id: String) -> Result<(), String> {
    profile_delete_at(&data_dir(), &profile_id)
}

/// True when every character of `s` is Hiragana or Katakana. Script
/// detection is Unicode-based, never locale-based (engine neutrality).
pub(crate) fn is_kana_script(s: &str) -> bool {
    !s.is_empty()
        && s.chars().all(|c| {
            matches!(
                lts_activity::script_of(c),
                lts_activity::ScriptKind::Hiragana | lts_activity::ScriptKind::Katakana
            )
        })
}

/// How strongly a learner holds a *goal* in one dimension. A goal is a
/// can-do claim over the concepts it declares in `required_concepts`, so it
/// holds only as strongly as its weakest declared concept: mastery is
/// derived per content id and never per goal id, so there is no single row
/// to read honestly (R08/R09, ADR-0031). A goal that declares no concepts
/// has no declared evidence to rest on and therefore never holds — the pack
/// has to say what the goal means.
pub(crate) fn goal_derived_state(
    goal: &PackGoal,
    dim: lts_domain::ActivityModality,
    derived: &[lts_learner_model::DerivedMastery],
) -> lts_domain::MasteryState {
    if goal.required_concepts.is_empty() {
        return lts_domain::MasteryState::Unseen;
    }
    goal.required_concepts
        .iter()
        .map(|c| {
            derived
                .iter()
                .find(|d| &d.content_id == c && d.dimension == dim)
                .map(|d| d.state)
                .unwrap_or(lts_domain::MasteryState::Unseen)
        })
        .min()
        .unwrap_or(lts_domain::MasteryState::Unseen)
}

/// Evaluate one prerequisite edge. A target that names another goal is
/// settled by that goal's declared evidence; a target that names content is
/// settled by the derived row for that content and dimension, as before. An
/// unparseable dimension or state never satisfies: a malformed edge fails
/// closed rather than unlocking a world.
pub(crate) fn prereq_satisfied(
    p: &PackPrereq,
    goals: &[PackGoal],
    derived: &[lts_learner_model::DerivedMastery],
) -> bool {
    let (dim, req) = match (
        parse_dimension(&p.dimension),
        parse_state(&p.required_state),
    ) {
        (Some(dim), Some(req)) => (dim, req),
        _ => return false,
    };
    if let Some(goal) = goals.iter().find(|g| g.id == p.target) {
        return goal_derived_state(goal, dim, derived) >= req;
    }
    derived
        .iter()
        .any(|d| d.content_id == p.target && d.dimension == dim && d.state >= req)
}

/// True when a goal still has a hard prerequisite the learner has not met.
pub(crate) fn goal_is_locked(
    goal: &PackGoal,
    goals: &[PackGoal],
    derived: &[lts_learner_model::DerivedMastery],
) -> bool {
    goal.prerequisites
        .iter()
        .any(|p| p.strength == "hard" && !prereq_satisfied(p, goals, derived))
}

/// SESSION-SEQUENCE-001 (owner phone dogfood 2026-11-21): true when the
/// unit's own goal still has an unsatisfied HARD prerequisite that names
/// another goal in the map — the shape the reference packs use for their
/// band ladders (B2 goals gated at `independent` on B1 goals, …).
///
/// Prerequisite edges that target CONTENT deliberately do not lock NEW
/// seeding: those edges already gate the goal-path progression stream via
/// `goal_is_locked`/`prereq_satisfied`, and NEW seeding is precisely the
/// route that introduces that content — locking it out here would deadlock
/// the pack against itself. Only goal→goal edges can order the ladder
/// without circularity (the pack validator refuses prerequisite cycles),
/// because an upstream goal's evidence arrives through its own units'
/// content, which the same rule unlocks rung by rung. A unit with an EMPTY
/// goal (fixture packs without a ladder) is not locked by this rule — that
/// is the escape hatch K-70's fixtures rest on. A unit whose goal_id is
/// NON-empty but absent from a non-empty goal map fails CLOSED (takeover
/// run 2026-11-22): the ladder is the band authority, so a unit the ladder
/// does not declare has no proven band position and must not seed.
pub(crate) fn unit_goal_locked(
    unit: &PackUnit,
    goals: &[PackGoal],
    derived: &[lts_learner_model::DerivedMastery],
) -> bool {
    if goals.is_empty() || unit.goal_id.is_empty() {
        return false;
    }
    let Some(goal) = goals.iter().find(|g| g.id == unit.goal_id) else {
        // SESSION-SEQUENCE-001 takeover: fail-CLOSED (see doc above).
        return true;
    };
    goal.prerequisites.iter().any(|p| {
        p.strength == "hard"
            && goals.iter().any(|g| g.id == p.target)
            && !prereq_satisfied(p, goals, derived)
    })
}

/// SESSION-SEQUENCE-001: the content ids the pack's goal graph locks out
/// of the NEW-material pool. The exclusion is EXCLUSIVE, not union like
/// the `requires_unit` phase gate: a content id is locked only when at
/// least one unit references it AND every unit that references it is
/// goal-locked. A word taught by any unlocked unit stays eligible (shared
/// words like `ru.lex.everyday.eto` never disappear). Takeover addendum
/// (2026-11-22, measured on installed ru 0.4.6): lexicon entries NO unit
/// references have no ladder position at all — `ru.lex.argue.kontrargument`
/// is a B2 word the pack ships in the lexicon that zero units claim, and it
/// seeded into day-one plans through precisely this blind spot. In a pack
/// that declares a goal ladder the RAW seeding streams therefore fail such
/// entries CLOSED (applied where the streams run): ORPHAN-CONTENT-001
/// extended the takeover's lexicon-only rule to the CONTRAST and SENTENCE
/// streams too, after measurement showed all 8 RU phonology contrasts and
/// 161/945 RU sentences sat in exactly the same blind spot (a1:24, a2:27,
/// b1:30, b2:40, cp:40). The goal-path stream needs no such rule — its
/// items come from the ladder itself.
pub(crate) fn goal_locked_new_content(
    units: &[PackUnit],
    goals: &[PackGoal],
    derived: &[lts_learner_model::DerivedMastery],
) -> std::collections::HashSet<String> {
    if goals.is_empty() {
        return Default::default();
    }
    let mut unlocked_refs: std::collections::HashSet<&str> = std::collections::HashSet::new();
    let mut locked_units: Vec<&PackUnit> = Vec::new();
    for unit in units {
        if unit_goal_locked(unit, goals, derived) {
            locked_units.push(unit);
        } else {
            for act in &unit.activities {
                for c in &act.content_refs {
                    unlocked_refs.insert(c.as_str());
                }
            }
        }
    }
    let mut locked = std::collections::HashSet::new();
    for unit in locked_units {
        for act in &unit.activities {
            for c in &act.content_refs {
                if !unlocked_refs.contains(c.as_str()) {
                    locked.insert(c.clone());
                }
            }
        }
    }
    locked
}

/// SESSION-SEQUENCE-001: the pack's goal map, cached per immutable version
/// root exactly like `pack_units`/`LEXICON_CACHE` (a version directory
/// never changes under a running app). Shard-safe: reads go through
/// `pack_goal_files`, so a pack split across goal files is fully loaded.
pub(crate) static PACK_GOALS_CACHE: std::sync::LazyLock<
    std::sync::Mutex<std::collections::HashMap<PathBuf, std::sync::Arc<Vec<PackGoal>>>>,
> = std::sync::LazyLock::new(|| std::sync::Mutex::new(Default::default()));

pub(crate) fn pack_goals(root: &Path) -> std::sync::Arc<Vec<PackGoal>> {
    crate::packcache::cached(&PACK_GOALS_CACHE, root, || {
        let mut goals: Vec<PackGoal> = Vec::new();
        for path in pack_goal_files(root) {
            let Ok(text) = std::fs::read_to_string(&path) else {
                continue;
            };
            if let Ok(doc) = serde_yaml::from_str::<PackGoals>(&text) {
                goals.extend(doc.goals);
            }
        }
        Ok(std::sync::Arc::new(goals))
    })
    .expect("the goal scan skips malformed files and cannot fail")
}

#[cfg(test)]
mod tests {
    use super::*;

    /// sweep-profile-import-path: containment decided without any pack
    /// install, so it runs even where generated pack audio is absent
    /// (unlike the full restore journey test above).
    #[test]
    fn profile_import_path_must_live_inside_the_data_dir() {
        let data = tempfile::tempdir().unwrap();
        std::fs::create_dir_all(data.path().join("exports")).unwrap();
        let inside = data.path().join("exports/backup.json");
        std::fs::write(&inside, "{}").unwrap();
        assert!(resolve_bundle_path(data.path(), inside.to_str().unwrap()).is_ok());

        let elsewhere = tempfile::tempdir().unwrap();
        let outside = elsewhere.path().join("evil.json");
        std::fs::write(&outside, "{}").unwrap();
        let err = resolve_bundle_path(data.path(), outside.to_str().unwrap()).unwrap_err();
        assert!(err.contains("outside the app data directory"), "{err}");

        // A symlink planted inside the data dir canonicalizes outside:
        // the prefix check sees the target, not the link location.
        #[cfg(unix)]
        {
            let link = data.path().join("exports/link.json");
            std::os::unix::fs::symlink(&outside, &link).unwrap();
            let err = resolve_bundle_path(data.path(), link.to_str().unwrap()).unwrap_err();
            assert!(err.contains("outside the app data directory"), "{err}");
        }

        // A never-existing path says so (canonicalize), before any read.
        assert!(resolve_bundle_path(data.path(), "/nonexistent/nope.json").is_err());
    }
}
