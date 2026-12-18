//! The PATH-VIEW-001 unit-path surface carved out of lib.rs
//! (SPLIT-RUST-LIBRS-001 slice E): the Today-tab unit path view - the
//! derived node-state struct, the node-kind census, the path builder, and
//! the path command that share the section's banner range. Pure move -
//! only the 'pub(crate)' visibility the module boundary requires was added.
//! lib.rs keeps `mod pathview;` + a pub(crate) re-export so every bare
//! reference and the tests-mod `use super::*` resolve unchanged.

use crate::{
    PackUnit, band_key, build_plan_view, capstone_pool, data_dir, derive_pairs, now_secs,
    pack_goals, pack_units, prereq_satisfied, rfc3339_utc, split_item_id, unit_gate_holds,
    unit_goal_locked,
};
use serde::Serialize;
use std::path::Path;

// ---------------------------------------------------------------------------
// PATH-VIEW-001 (state/notes/PROGRESS-PATH-DESIGN-001.md phase 1): the unit
// path the Today tab renders. VIEW ONLY — every node state is derived from
// machinery that already exists and no new engine: the SESSION-SEQUENCE-001
// gating predicates decide locked, evidence-derived mastery decides done,
// the plan decides current, and scheduler_state due rows decide review-due.
// `done` NEVER reads attendance, plan rows or confirmation marks: a unit is
// done only when EVERY content ref its activities schedule holds
// evidence-backed mastery at the `introduced` floor — the same state floor
// the pack's own phase gates speak (the Busuu distrust trap the design doc
// names).

#[derive(Serialize)]
pub(crate) struct UnitPathNodeView {
    pub(crate) pack_id: String,
    pub(crate) unit_id: String,
    pub(crate) title: String,
    pub(crate) summary: String,
    /// The band of the unit's own goal (the pack's ladder authority);
    /// None for a unit the goal map does not place (such a unit renders
    /// locked — see `unit_goal_locked` fail-closed).
    pub(crate) band: Option<String>,
    /// PATH-NODE-TYPES-001: what the unit TEACHES, for the node's center
    /// pictogram — `letters | listening | speaking | words`, derived by
    /// `unit_kind` from the unit's activity data only. `review` is
    /// deliberately absent: review-due is a STATE (the ring's own layer).
    pub(crate) kind: String,
    pub(crate) locked: bool,
    pub(crate) done: bool,
    /// Today's plan lives in this unit — the "you are here" pin.
    pub(crate) current: bool,
    /// PATH-VIEW-001: a DONE node whose unit holds due scheduler items —
    /// the "the path lights up again" signal the market research names as
    /// Duolingo's missing piece. Not raised while the unit is not done:
    /// its due items already ride the plan.
    pub(crate) review_due: bool,
    pub(crate) due_count: usize,
    /// PATH-VISUAL-001: the unit is STARTED but UNPROVEN — unlocked, not
    /// done, and the learner has met at least one of its refs (an evidence
    /// pair at any state, or a completed encounter row). The path renders
    /// this as a partially-filled ring so a pinned unit past a unit with
    /// real progress never reads as "0 done alongside a pin beyond it"
    /// (owner dogfood 2026-11-22 complaint 09b contradiction). Exposure
    /// opens this state; it NEVER closes the `done` gate — evidence still
    /// owns done (the PATH-VIEW-001 attendance red test stays true).
    pub(crate) in_progress: bool,
    /// PATH-VISUAL-001: EVIDENCE-BACKED proven refs (state >= introduced)
    /// over scheduled refs. The ring fill fraction rides these numbers;
    /// the section done-counter counts `done` only, never `refs_done`.
    pub(crate) refs_done: usize,
    pub(crate) refs_total: usize,
    /// "What unlocks this" in the pack's own words (goal descriptions,
    /// gating unit titles); never invented prose. None when unlocked.
    pub(crate) unlock_hint: Option<String>,
}

