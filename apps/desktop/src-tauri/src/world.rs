//! The GAME-001 capability-driven world layer carved out of lib.rs
//! (SPLIT-RUST-LIBRS-001 slice I): pack-declared environments and the
//! world_state command - unlocks derive from capabilities only (ADR-0002:
//! no activity counts, dates, or streaks feed this path). Pure move -
//! only the 'pub(crate)' visibility the module boundary requires was
//! added (2 fn signatures, 2 struct decls, 6 field lines;
//! WorldEnvironment.display_name stays private: the stay-side tests never
//! read it). The world_state_at signature crosses the 100-char max_width
//! with the prefix (91 -> 102 chars), so rustfmt re-wraps that signature
//! only (body byte-identical - the slice-G pattern). lib.rs keeps
//! `mod world;` + a pub(crate) re-export so every bare reference and the
//! tests-mod `use super::*` resolve unchanged.

use crate::{data_dir, derive_pairs, dimension_kebab, lexicon_entries};
use crate::{now_secs, packcache, packs, rfc3339_utc};
use serde::Serialize;
use std::path::Path;

// ---------------------------------------------------------------------------
// GAME-001: capability-driven world layer. Unlocks come from derived
// capabilities only — no activity counts, dates, or streaks feed this
// path (ADR-0002). Pure logic; the UI may render nothing and the
// engine is unaffected.
// ---------------------------------------------------------------------------

/// The world layer for the learner's active pack (ADR-0018). Packs author
/// every environment; the engine ships none. Any resolution failure — no
/// active pack, no collection, unloadable pack — yields an empty world:
/// having no places to go is a normal state, not an error.
fn world_config_at(data: &Path, profile_id: &str) -> lts_world::WorldConfig {
    let empty = || lts_world::WorldConfig {
        environments: vec![],
        version: String::new(),
    };
    let Ok(active) = packs::active_pack(data, profile_id) else {
        return empty();
    };
    let Some(pack_id) = active.first() else {
        return empty();
    };
    let packs_root = data.join("packs");
    let Some(version) = lts_langpack::archive::current_version(pack_id, &packs_root) else {
        return empty();
    };
    // K-63: one parse per installed version; the Home world strip asks for the
    // same pack on every visit and the version directory never changes.
    let Ok(pack) = packcache::pack(&packs_root.join(pack_id).join(&version)) else {
        return empty();
    };
    lts_world::WorldConfig {
        environments: pack
            .environments()
            .into_iter()
            .map(|e| lts_world::Environment {
                id: e.id,
                display_name: e.display_name,
                requires: e
                    .requires
                    .into_iter()
                    .map(|r| lts_world::CapabilityRequirement {
                        content_id: r.content_id,
                        modality: r.modality,
                        min_state: r.min_state,
                    })
                    .collect(),
            })
            .collect(),
        version,
    }
}

#[derive(Serialize, PartialEq, Debug)]
pub(crate) struct WorldMissing {
    /// Raw content id of the driving item — carried on the wire for the
    /// word/goal card lookup, never rendered inline (U14 acceptance 2).
    pub(crate) target: String,
    pub(crate) modality: &'static str,
    /// The pack's own human label when the driving item lives in the active
    /// pack's lexicon; None means the engine could not resolve one and the
    /// UI falls back to the readable token segment.
    pub(crate) label: Option<String>,
}

#[derive(Serialize, PartialEq, Debug)]
pub(crate) struct WorldEnvironment {
    pub(crate) id: String,
    display_name: String,
    pub(crate) unlocked: bool,
    pub(crate) missing: Vec<WorldMissing>,
}

#[tauri::command]
pub(crate) fn world_state(profile_id: String) -> Result<Vec<WorldEnvironment>, String> {
    world_state_at(&data_dir(), &profile_id)
}

/// Human labels for the active pack's content, from its own lexicon
/// (PROGRESS-STATS-001 / U14): grows-with notes name the thing the learner
/// has to be able to do, not a raw id. An unreadable lexicon resolves to an
/// empty index — the UI then falls back to the token segment, never a
/// fabricated label.
fn pack_label_index(data: &Path, profile_id: &str) -> std::collections::HashMap<String, String> {
    let store = match lts_storage::Store::open(data.join("profiles.db")) {
        Ok(s) => s,
        Err(_) => return std::collections::HashMap::new(),
    };
    let packs_root = data.join("packs");
    let Some((pack_id, _)) = store
        .selected_packs(profile_id)
        .ok()
        .and_then(|v| v.first().cloned())
    else {
        return std::collections::HashMap::new();
    };
    let Some(version) = lts_langpack::archive::current_version(&pack_id, &packs_root) else {
        return std::collections::HashMap::new();
    };
    let entries = match lexicon_entries(data, &pack_id, &version) {
        Ok(e) => e,
        Err(_) => return std::collections::HashMap::new(),
    };
    entries
        .into_iter()
        .map(|e| (e.id.clone(), e.surface.clone()))
        .collect()
}

pub(crate) fn world_state_at(
    data: &Path,
    profile_id: &str,
) -> Result<Vec<WorldEnvironment>, String> {
    let store = lts_storage::Store::open(data.join("profiles.db")).map_err(|e| e.to_string())?;
    let derived = derive_pairs(&store, profile_id, &rfc3339_utc(now_secs()))?;
    let snapshot = lts_world::CapabilitySnapshot {
        states: derived
            .iter()
            .map(|d| ((d.content_id.clone(), d.dimension), d.state))
            .collect(),
    };
    let labels = pack_label_index(data, profile_id);
    Ok(
        lts_world::evaluate(&world_config_at(data, profile_id), &snapshot)
            .into_iter()
            .map(|e| WorldEnvironment {
                id: e.id,
                display_name: e.display_name,
                unlocked: e.unlocked,
                missing: e
                    .missing
                    .iter()
                    .map(|r| WorldMissing {
                        target: r.content_id.clone(),
                        modality: dimension_kebab(r.modality),
                        label: labels.get(&r.content_id).cloned(),
                    })
                    .collect(),
            })
            .collect(),
    )
}
