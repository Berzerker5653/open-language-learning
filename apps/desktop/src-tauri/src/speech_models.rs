//! The SPEECH-003 model-manager layer carved out of lib.rs
//! (SPLIT-RUST-LIBRS-001 slice J): catalog listing, staged install, and
//! delete of versioned, checksummed, licensed speech models over the
//! `models` machinery. Pure move - only the 'pub(crate)' visibility the
//! module boundary requires was added (4 fn signatures; zero structs,
//! zero re-wraps: every prefixed line stays under the 100-char max_width
//! - the slice E/H predicted-empty pattern). lib.rs keeps
//! `mod speech_models;` + a pub(crate) re-export so the three
//! lts_command_table! entries, the serve.rs `crate::install_model_at`
//! route, and the tests-mod `use super::*` resolve unchanged.

use crate::{data_dir, models, now_secs, progress, rfc3339_utc};
use std::path::Path;

// ---------------------------------------------------------------------------
// SPEECH-003: model manager (versioned, checksummed, licensed, removable)
// ---------------------------------------------------------------------------

/// Catalog + install status. The base app ships zero models; speech
/// features report `missing` and stay recoverable (docs/05).
#[tauri::command]
pub(crate) async fn available_models() -> Vec<models::ModelStatus> {
    match tauri::async_runtime::spawn_blocking(|| models::model_status(&data_dir())).await {
        Ok(v) => v,
        Err(e) => {
            eprintln!("available_models failed: {e}");
            Vec::new()
        }
    }
}

/// Resolve a catalog id and install it, reporting each stage. Split from the
/// command so the rejection path is testable without a webview.
pub(crate) fn install_model_at(
    data: &Path,
    model_id: &str,
    report: impl FnMut(&progress::Progress),
) -> Result<models::InstalledRecord, String> {
    let entry = models::load_catalog_at(data)
        .models
        .into_iter()
        .find(|m| m.id == model_id)
        .ok_or("unknown model id")?;
    models::install_model_files_report(
        data,
        &entry,
        &rfc3339_utc(now_secs()),
        models::stream_download,
        report,
    )
}

#[tauri::command]
pub(crate) async fn install_model(
    model_id: String,
    app: tauri::AppHandle,
) -> Result<models::InstalledRecord, String> {
    tauri::async_runtime::spawn_blocking(move || {
        install_model_at(&data_dir(), &model_id, progress::reporter(&app))
    })
    .await
    .map_err(|e| format!("install-model failed: {e}"))?
}

#[tauri::command]
pub(crate) async fn delete_model(model_id: String) -> Result<(), String> {
    tauri::async_runtime::spawn_blocking(move || {
        let entry = models::load_catalog_at(&data_dir())
            .models
            .into_iter()
            .find(|m| m.id == model_id)
            .ok_or("unknown model id")?;
        models::delete_model(&data_dir(), &entry)
    })
    .await
    .map_err(|e| format!("delete-model failed: {e}"))?
}
