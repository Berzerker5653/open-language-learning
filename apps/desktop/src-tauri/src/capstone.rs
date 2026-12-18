//! The UNIT-CAPSTONE-001 section-capstone surface carved out of lib.rs
//! (SPLIT-RUST-LIBRS-001 slice F): the section review node - the recall
//! pool, the deterministic selection, the gate math, the plan + complete
//! commands, and the section-key contract (band_key) they share. Pure
//! move - only the 'pub(crate)' visibility the module boundary requires
//! was added. lib.rs keeps `mod capstone;` + a pub(crate) re-export so
//! every bare reference and the tests-mod `use super::*` resolve unchanged.

use crate::ctx::PACK_NOT_INSTALLED;
use crate::{
    PackUnit, PlanItemView, PlanView, data_dir, fnv1a, lexicon_entries, now_secs, orth_entries,
    pack_goals, pack_units, rfc3339_utc,
};
use serde::Serialize;
use std::path::Path;

// ---------------------------------------------------------------------------
// UNIT-CAPSTONE-001 (PROGRESSION-UX-AUDIT-2026-11-22 §B8, the B8-lite
// "ship now" row): every section of the journey ends with ONE capstone
// review node — a mixed recall of the section's letters and words, the
// Busuu Checkpoint / Rosetta Milestone / HelloChinese Pit Stop pattern.
// It unlocks only after every unit of its section is done, and passing it
// flips the section header counter's last slot. Pedagogy, not
// gamification: no XP, no celebration copy, no badges — the counter and
// plain honest words carry the signal (ADR-0002 posture, owner stance
// pending the ADR amendment). Frozen contract:
// state/notes/UNIT-CAPSTONE-001.md.
// ---------------------------------------------------------------------------

/// The review runs at most this many items from the section's recall pool
/// (letters and words interleaved); the engine prices each at 30 s, so a
/// full capstone is an ~8-minute sitting on the biggest sections.
const CAPSTONE_ITEM_CAP: usize = 16;
const CAPSTONE_ITEM_SECONDS: u32 = 30;

/// The section key the capstone synthesizer and the frontend's
/// `pathSections` (PATH-SECTIONS-DEDUP-001) agree on: the pack's band
/// string trimmed and lower-cased, `other` when the unit's goal declares
/// no band. Capstones group into the SAME sections the UI renders.
pub(crate) fn band_key(band: Option<&str>) -> String {
    match band.map(str::trim).filter(|b| !b.is_empty()) {
        Some(b) => b.to_lowercase(),
        None => "other".to_string(),
    }
}

/// The recall pool of a section: the content refs its rendered units
/// schedule that the existing graded runners can serve WITHOUT audio or
/// ASR — `orth` letters (the orthography-recognition runner) and `lex`
/// words (the recall-meaning runner). Sentence, grammar and journey refs
/// are not directly recallable by any runner, so they never join the
/// pool: the capstone recalls LETTERS and WORDS, per the card. Deduped
/// and sorted by id — never file order, never the clock.
pub(crate) fn capstone_pool(section_units: &[&PackUnit]) -> (Vec<String>, Vec<String>) {
    let mut letters: std::collections::HashSet<&str> = Default::default();
    let mut words: std::collections::HashSet<&str> = Default::default();
    for unit in section_units {
        for activity in &unit.activities {
            for r in &activity.content_refs {
                match r.split('.').nth(1) {
                    Some("orth") => {
                        letters.insert(r.as_str());
                    }
                    Some("lex") => {
                        words.insert(r.as_str());
                    }
                    _ => {}
                }
            }
        }
    }
    let mut letters: Vec<String> = letters.into_iter().map(String::from).collect();
    let mut words: Vec<String> = words.into_iter().map(String::from).collect();
    letters.sort();
    words.sort();
    (letters, words)
}

/// The deterministic mixed-recall selection: letters and words interleave
/// LETTERS-FIRST (the section is taught letters-then-words; the review
/// recalls in the taught direction), and when one side runs out the other
/// continues. Sorted ids, no clock, no profile salt — the same section
/// serves the same review every time, which is what lets
/// `capstone_complete` re-derive engine-side the exact items the session
/// ran. The UI never claims scores; the engine recomputes them.
fn capstone_select(letters: &[String], words: &[String]) -> Vec<(String, &'static str)> {
    let mut out = Vec::new();
    let (mut li, mut wi) = (0usize, 0usize);
    while out.len() < CAPSTONE_ITEM_CAP && (li < letters.len() || wi < words.len()) {
        if li < letters.len() {
            out.push((letters[li].clone(), "orthography-recognition"));
            li += 1;
            if out.len() >= CAPSTONE_ITEM_CAP {
                break;
            }
        }
        if wi < words.len() {
            out.push((words[wi].clone(), "recall-meaning"));
            wi += 1;
        }
    }
    out
}

/// The section gate math for `capstone_complete`: pools of four or more
/// need 80 percent recalled (the Busuu-style checkpoint bar); smaller
/// pools — tiny custom-pack sections — need a clean sweep, because 3 out
/// of 4 is 75 percent and would silently round under the bar.
pub(crate) fn capstone_passes(items: usize, correct: usize) -> bool {
    if items >= 4 {
        correct * 5 >= items * 4
    } else {
        correct == items
    }
}

