//! The community-language-pack catalog surface carved out of lib.rs
//! (SPLIT-RUST-LIBRS-001 slice D): the GitHub-release catalog browse +
//! install/cancel commands, the local .lpk import, the installed/active/
//! switch pack commands, and the profile-lifecycle commands that share
//! the section's banner range (measured: the profile commands live
//! physically inside the catalog banner range; the banner range is the
//! move unit). Pure move - only the 'pub(crate)' visibility the module
//! boundary requires was added. lib.rs keeps `mod catalog;` + a
//! pub(crate) re-export so every bare reference and the tests-mod
//! `use super::*` resolve unchanged.

use crate::ctx::PACK_NOT_INSTALLED;
use crate::{
    PackGoals, band_sort_key, data_dir, now_secs, pack_goal_files, packs, progress, rfc3339_utc,
};
use serde::Serialize;
use std::path::Path;

// ---------------------------------------------------------------------------
// Community language packs: GitHub-release catalog + local import
// ---------------------------------------------------------------------------

#[derive(Serialize)]
pub(crate) struct CatalogResponse {
    pub(crate) entries: Vec<packs::CatalogView>,
    pub(crate) status: String,
}

/// Browse the maintained community catalog (GitHub release assets).
/// Falls back to the last good cached copy when offline.
#[tauri::command]
pub(crate) async fn catalog_packs() -> CatalogResponse {
    match tauri::async_runtime::spawn_blocking(|| packs::catalog_view(&data_dir())).await {
        Ok((entries, status)) => CatalogResponse { entries, status },
        Err(e) => {
            eprintln!("catalog_packs failed: {e}");
            CatalogResponse {
                entries: Vec::new(),
                status: "failed".to_string(),
            }
        }
    }
}

/// INSTALL-UX-001: in-flight catalog installs, keyed by pack id. The only
/// thing the UI may use to interrupt an install is this shared flag, set by
/// `cancel_pack_install`; no partial state ever crosses IPC.
pub(crate) static INSTALL_CANCEL: std::sync::OnceLock<
    std::sync::Mutex<
        std::collections::HashMap<String, std::sync::Arc<std::sync::atomic::AtomicBool>>,
    >,
> = std::sync::OnceLock::new();

pub(crate) fn install_cancel_registry() -> &'static std::sync::Mutex<
    std::collections::HashMap<String, std::sync::Arc<std::sync::atomic::AtomicBool>>,
> {
    INSTALL_CANCEL.get_or_init(Default::default)
}

/// Cancel a running catalog install. Returns whether an install of that pack
/// was actually in flight; the flag stops the download at the next byte
/// boundary and the install before it verifies or unpacks. A cancelled
/// install records nothing — the next attempt downloads again from the start,
/// because partial-byte resume is not implemented and not pretended to be.
#[tauri::command]
pub(crate) fn cancel_pack_install(pack_id: String) -> bool {
    use std::sync::atomic::Ordering;
    let Ok(installs) = install_cancel_registry().lock() else {
        return false;
    };
    match installs.get(&pack_id) {
        Some(flag) => {
            flag.store(true, Ordering::Relaxed);
            true
        }
        None => false,
    }
}

#[tauri::command]
pub(crate) async fn install_catalog_pack(
    pack_id: String,
    app: tauri::AppHandle,
) -> Result<packs::InstallResult, String> {
    use std::sync::Arc;
    use std::sync::atomic::AtomicBool;
    let flag = Arc::new(AtomicBool::new(false));
    let registered = pack_id.clone();
    if let Ok(mut m) = install_cancel_registry().lock() {
        m.insert(registered.clone(), flag.clone());
    }
    let joined = tauri::async_runtime::spawn_blocking(move || {
        packs::install_from_catalog_report(&data_dir(), &pack_id, progress::reporter(&app), &flag)
    })
    .await
    .map_err(|e| format!("install-catalog-pack failed: {e}"));
    // Deregister on every path: a stale flag would silently cancel the
    // learner's next install of the same pack.
    if let Ok(mut m) = install_cancel_registry().lock() {
        m.remove(&registered);
    }
    joined?
}