/// PATH-NODE-TYPES-001: the activity kind the path node's center
/// pictogram speaks — derived ONLY from what the unit's activities
/// schedule (never from title prose or unit-id words, the repo's
/// no-inference rule). Frozen contract in state/notes/PATH-NODE-TYPES-001.md:
/// - `letters`: the unit schedules orthography content — the content id's
///   namespace segment is `orth` (ru.orth.* Cyrillic, ja.orth.hira.* kana);
/// - `listening`/`speaking`: the unit is ORAL-DOMINANT — its oral
///   activities are at least as many as its reading/writing/interaction
///   ones, and the oral winner is the more frequent of the two;
/// - `words`: everything else, the honest default — one stray
///   listen-and-choose inside a print-dominant vocabulary unit never
///   relabels it "listening" (measured: 10 letters + 808 words on the RU
///   dev pack; the grammar lights up as packs add oral-dominant units).
///
/// `review` is deliberately NOT a kind: review-due is a state, rendered
/// by the state layer with its own caption (PATH-VIEW-001 precedent).
pub(crate) fn unit_kind(unit: &PackUnit) -> &'static str {
    let mut listening = 0usize;
    let mut speaking = 0usize;
    let mut print = 0usize;
    for activity in &unit.activities {
        // An orthography ref decides the kind outright, before any
        // modality census: the Cyrillic/kana ramps drill mostly
        // reading/writing, and they are still LETTERS units.
        if activity
            .content_refs
            .iter()
            .any(|r| r.split('.').nth(1) == Some("orth"))
        {
            return "letters";
        }
        match activity.modality.as_str() {
            "listening" => listening += 1,
            "speaking" => speaking += 1,
            _ => print += 1,
        }
    }
    let oral = listening + speaking;
    if oral > 0 && oral >= print {
        return if speaking > listening {
            "speaking"
        } else {
            "listening"
        };
    }
    "words"
}