/// UNIT-CAPSTONE-001: the section review session, built from the pack's
/// own pool — same PlanView shape the Today plan rides, so the existing
/// session runner, runner screens and grading path serve the capstone
/// with zero new UI machinery. `reason: "capstone"` names itself honestly
/// (kind stays `review` — this is maintenance recall, not new material).
pub(crate) fn capstone_plan_at(
    data: &Path,
    _profile_id: &str,
    pack_id: &str,
    band: &str,
) -> Result<PlanView, String> {
    let version = lts_langpack::archive::current_version(pack_id, &data.join("packs"))
        .ok_or(PACK_NOT_INSTALLED)?;
    let root = data.join("packs").join(pack_id).join(&version);
    let units = pack_units(&root);
    let goals = pack_goals(&root);
    let key = band_key(Some(band));
    let section_units: Vec<&PackUnit> = units
        .iter()
        .filter(|u| {
            let has_refs = u.activities.iter().any(|a| !a.content_refs.is_empty());
            has_refs
                && band_key(
                    goals
                        .iter()
                        .find(|g| g.id == u.goal_id)
                        .and_then(|g| g.band.as_deref()),
                ) == key
        })
        .collect();
    let (letters, words) = capstone_pool(&section_units);
    let selected = capstone_select(&letters, &words);
    if selected.is_empty() {
        return Err("this section has no directly recallable letters or words".into());
    }
    // Display info for the runner previews, from the pack's own records
    // (never invented): words show their surface + gloss, letters their
    // symbol + reading.
    let mut surface_of: std::collections::HashMap<String, (String, Option<String>)> =
        Default::default();
    if let Ok(entries) = lexicon_entries(data, pack_id, &version) {
        for e in entries {
            surface_of
                .entry(e.id.clone())
                .or_insert((e.surface.clone(), Some(e.gloss.clone())));
        }
    }
    if let Ok(entries) = orth_entries(data, pack_id, &version) {
        for e in entries.iter() {
            surface_of
                .entry(e.id.clone())
                .or_insert((e.symbol.clone(), Some(e.reading.clone())));
        }
    }
    let items: Vec<PlanItemView> = selected
        .into_iter()
        .map(|(content_id, dim)| {
            let (surface, gloss) = surface_of
                .get(&content_id)
                .cloned()
                .unwrap_or_else(|| (String::new(), None));
            PlanItemView {
                item_id: format!("{content_id}#{dim}"),
                content_id: content_id.clone(),
                modality: dim,
                reason: "capstone",
                kind: "review",
                est_seconds: CAPSTONE_ITEM_SECONDS,
                surface: if surface.is_empty() {
                    None
                } else {
                    Some(surface)
                },
                gloss,
            }
        })
        .collect();
    let total_seconds = CAPSTONE_ITEM_SECONDS * items.len() as u32;
    Ok(PlanView {
        items,
        total_seconds,
        budget_minutes: total_seconds.div_ceil(60),
        seed: fnv1a(&format!("capstone:{pack_id}:{key}")),
        planner_version: "capstone-1".into(),
    })
}

#[tauri::command]
pub(crate) async fn capstone_plan(
    profile_id: String,
    pack_id: String,
    band: String,
) -> Result<PlanView, String> {
    tauri::async_runtime::spawn_blocking(move || {
        capstone_plan_at(&data_dir(), &profile_id, &pack_id, &band)
    })
    .await
    .map_err(|e| format!("capstone-plan failed: {e}"))?
}

/// Honest end-of-review facts the path renders: never a score claim from
/// the UI, always recomputed from the attempt-grouped evidence the
/// practice submit path already wrote.
#[derive(Serialize)]
pub(crate) struct CapstoneResultView {
    pub(crate) passed: bool,
    pub(crate) items: usize,
    pub(crate) correct: usize,
}

/// Close a section review: re-derive the selection, count every selected
/// item the learner recalled (an evidence event with attempt group
/// `<session>:<content_id>` scored Correct), record the attempt — pass
/// OR fail, honestly — and report the gate. Only a COMPLETED session
/// lands here: stopping mid-review records nothing.
pub(crate) fn capstone_complete_at(
    data: &Path,
    profile_id: &str,
    pack_id: &str,
    band: &str,
    session_id: &str,
) -> Result<CapstoneResultView, String> {
    let plan = capstone_plan_at(data, profile_id, pack_id, band)?;
    let items = plan.items.len();
    let store = lts_storage::Store::open(data.join("profiles.db")).map_err(|e| e.to_string())?;
    let events = store
        .evidence_for_profile(profile_id)
        .map_err(|e| e.to_string())?;
    let correct = plan
        .items
        .iter()
        .filter(|item| {
            let group = format!("{session_id}:{}", item.content_id);
            events.iter().any(|e| {
                e.attempt_group_id.as_deref() == Some(group.as_str())
                    && e.score == Some(lts_domain::Score::Correct)
            })
        })
        .count();
    let passed = capstone_passes(items, correct);
    let now = now_secs();
    let at = rfc3339_utc(now);
    let key = band_key(Some(band));
    store
        .record_capstone_attempt(
            profile_id,
            &lts_storage::NewCapstoneAttempt {
                pack_id,
                band: &key,
                session_id,
                items: items as i64,
                correct: correct as i64,
                passed,
                occurred_at: &at,
            },
        )
        .map_err(|e| e.to_string())?;
    Ok(CapstoneResultView {
        passed,
        items,
        correct,
    })
}

#[tauri::command]
pub(crate) async fn capstone_complete(
    profile_id: String,
    pack_id: String,
    band: String,
    session_id: String,
) -> Result<CapstoneResultView, String> {
    tauri::async_runtime::spawn_blocking(move || {
        capstone_complete_at(&data_dir(), &profile_id, &pack_id, &band, &session_id)
    })
    .await
    .map_err(|e| format!("capstone-complete failed: {e}"))?
}
