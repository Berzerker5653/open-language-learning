//! The WRITE-001 production-writing practice surface carved out of lib.rs
//! (SPLIT-RUST-LIBRS-001 slice G): typed-answer writing tasks derived from
//! the active pack's lexicon, the per-version-root parse cache, the
//! next-target command, and the grade + evidence-submit command. Pure move -
//! only the 'pub(crate)' visibility the module boundary requires was added
//! (the writing_task signature is re-wrapped by rustfmt: the prefix pushes it
//! past the 100-char max_width). lib.rs keeps `mod writing;` + a pub(crate)
//! re-export so every bare reference and the tests-mod `use super::*` resolve
//! unchanged.

use crate::ctx::{Ctx, NO_ACTIVE_PACK, PACK_NOT_INSTALLED};
use crate::{
    ErrorSink, checked_unit, data_dir, is_mined_item, lemma_rows, lexicon_texts, packcache,
    packrows, packs, practice_eligible, practice_pools_for_profile, record_form_error, rfc3339_utc,
};
use std::path::{Path, PathBuf};

// ---------------------------------------------------------------------------
// WRITE-001: production-writing practice (typed answers via the platform
// IME; no handwriting surface exists or is required).
// ---------------------------------------------------------------------------

/// Writing targets are derived entirely from the pack, so they are parsed once
/// per immutable version root (K-63-follow). Opening the Writing tab and every
/// answer submit used to re-read *and* re-parse all 3,920 lexicon rows: that
/// measured 99 ms per `writing_task` call and 126 ms for the tab. Caching the
/// raw file text instead measured no win at all, which is why this cache holds
/// the parsed rows and not the bytes.
static WRITING_CACHE: std::sync::LazyLock<
    std::sync::Mutex<
        std::collections::HashMap<PathBuf, std::sync::Arc<Vec<lts_activity::writing::WritingTask>>>,
    >,
> = std::sync::LazyLock::new(|| std::sync::Mutex::new(Default::default()));

/// The shared target list for one version root. A pack that will not parse is
/// never cached, so a later call still reports the real error.
pub(crate) fn writing_tasks(
    data: &Path,
    pack_id: &str,
    version: &str,
) -> Result<std::sync::Arc<Vec<lts_activity::writing::WritingTask>>, String> {
    let root = data.join("packs").join(pack_id).join(version);
    packcache::cached(&WRITING_CACHE, &root, || {
        Ok(std::sync::Arc::new(build_writing_tasks(
            data, pack_id, version,
        )?))
    })
}

/// Resolve the profile's active pack, then take the shared target list for it.
fn writing_tasks_for_profile(
    data: &Path,
    profile_id: &str,
) -> Result<std::sync::Arc<Vec<lts_activity::writing::WritingTask>>, String> {
    let active = packs::active_pack(data, profile_id)?;
    let pack_id = active.first().ok_or(NO_ACTIVE_PACK)?;
    let version = lts_langpack::archive::current_version(pack_id, &data.join("packs"))
        .ok_or(PACK_NOT_INSTALLED)?;
    writing_tasks(data, pack_id, &version)
}

/// Writing targets come from the active pack's lexicon. Entry ids are
/// validated as content ids; no filesystem path is derived from them.
fn build_writing_tasks(
    data: &Path,
    pack_id: &str,
    version: &str,
) -> Result<Vec<lts_activity::writing::WritingTask>, String> {
    let text = lexicon_texts(data, pack_id, version)?.join("\n");
    let mut tasks = Vec::new();
    for row in packrows::read_jsonl::<packrows::LexRow>(&text) {
        let Some(id) = row.id else {
            continue;
        };
        if lts_domain::ContentId::parse(&id).is_err() {
            continue;
        }
        let primary = row
            .forms
            .iter()
            .find(|f| f.is_primary.unwrap_or(false))
            .or(row.forms.first());
        let Some(answer) = primary
            .and_then(|f| f.text.as_deref())
            .filter(|t| !t.is_empty())
        else {
            continue;
        };
        let accepted: Vec<String> = row
            .forms
            .iter()
            .filter_map(|f| f.text.as_deref())
            .filter(|t| *t != answer)
            .map(String::from)
            .collect();
        let Some(prompt_text) = packrows::lex_first_gloss(&row.glosses)
            .filter(|t| !t.is_empty())
            .map(String::from)
        else {
            continue;
        };
        let answer_reading =
            packrows::pick_reading(&row.readings, primary.and_then(|f| f.script.as_deref()));
        let answer_romaji = row
            .readings
            .iter()
            .find(|r| r.transliteration_system.is_some())
            .and_then(|r| r.text.clone());
        tasks.push(lts_activity::writing::WritingTask {
            item_id: id,
            answer: answer.to_string(),
            accepted,
            prompt_text,
            answer_reading,
            answer_romaji,
        });
    }
    Ok(tasks)
}