/// Import a locally supplied .lpk archive (contents cross IPC as base64;
/// filesystem paths never do).
#[tauri::command]
pub(crate) async fn import_pack(
    data_b64: String,
    app: tauri::AppHandle,
) -> Result<packs::InstalledPack, String> {
    tauri::async_runtime::spawn_blocking(move || {
        packs::import_pack_b64_report(&data_dir(), &data_b64, progress::reporter(&app))
    })
    .await
    .map_err(|e| format!("import-pack failed: {e}"))?
}

#[tauri::command]
pub(crate) fn installed_packs() -> Vec<packs::InstalledPack> {
    packs::installed_packs(&data_dir())
}

#[tauri::command]
pub(crate) fn active_pack(profile_id: String) -> Result<Vec<String>, String> {
    packs::active_pack(&data_dir(), &profile_id)
}

/// Switch the language being learned. The app's own display language is
/// a separate concern and is unaffected.
#[tauri::command]
pub(crate) fn switch_pack(profile_id: String, pack_id: String) -> Result<(), String> {
    packs::switch_pack(&data_dir(), &profile_id, &pack_id)
}

#[derive(Debug, Serialize)]
pub(crate) struct ProfileInfo {
    pub(crate) id: String,
    pub(crate) display_name: String,
    // UI-HYGIENE-001 (market audit U13): the chooser renders one aligned
    // card per real profile, so the listing carries the pack it studies,
    // that pack's entry band, the due count, and the last studied stamp.
    // A failed sub-read yields None (the card omits that line) — the
    // chooser never invents a state the engine could not read.
    pub(crate) pack: Option<String>,
    pub(crate) band: Option<String>,
    pub(crate) due_count: Option<usize>,
    pub(crate) last_studied: Option<String>,
    pub(crate) hidden: bool,
}

/// Create the local profile (no account).
pub(crate) fn create_local_profile(data: &Path, display_name: &str) -> Result<ProfileInfo, String> {
    let store = lts_storage::Store::open(data.join("profiles.db")).map_err(|e| e.to_string())?;
    let profile = store
        .create_profile(display_name, &rfc3339_utc(now_secs()))
        .map_err(|e| e.to_string())?;
    Ok(ProfileInfo {
        id: profile.id,
        display_name: profile.display_name,
        pack: None,
        band: None,
        due_count: None,
        last_studied: None,
        hidden: profile.hidden,
    })
}

#[tauri::command]
pub(crate) fn create_profile(display_name: String) -> Result<ProfileInfo, String> {
    create_local_profile(&data_dir(), &display_name)
}

/// K-05: profiles already on this device, for the resume-at-launch
/// picker. Restart must never re-run onboarding for an existing user.
pub(crate) fn list_profiles_at(data: &Path) -> Result<Vec<ProfileInfo>, String> {
    let store = lts_storage::Store::open(data.join("profiles.db")).map_err(|e| e.to_string())?;
    let profiles = store.list_profiles().map_err(|e| e.to_string())?;
    let now_rfc = rfc3339_utc(now_secs());
    let installed = packs::installed_packs(data);
    let packs_root = data.join("packs");
    Ok(profiles
        .into_iter()
        .map(|p| {
            let selected = store.selected_packs(&p.id).unwrap_or_default();
            let (pack, band) = selected
                .first()
                .map(|(pack_id, version)| {
                    let name = installed
                        .iter()
                        .find(|i| &i.pack_id == pack_id && &i.version == version)
                        .map(|i| i.display_name.clone())
                        .or_else(|| {
                            installed
                                .iter()
                                .find(|i| &i.pack_id == pack_id)
                                .map(|i| i.display_name.clone())
                        });
                    let band = lts_langpack::archive::current_version(pack_id, &packs_root)
                        .and_then(|v| pack_entry_band(&packs_root.join(pack_id).join(v)));
                    (name, band)
                })
                .unwrap_or((None, None));
            let due_count = match store.due_items(&p.id, lts_scheduler::SPIKE_VERSION, &now_rfc) {
                Ok(spike) => store
                    .due_items(&p.id, lts_scheduler::MINED_SCHEDULER, &now_rfc)
                    .map(|mined| spike.len() + mined.len())
                    .ok(),
                Err(_) => None,
            };
            ProfileInfo {
                id: p.id.clone(),
                display_name: p.display_name,
                pack,
                band,
                due_count,
                last_studied: store.last_evidence_at(&p.id).ok().flatten(),
                hidden: p.hidden,
            }
        })
        .collect())
}

