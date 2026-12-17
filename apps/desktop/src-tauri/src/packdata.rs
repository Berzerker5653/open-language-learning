//! Pack goal-map data shapes and their string parsers, carved out of
//! lib.rs (SPLIT-RUST-LIBRS-001 slice A). Pure moves - only the
//! 'pub(crate)' visibility the module boundary requires was added.
//! scenarios.rs and packs.rs reach these through the pub(crate) use
//! re-exports in lib.rs.

#[derive(serde::Deserialize)]
pub(crate) struct PackGoals {
    pub(crate) goals: Vec<PackGoal>,
}

#[derive(serde::Deserialize)]
pub(crate) struct PackGoal {
    pub(crate) description: String,
    #[serde(default)]
    pub(crate) band: Option<String>,
    #[serde(default)]
    pub(crate) review_status: Option<String>,
    pub(crate) id: String,
    pub(crate) modalities: Vec<String>,
    #[serde(default)]
    pub(crate) prerequisites: Vec<PackPrereq>,
    #[serde(default)]
    pub(crate) required_concepts: Vec<String>,
    #[serde(default)]
    pub(crate) assessment_ids: Vec<String>,
}

#[derive(serde::Deserialize)]
pub(crate) struct PackPrereq {
    pub(crate) target: String,
    pub(crate) dimension: String,
    pub(crate) required_state: String,
    pub(crate) strength: String,
}

pub(crate) fn parse_dimension(s: &str) -> Option<lts_domain::ActivityModality> {
    use lts_domain::ActivityModality as M;
    Some(match s {
        "comprehension-listening" => M::ComprehensionListening,
        "comprehension-reading" => M::ComprehensionReading,
        "recall-meaning" => M::RecallMeaning,
        "orthographic-encoding" => M::OrthographicEncoding,
        "phonological-discrimination" => M::PhonologicalDiscrimination,
        "orthography-recognition" => M::OrthographyRecognition,
        "production-speaking" => M::ProductionSpeaking,
        "production-writing" => M::ProductionWriting,
        "pronunciation-segmental" => M::PronunciationSegmental,
        "pronunciation-prosody" => M::PronunciationProsody,
        "grammar-controlled" => M::GrammarControlled,
        "grammar-spontaneous" => M::GrammarSpontaneous,
        "pragmatic-use" => M::PragmaticUse,
        "interaction" => M::Interaction,
        "retention" => M::Retention,
        _ => return None,
    })
}

pub(crate) fn parse_state(s: &str) -> Option<lts_domain::MasteryState> {
    use lts_domain::MasteryState as S;
    Some(match s {
        "unseen" => S::Unseen,
        "introduced" => S::Introduced,
        "supported" => S::Supported,
        "independent" => S::Independent,
        "flexible" => S::Flexible,
        "retained" => S::Retained,
        _ => return None,
    })
}
