//! The PROGRESS-STATS-001 memory stats strip carved out of lib.rs
//! (SPLIT-RUST-LIBRS-001 slice H): the profile's own scheduler + evidence
//! instrument - due-today count, engine-priced est minutes, per-band
//! retention, and the 12-week activity calendar - plus the memory_stats
//! command. Pure move - only the 'pub(crate)' visibility the module
//! boundary requires was added (2 fn signatures, 3 struct decls, 7 field
//! lines; BandRetention.band/.scheduled_items stay private: consumed
//! only inside the moved section). lib.rs keeps `mod stats;` + a
//! pub(crate) re-export so every bare reference and the tests-mod
//! `use super::*` resolve unchanged.

use crate::{PackGoals, band_sort_key, data_dir, now_secs, pack_goal_files, rfc3339_utc};
use serde::Serialize;
use std::path::Path;

// ---------------------------------------------------------------------------
// PROGRESS-STATS-001 (market audit U7/U14): the memory stats strip.
// Everything below is this profile's OWN local scheduler and evidence data
// (n=1): an instrument the learner reads about their own memory, never a
// grade, certificate, or comparison to anyone else.
// ---------------------------------------------------------------------------

#[derive(Serialize, Debug)]
pub(crate) struct BandRetention {
    /// CEFR-style band label from the pack's own goal files.
    band: String,
    /// Mean current retrievability (FSRS formula) of the scheduled items in
    /// this band, 0-100. None when nothing in the band is scheduled yet —
    /// the strip then says there is no memory data, rather than 0%.
    pub(crate) retention_pct: Option<u32>,
    scheduled_items: usize,
}

#[derive(Serialize, Debug)]
pub(crate) struct ActivityDay {
    /// UTC calendar day, `YYYY-MM-DD`.
    pub(crate) date: String,
    pub(crate) events: usize,
}

#[derive(Serialize, Debug)]
pub(crate) struct MemoryStats {
    pub(crate) due_today: usize,
    /// Engine's own per-review price (PlannerConfig::review_seconds),
    /// rounded up to whole minutes. 0 when nothing is due — the UI then
    /// shows no time figure at all.
    pub(crate) est_minutes: u32,
    pub(crate) band_retention: Vec<BandRetention>,
    /// Evidence events per UTC day over the last 12 weeks; days with no
    /// events are simply absent (the calendar renders them empty).
    pub(crate) activity_days: Vec<ActivityDay>,
}

pub(crate) fn memory_stats_at(data: &Path, profile_id: &str) -> Result<MemoryStats, String> {
    let store = lts_storage::Store::open(data.join("profiles.db")).map_err(|e| e.to_string())?;
    let now = now_secs();
    let now_rfc = rfc3339_utc(now);
    // "Due today" is everything scheduled up to the end of today (UTC) —
    // the scheduler's own due_at values, in the canonical shape its write
    // boundary enforces, so the text comparison is a true time comparison.
    let end_of_today = format!("{}T23:59:59Z", &now_rfc[..10]);
    let mut due_today = 0usize;
    for scheduler in [lts_scheduler::SPIKE_VERSION, lts_scheduler::MINED_SCHEDULER] {
        due_today += store
            .due_items(profile_id, scheduler, &end_of_today)
            .map_err(|e| e.to_string())?
            .len();
    }
    let review_seconds = lts_scheduler::planner::PlannerConfig::default().review_seconds;
    let est_minutes = ((due_today as u64) * u64::from(review_seconds)).div_ceil(60) as u32;

    // Retention per band: the scheduler's per-item FSRS state, averaged
    // over the concepts each band's goals declare. Only rows whose params
    // parse as the spike scheduler's item state count; anything else stays
    // out rather than being guessed at.
    let spike_states: Vec<(String, lts_scheduler::fsrs::ItemState)> = store
        .scheduler_state(profile_id)
        .map_err(|e| e.to_string())?
        .into_iter()
        .filter(|r| r.scheduler == lts_scheduler::SPIKE_VERSION)
        .filter_map(|r| {
            serde_json::from_str::<lts_scheduler::fsrs::ItemState>(&r.params_json)
                .ok()
                .map(|s| (r.item_id, s))
        })
        .collect();
    let packs_root = data.join("packs");
    let mut bands: Vec<(String, std::collections::HashSet<String>)> = Vec::new();
    for (pack_id, _) in store
        .selected_packs(profile_id)
        .map_err(|e| e.to_string())?
    {
        let Some(version) = lts_langpack::archive::current_version(&pack_id, &packs_root) else {
            continue;
        };
        let root = packs_root.join(&pack_id).join(&version);
        for path in pack_goal_files(&root) {
            let Ok(text) = std::fs::read_to_string(&path) else {
                continue;
            };
            let Ok(goals) = serde_yaml::from_str::<PackGoals>(&text) else {
                continue;
            };
            for goal in goals.goals {
                let band = goal.band.clone().unwrap_or_else(|| "other".into());
                if !bands.iter().any(|(b, _)| *b == band) {
                    bands.push((band.clone(), std::collections::HashSet::new()));
                }
                let set = &mut bands.iter_mut().find(|(b, _)| *b == band).unwrap().1;
                set.extend(goal.required_concepts.iter().cloned());
            }
        }
    }
    bands.sort_by_key(|a| band_sort_key(Some(&a.0)));
    let spike = lts_scheduler::FsrsSpike {
        w: lts_scheduler::fsrs::DEFAULT_W,
        request_ret: lts_scheduler::fsrs::DEFAULT_REQUEST_RET,
    };
    let band_retention = bands
        .into_iter()
        .map(|(band, concepts)| {
            let hits: Vec<f64> = spike_states
                .iter()
                .filter(|(id, _)| concepts.contains(id))
                .map(|(_, st)| lts_scheduler::Scheduler::retrievability(&spike, st, now as i64))
                .collect();
            BandRetention {
                band,
                scheduled_items: hits.len(),
                retention_pct: (!hits.is_empty()).then(|| {
                    ((hits.iter().sum::<f64>() / hits.len() as f64) * 100.0).round() as u32
                }),
            }
        })
        .collect();

    let since = rfc3339_utc(now - 83 * 86_400);
    let activity_days = store
        .evidence_event_days(profile_id, &since)
        .map_err(|e| e.to_string())?
        .into_iter()
        .map(|(date, events)| ActivityDay { date, events })
        .collect();

    Ok(MemoryStats {
        due_today,
        est_minutes,
        band_retention,
        activity_days,
    })
}

#[tauri::command]
pub(crate) async fn memory_stats(profile_id: String) -> Result<MemoryStats, String> {
    tauri::async_runtime::spawn_blocking(move || memory_stats_at(&data_dir(), &profile_id))
        .await
        .map_err(|e| format!("memory-stats failed: {e}"))?
}