/// The lowest band the pack's own goal files declare, in ladder order —
/// the band a fresh learner in that pack starts in. Pack data only, no
/// mastery derivation: the chooser lists profiles cheaply.
pub(crate) fn pack_entry_band(root: &Path) -> Option<String> {
    let mut bands: Vec<String> = Vec::new();
    for path in pack_goal_files(root) {
        let Ok(text) = std::fs::read_to_string(&path) else {
            continue;
        };
        let Ok(parsed) = serde_yaml::from_str::<PackGoals>(&text) else {
            continue;
        };
        for g in parsed.goals {
            if let Some(b) = g.band {
                if !bands.contains(&b) {
                    bands.push(b);
                }
            }
        }
    }
    bands.sort_by_key(|b| band_sort_key(Some(b)));
    bands.into_iter().next()
}

#[tauri::command]
pub(crate) fn set_profile_hidden(profile_id: String, hidden: bool) -> Result<(), String> {
    let store =
        lts_storage::Store::open(data_dir().join("profiles.db")).map_err(|e| e.to_string())?;
    store
        .set_profile_hidden(&profile_id, hidden)
        .map_err(|e| e.to_string())
}

/// Validate a resume target before the UI commits to it.
pub(crate) fn resume_profile_at(data: &Path, profile_id: &str) -> Result<ProfileInfo, String> {
    let store = lts_storage::Store::open(data.join("profiles.db")).map_err(|e| e.to_string())?;
    let profile = store
        .list_profiles()
        .map_err(|e| e.to_string())?
        .into_iter()
        .find(|p| p.id == profile_id)
        .ok_or("unknown profile")?;
    Ok(ProfileInfo {
        id: profile.id.clone(),
        display_name: profile.display_name,
        pack: None,
        band: None,
        due_count: None,
        last_studied: None,
        hidden: profile.hidden,
    })
}

#[tauri::command]
pub(crate) fn list_profiles() -> Result<Vec<ProfileInfo>, String> {
    list_profiles_at(&data_dir())
}

#[tauri::command]
pub(crate) fn resume_profile(profile_id: String) -> Result<ProfileInfo, String> {
    resume_profile_at(&data_dir(), &profile_id)
}
/// Record which pack the profile studies plus the microphone decision.
/// Both are optional: `None` (owner 2026-10-12, "skip for now") finishes
/// setup with no active pack, which is a state the store and every
/// pack-scoped read already resolve to "nothing yet" — the learner picks
/// the language later from Settings. A pack that is named here must still
/// be installed, because an active pack the engine cannot read would
/// promise content that is not on the device.
pub(crate) fn finish_onboarding(
    data: &Path,
    profile_id: &str,
    pack_id: Option<&str>,
    mic_enabled: bool,
) -> Result<(), String> {
    let store = lts_storage::Store::open(data.join("profiles.db")).map_err(|e| e.to_string())?;
    if let Some(pack_id) = pack_id {
        let version = lts_langpack::archive::current_version(pack_id, &data.join("packs"))
            .ok_or_else(|| PACK_NOT_INSTALLED.to_string())?;
        store
            .set_active_pack(profile_id, pack_id, &version)
            .map_err(|e| e.to_string())?;
    }
    store
        .set_setting(
            profile_id,
            "microphone-enabled",
            &serde_json::json!(mic_enabled),
        )
        .map_err(|e| e.to_string())
}

#[tauri::command]
pub(crate) fn complete_onboarding(
    profile_id: String,
    pack_id: Option<String>,
    mic_enabled: bool,
) -> Result<(), String> {
    finish_onboarding(&data_dir(), &profile_id, pack_id.as_deref(), mic_enabled)
}