pub(crate) fn unit_path_at(data: &Path, profile_id: &str) -> Result<Vec<UnitPathNodeView>, String> {
    let store = lts_storage::Store::open(data.join("profiles.db")).map_err(|e| e.to_string())?;
    let now_secs = now_secs();
    let now_rfc = rfc3339_utc(now_secs);
    let derived = derive_pairs(&store, profile_id, &now_rfc)?;
    // The plan is the "you are here" authority — same 5-minute default the
    // Today card shows, so the pin marks exactly what "Start today's plan"
    // would run. Introduction items claim the pin first; a review-only
    // plan pins the units being reviewed instead of showing no pin at all.
    let plan = build_plan_view(data, profile_id, 5, now_secs)?;
    let mut intro_refs: std::collections::HashSet<&str> = Default::default();
    let mut plan_refs: std::collections::HashSet<&str> = Default::default();
    for item in &plan.items {
        plan_refs.insert(item.content_id.as_str());
        if item.kind == "introduction" {
            intro_refs.insert(item.content_id.as_str());
        }
    }
    let current_pool = if intro_refs.is_empty() {
        &plan_refs
    } else {
        &intro_refs
    };
    // PATH-VISUAL-001: units whose authored encounter the learner has
    // COMPLETED (`encounter_complete` rows — exposure, never mastery).
    // Meeting the material starts a unit on the path; it can never finish
    // one. The done gate below stays evidence-only.
    let encountered: std::collections::HashSet<String> = store
        .encountered_unit_ids(profile_id)
        .map_err(|e| e.to_string())?
        .into_iter()
        .collect();
    // Due items across every scheduler this profile has rows in; the
    // canonical whole-second RFC 3339 shape (enforced by the storage write
    // boundary) makes the string compare the right due test. Rows are keyed
    // `content#modality` (split_item_id) — the map is keyed by the CONTENT
    // id so a unit's refs see their reviews; malformed rows contribute
    // nothing here (the plan path already surfaces them loudly elsewhere).
    let mut due: std::collections::HashMap<String, usize> = Default::default();
    for row in store
        .scheduler_state(profile_id)
        .map_err(|e| e.to_string())?
    {
        if row.due_at.as_str() <= now_rfc.as_str() {
            if let Some((content, _)) = split_item_id(&row.item_id) {
                *due.entry(content).or_insert(0) += 1;
            }
        }
    }
    let mut out = Vec::new();
    for (pack_id, _) in store
        .selected_packs(profile_id)
        .map_err(|e| e.to_string())?
    {
        let version = match lts_langpack::archive::current_version(&pack_id, &data.join("packs")) {
            Some(v) => v,
            None => continue,
        };
        let root = data.join("packs").join(&pack_id).join(&version);
        let units = pack_units(&root);
        let goals = pack_goals(&root);
        // UNIT-CAPSTONE-001: per-section tallies for the capstone node —
        // keyed by the SAME band key the frontend's `pathSections` groups
        // by (PATH-SECTIONS-DEDUP-001), counting only units that render
        // (a unit with no content refs is skipped below, and it must not
        // hold the section gate open forever).
        let mut section_tallies: std::collections::HashMap<String, (usize, usize)> =
            Default::default();
        let mut section_raw_band: std::collections::HashMap<String, Option<String>> =
            Default::default();
        let mut section_order: Vec<String> = Vec::new();
        // pack_units sorted the file paths — the pack's own numbered
        // curriculum order, which IS the path order.
        for unit in units.iter() {
            let refs: std::collections::HashSet<&str> = unit
                .activities
                .iter()
                .flat_map(|a| a.content_refs.iter().map(|c| c.as_str()))
                .collect();
            if refs.is_empty() {
                // A unit that schedules no content has nothing to master
                // and nothing to visit on the path; skip rather than show
                // an instant-done dot.
                continue;
            }
            let goal_locked = unit_goal_locked(unit, &goals, &derived);
            let gate_locked = !unit
                .requires_unit
                .iter()
                .all(|g| unit_gate_holds(g, &units, &derived));
            let locked = goal_locked || gate_locked;
            // PATH-VISUAL-001 audit (owner screenshot: pin on unit 2 while
            // the section says 0/20 done): `done` keeps the EVIDENCE floor
            // exactly as PATH-VIEW-001 pinned it — every scheduled ref at
            // `introduced` mastery or better, never attendance, never an
            // encounter row. What the audit ADDS is visibility of honest
            // partial progress: refs proven EVIDENCE-BACKED count into
            // `refs_done` (the ring's fill fraction), and a unit the
            // learner has MET (a completed authored encounter) or already
            // holds evidence on is `in_progress` — started but unproven.
            // Chosen threshold, documented in state/notes/PATH-VISUAL-001.md:
            // a fully-drilled letter session lands evidence on every ref,
            // so it flips DONE; a learner who only MET the letters (the
            // dogfood case — drills starved one ref) sees the unit
            // IN PROGRESS with the honest filled count, never "0/20 done
            // with a pin beyond it".
            let refs_done = refs
                .iter()
                .filter(|c| {
                    derived.iter().any(|d| {
                        d.content_id == **c && d.state >= lts_domain::MasteryState::Introduced
                    })
                })
                .count();
            let refs_started = refs.iter().any(|c| {
                derived
                    .iter()
                    .any(|d| d.content_id == *c && d.state != lts_domain::MasteryState::Unseen)
            });
            let done = refs_done == refs.len();
            let in_progress = !locked && !done && (refs_started || encountered.contains(&unit.id));
            let due_here: usize = refs.iter().filter_map(|c| due.get(*c)).sum();
            let current = refs.iter().any(|c| current_pool.contains(c));
            let unlock_hint = if locked {
                let mut hints: Vec<String> = Vec::new();
                if goal_locked {
                    if let Some(goal) = goals.iter().find(|g| g.id == unit.goal_id) {
                        for p in &goal.prerequisites {
                            if p.strength == "hard"
                                && goals.iter().any(|g| g.id == p.target)
                                && !prereq_satisfied(p, &goals, &derived)
                            {
                                if let Some(target) = goals.iter().find(|g| g.id == p.target) {
                                    hints.push(format!("finish \"{}\"", target.description));
                                }
                            }
                        }
                    }
                }
                for g in &unit.requires_unit {
                    if !unit_gate_holds(g, &units, &derived) {
                        let name = units
                            .iter()
                            .find(|u| u.id == g.unit)
                            .map(|u| u.title.clone())
                            .unwrap_or_else(|| g.unit.clone());
                        hints.push(format!("finish \"{name}\" first"));
                    }
                }
                match hints.len() {
                    0 => Some("unlocks as you complete the units before it".into()),
                    n if n <= 2 => Some(hints.join(" · ")),
                    n => Some(format!("{} · +{} more", hints[..2].join(" · "), n - 2)),
                }
            } else {
                None
            };
            let section_key = band_key(
                goals
                    .iter()
                    .find(|g| g.id == unit.goal_id)
                    .and_then(|g| g.band.as_deref()),
            );
            let tally = section_tallies.entry(section_key.clone()).or_insert((0, 0));
            tally.0 += 1;
            if done {
                tally.1 += 1;
            }
            if !section_raw_band.contains_key(&section_key) {
                section_raw_band.insert(
                    section_key.clone(),
                    goals
                        .iter()
                        .find(|g| g.id == unit.goal_id)
                        .and_then(|g| g.band.clone()),
                );
                section_order.push(section_key);
            }
            out.push(UnitPathNodeView {
                pack_id: pack_id.clone(),
                unit_id: unit.id.clone(),
                title: unit.title.clone(),
                summary: unit.summary.clone(),
                kind: unit_kind(unit).to_string(),
                band: goals
                    .iter()
                    .find(|g| g.id == unit.goal_id)
                    .and_then(|g| g.band.clone()),
                locked,
                done,
                current,
                review_due: done && due_here > 0,
                due_count: due_here,
                in_progress,
                refs_done,
                refs_total: refs.len(),
                unlock_hint,
            });
        }
        // UNIT-CAPSTONE-001: one capstone review node per section, emitted
        // AFTER the section's real units. The frontend groups by band
        // (PATH-SECTIONS-DEDUP-001), so emitting per section at the tail
        // of the pack's node run lands the node LAST inside its own
        // section — the market's Checkpoint position. A section whose
        // pool is empty (no directly recallable letters or words) gets no
        // node: there is nothing to review, and an empty checkpoint would
        // be decoration, not pedagogy.
        for key in &section_order {
            let (units_total, units_done) = section_tallies.get(key).copied().unwrap_or((0, 0));
            let section_units: Vec<&PackUnit> = units
                .iter()
                .filter(|u| {
                    u.activities.iter().any(|a| !a.content_refs.is_empty())
                        && band_key(
                            goals
                                .iter()
                                .find(|g| g.id == u.goal_id)
                                .and_then(|g| g.band.as_deref()),
                        ) == *key
                })
                .collect();
            let (letters, words) = capstone_pool(&section_units);
            if letters.is_empty() && words.is_empty() {
                continue;
            }
            let refs_total = letters.len() + words.len();
            let refs_done = letters
                .iter()
                .chain(words.iter())
                .filter(|c| {
                    derived.iter().any(|d| {
                        d.content_id == **c && d.state >= lts_domain::MasteryState::Introduced
                    })
                })
                .count();
            let passed = store
                .capstone_passed(profile_id, &pack_id, key)
                .map_err(|e| e.to_string())?;
            let locked = units_done < units_total;
            let in_progress = !locked
                && !passed
                && store
                    .capstone_attempted_unpassed(profile_id, &pack_id, key)
                    .map_err(|e| e.to_string())?;
            out.push(UnitPathNodeView {
                pack_id: pack_id.clone(),
                // Reserved id shape: real unit ids are pack-namespaced
                // (`ru.unit.*`), a capstone is engine-synthesized and says
                // so in its own id.
                unit_id: format!("capstone.{pack_id}.{key}"),
                title: "Section review".into(),
                summary: "Mixed recall of the letters and words of this section.".into(),
                band: section_raw_band.get(key).cloned().flatten(),
                kind: "capstone".into(),
                locked,
                done: passed,
                current: false,
                review_due: false,
                due_count: 0,
                in_progress,
                refs_done,
                refs_total,
                unlock_hint: if locked {
                    Some("finish this section's units first".into())
                } else {
                    None
                },
            });
        }
    }
    Ok(out)
}

#[tauri::command]
pub(crate) async fn unit_path(profile_id: String) -> Result<Vec<UnitPathNodeView>, String> {
    tauri::async_runtime::spawn_blocking(move || unit_path_at(&data_dir(), &profile_id))
        .await
        .map_err(|e| format!("unit-path failed: {e}"))?
}
