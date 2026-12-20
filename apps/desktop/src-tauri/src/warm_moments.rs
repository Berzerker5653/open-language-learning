//! The WARM-MOMENTS-001 gentle-facts wire carved out of lib.rs
//! (SPLIT-RUST-LIBRS-001 slice K): two engine-owned durable counts -
//! DISTINCT graded-evidence days and done non-capstone path nodes -
//! behind the learning_facts command. Pure move - only the 'pub(crate)'
//! visibility the module boundary requires was added (2 fn signatures,
//! 1 struct decl, 2 field lines; ONE sanctioned rustfmt re-wrap at
//! learning_facts_at, whose prefixed signature measures 101 chars over
//! the 100-char max_width - the slice G/I pattern, body byte-identical).
//! The stay-side call coupling is legal as-is: unit_path_at is pub(crate)
//! in pathview.rs and reaches this module through the crate-root glob.
//! lib.rs keeps `mod warm_moments;` + a pub(crate) re-export so the
//! lts_command_table! entry and the tests-mod `use super::*` resolve
//! unchanged.

use crate::{data_dir, unit_path_at};
use serde::Serialize;
use std::path::Path;

// ---------------------------------------------------------------------------
// WARM-MOMENTS-001 (ADR-0002 amendment, calm-but-warm): the gentle-facts
// wire. Two durable counts, engine-owned like every other number the UI
// renders: `days_active` is DISTINCT calendar dates holding graded evidence
// (arithmetic over recorded history — no adjacency, no reset, so it is a
// memory, not a streak), and `units_done` counts done path nodes that are
// NOT capstone checkpoints (a checkpoint is a checkpoint, never a unit —
// the section counter's honesty rule). `time learned` is deliberately NOT
// wired: per-session wall time is never persisted, and an estimate would
// invent a number the engine cannot support.
// ---------------------------------------------------------------------------

#[derive(Serialize, PartialEq, Debug)]
pub(crate) struct LearningFactsView {
    pub(crate) days_active: u32,
    pub(crate) units_done: u32,
}

pub(crate) fn learning_facts_at(
    data: &Path,
    profile_id: &str,
) -> Result<LearningFactsView, String> {
    let store = lts_storage::Store::open(data.join("profiles.db")).map_err(|e| e.to_string())?;
    // The canonical RFC 3339 UTC shape the storage write boundary enforces
    // makes the leading YYYY-MM-DD the honest day key (same key the
    // activity calendar already groups on). A very old `since` = "all
    // history"; these counts never look forward or reset.
    let days_active = store
        .evidence_event_days(profile_id, "0000-01-01T00:00:00Z")
        .map_err(|e| e.to_string())?
        .len() as u32;
    let units_done = unit_path_at(data, profile_id)?
        .iter()
        .filter(|n| n.done && n.kind != "capstone")
        .count() as u32;
    Ok(LearningFactsView {
        days_active,
        units_done,
    })
}

#[tauri::command]
pub(crate) async fn learning_facts(profile_id: String) -> Result<LearningFactsView, String> {
    tauri::async_runtime::spawn_blocking(move || learning_facts_at(&data_dir(), &profile_id))
        .await
        .map_err(|e| format!("learning-facts failed: {e}"))?
}
