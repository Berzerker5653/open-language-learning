//! Media and learner-visible-text adoption checks (REFACTOR-PACK-VALIDATE-001,
//! review §4). Carved from `Pack::validate` as a pure move: the media
//! integrity adoption (ADR-0016, via `audit_media`) and the
//! learner-visible romaji adoption (ADR-0024 posture, via `audit_lexicon`
//! filtered to the codes that make an entry misleading on screen).

use crate::diagnose::Diagnostic;
use crate::pack::{Mode, Pack, ValidateCtx};

impl Pack {
    /// Media integrity adoption.
    pub(crate) fn check_media_integrity(&self, diags: &mut Vec<Diagnostic>, ctx: &mut ValidateCtx) {
        // Media integrity (ADR-0016): the media manifest must describe the
        // bytes that actually ship. Install requires every declared asset to
        // be present; a source checkout may legitimately lack the gitignored
        // .wav bytes, which is reported as info there.
        diags.extend(self.audit_media(ctx.mode == Mode::Install));
    }

    /// Learner-visible romaji adoption.
    pub(crate) fn check_learner_visible_lexicon(
        &self,
        diags: &mut Vec<Diagnostic>,
        _ctx: &mut ValidateCtx,
    ) {
        // Learner-visible romaji has to be romaji (ADR-0024 posture: shipped
        // content may not contradict its own data). These three rules live in
        // `audit_lexicon`; validate() adopts exactly the codes that make an
        // entry misleading on screen — a transliteration that is not Latin,
        // kana inside a sentence's romaji, a script label its own text
        // contradicts. The rest of the lexicon audit (script contamination,
        // Cyrillic stress marks) stays audit-only so the install gate does not
        // widen by accident.
        diags.extend(self.audit_lexicon().into_iter().filter(|d| {
            matches!(
                d.code.as_str(),
                "reading_transliteration_not_latin"
                    | "romaji_contains_kana"
                    | "form_script_mismatch"
            )
        }));
    }
}