/// Next unattempted writing target for the profile (deterministic order;
/// attempted items rotate out so practice advances). PRACTICE-GATE-001:
/// the pool is restricted to the learner's practice-eligible set — a
/// level-0 learner never sees a writing drill over words they have not
/// met; letter drills come through the plan/orthography path.
#[tauri::command]
pub(crate) fn writing_task(
    profile_id: String,
) -> Result<Option<lts_activity::writing::WritingTask>, String> {
    let data = data_dir();
    let tasks = writing_tasks_for_profile(&data, &profile_id)?;
    let (met, locked) = practice_pools_for_profile(&data, &profile_id)?;
    let store = lts_storage::Store::open(data.join("profiles.db")).map_err(|e| e.to_string())?;
    let attempted: std::collections::HashSet<String> = store
        .evidence_for_profile(&profile_id)
        .map_err(|e| e.to_string())?
        .iter()
        .filter(|e| e.modality == lts_domain::ActivityModality::ProductionWriting)
        .flat_map(|e| e.targets.iter().map(|c| c.as_str().to_string()))
        .collect();
    Ok(tasks
        .iter()
        .filter(|t| practice_eligible(&t.item_id, &met, &locked))
        .find(|t| !attempted.contains(&t.item_id))
        .cloned())
}

/// Grade a typed answer and record production-writing evidence. Hint use
/// is recorded as support, so a hinted success is never independent.
#[tauri::command]
pub(crate) fn writing_submit(
    profile_id: String,
    item_id: String,
    answer: String,
    used_hint: bool,
    // Which scaffold was taken — "reading" or "romaji". Recorded as the
    // concrete support action, not collapsed into a flag, because the
    // policy disqualifies support per action: `romaji-substitution`
    // supplies the written form and can never count as independent
    // production (review finding R04, docs/03 §5).
    hint_kind: Option<String>,
    // App-generated id of the session the task was presented in.
    // Immediate retries inside one session share an attempt group, so a
    // retry cannot manufacture a second observation (docs/03 §5).
    session_id: Option<String>,
) -> Result<lts_activity::writing::WritingGrade, String> {
    let data = data_dir();
    checked_unit(&item_id)?;
    if is_mined_item(&item_id) {
        return Err("mined words never produce mastery evidence".into());
    }
    let tasks = writing_tasks_for_profile(&data, &profile_id)?;
    let task = tasks
        .iter()
        .find(|t| t.item_id == item_id)
        .ok_or("unknown writing target")?
        .clone();
    let mut grade = lts_activity::writing::grade_writing(&answer, &task);
    let ctx = Ctx::open(&data, &profile_id)?;
    let now = std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)
        .map_err(|e| e.to_string())?;
    // ERR-SRS-LOOP-001: a graded miss whose mismatch the pack's
    // lemmatizer sidecar can classify lands in the per-profile error
    // ledger and rides back to the learner as an explicit per-form
    // review OFFER. The card itself exists only if the learner accepts
    // (never silent). A sidecar-less pack classifies nothing and offers
    // nothing — the verdict is unchanged.
    if !grade.correct {
        let rows = lemma_rows(&data, &ctx.pack_id, &ctx.version);
        let sink = ErrorSink {
            rows: &rows,
            store: &ctx.store,
            profile_id: &profile_id,
            pack_id: &ctx.pack_id,
            context_sentence_id: &item_id,
            now,
            seq: std::cell::Cell::new(0),
        };
        grade.offer = record_form_error(
            &sink,
            &grade.expected,
            &lts_activity::writing::normalize_typed(&answer),
        );
    }
    use lts_domain::support_actions as sa;
    // Support is recorded as the concrete scaffold, at the docs/03 §5 level
    // for a text/reading cue (3). Level 1 used to be recorded here, which
    // the policy counts as "minimal help" — so a hinted answer could reach
    // `independent` (review finding R04).
    let (support_level, support_actions) = match hint_kind.as_deref() {
        Some("romaji") => (3u8, vec![sa::ROMAJI_SUBSTITUTION.to_string()]),
        _ if used_hint => (3, vec![sa::SUPPLIED_READING.to_string()]),
        _ => (0, Vec::new()),
    };
    let mut draft = lts_learner_model::AttemptDraft::new(
        vec![lts_domain::ContentId::parse(&item_id).map_err(|_| "invalid item id")?],
        lts_domain::ActivityModality::ProductionWriting,
        lts_domain::ContentId::parse(&item_id).map_err(|_| "invalid activity id")?,
        &ctx.pack_id,
        &ctx.version,
    )
    // The prompt the learner answered IS this content record, so repeated
    // attempts at it are one prompt family, not several.
    .prompt_family(lts_domain::ContentId::parse(&item_id).map_err(|_| "invalid prompt")?);
    if let Some(session) = session_id.as_deref() {
        draft = draft.attempt_group(format!("{session}:{item_id}"));
    }
    let event = draft
        .support(
            lts_domain::SupportLevel::new(support_level).ok_or("bad support")?,
            support_actions,
        )
        .scored(if grade.correct {
            lts_domain::Score::Correct
        } else {
            lts_domain::Score::Incorrect
        })
        .finish(
            lts_domain::EventId::new(format!("write-{}-{}", now.as_secs(), now.subsec_nanos())),
            rfc3339_utc(now.as_secs()),
            lts_domain::ProfileId::new(&profile_id),
        );
    ctx.store
        .append_evidence(&event)
        .map_err(|e| e.to_string())?;
    Ok(grade)
}
