//! Pack loading and validation.

use crate::diagnose::{Diagnostic, Severity};
use crate::layout::{self, DocShape};
use crate::schema::SchemaSet;
use jsonschema::Validator;
use lts_domain::{ActivityModality, MasteryState};
use serde_json::Value;
use std::collections::{BTreeMap, HashMap, HashSet};
use std::fs;
use std::io;
use std::path::{Path, PathBuf};

// Word-timing / grammar-label sidecar parsing lives in `timings`
// (REFACTOR-PACK-VALIDATE-001); re-exported here so every existing path
// (`lts_langpack::pack::*`, the lib.rs root re-export) resolves exactly
// as before.
pub use crate::timings::{GrammarLabel, WordSpan, parse_grammar_labels, parse_word_timings};

/// Validation posture. Scaffold accepts draft state (unresolved references
/// as warnings); install additionally enforces promotion gates.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Mode {
    Scaffold,
    Install,
}

#[derive(Clone, Debug)]
pub struct Instance {
    pub file: String,
    pub schema: &'static str,
    /// JSON pointer prefix of this instance within its file.
    pub pointer: String,
    pub value: Value,
    /// True when validated against the 0.2 contract.
    pub v2: bool,
}

pub struct Pack {
    root: PathBuf,
    version: String,
    pub(crate) instances: Vec<Instance>,
    /// Parsed documents without a schema (0.1 structural files).
    pub(crate) structural: Vec<(String, Value)>,
    /// Binary media assets (validated as present, never parsed as text).
    pub(crate) media: Vec<String>,
    pub(crate) unknown_files: Vec<String>,
    pub(crate) parse_errors: Vec<(String, String)>,
    pub(crate) manifest: Option<Value>,
    /// Word-timing overlay from the optional `media/words.jsonl` sidecar
    /// (WORD-TIMING-001); packs without the sidecar keep an empty map.
    word_timings: BTreeMap<String, Vec<WordSpan>>,
    /// Grammar-label overlay from the optional `media/labels.jsonl` sidecar
    /// (GRAMMAR-LABELS-001); packs without the sidecar keep an empty map.
    grammar_labels: BTreeMap<String, Vec<GrammarLabel>>,
}

/// One mastery requirement inside an environment unlock rule
/// (`world/environments.jsonl`, ADR-0018).
#[derive(Debug, Clone, PartialEq, serde::Deserialize)]
pub struct EnvironmentRequirement {
    pub content_id: String,
    pub modality: ActivityModality,
    pub min_state: MasteryState,
}

/// One `world/environments.jsonl` row (ADR-0018). Deserialization assumes a
/// schema-validated pack: `schema_version` is the validator's business and is
/// ignored here.
#[derive(Debug, Clone, PartialEq, serde::Deserialize)]
pub struct Environment {
    pub id: String,
    pub display_name: String,
    pub requires: Vec<EnvironmentRequirement>,
}

/// Shared state for one `validate()` run (REFACTOR-PACK-VALIDATE-001):
/// the posture inputs (mode, engine version, the 0.2 flag), the schema
/// validator cache, and the id state the check families hand to each
/// other in the pinned emission order.
pub(crate) struct ValidateCtx<'a> {
    pub(crate) mode: Mode,
    pub(crate) engine_version: Option<&'a str>,
    /// True when validated against the 0.2 contract.
    pub(crate) v2: bool,
    pub(crate) schemas: &'a SchemaSet,
    pub(crate) validators: HashMap<(&'static str, bool), Result<Validator, String>>,
    /// Every id seen anywhere, for reference resolution.
    pub(crate) defined: HashSet<String>,
    /// Namespaced content ids and their first registration site.
    pub(crate) checked: HashMap<String, (String, String)>,
    /// K-70/ADR-0022: ids of declared units — the targets a
    /// `requires_unit` phase gate may name.
    pub(crate) unit_ids: HashSet<String>,
    /// Manifest-declared unresolved reference targets.
    pub(crate) declared_unresolved: HashSet<String>,
}

impl Pack {
    /// Loaded schema-validated instances (audit/analysis consumers).
    pub fn instances(&self) -> &[Instance] {
        &self.instances
    }

    /// Parsed structural (non-schema) documents by relative path.
    pub fn structural_docs(&self) -> &[(String, Value)] {
        &self.structural
    }

    /// Relative paths of binary media assets.
    pub fn media_files(&self) -> &[String] {
        &self.media
    }

    /// All word timings loaded from the optional `media/words.jsonl` sidecar,
    /// keyed by clip id (WORD-TIMING-001). Empty when the pack ships none.
    pub fn word_timings(&self) -> &BTreeMap<String, Vec<WordSpan>> {
        &self.word_timings
    }

    /// Word timings for one clip id, or `None` when the sidecar (or that id)
    /// is absent — the caller then behaves exactly as before this feature.
    pub fn word_timings_for(&self, clip_id: &str) -> Option<&[WordSpan]> {
        self.word_timings.get(clip_id).map(Vec::as_slice)
    }

    /// All grammar labels loaded from the optional `media/labels.jsonl`
    /// sidecar, keyed by sentence id (GRAMMAR-LABELS-001). Empty when the
    /// pack ships none — the reader then renders bare text.
    pub fn grammar_labels(&self) -> &BTreeMap<String, Vec<GrammarLabel>> {
        &self.grammar_labels
    }

    /// Grammar labels for one sentence id, or `None` when the sidecar (or
    /// that id) is absent.
    pub fn grammar_labels_for(&self, sentence_id: &str) -> Option<&[GrammarLabel]> {
        self.grammar_labels.get(sentence_id).map(Vec::as_slice)
    }

    /// Typed rows of the optional `world/environments.jsonl` collection
    /// (ADR-0018); packs without the collection yield no rows. `validate`
    /// owns the contract — including that every `requires.content_id` names a
    /// content id this pack declares (`environment_unknown_content`).
    pub fn environments(&self) -> Vec<Environment> {
        self.instances
            .iter()
            .filter(|i| i.schema == "environment")
            .filter_map(|i| serde_json::from_value(i.value.clone()).ok())
            .collect()
    }

    /// `capabilities.scenario_help` read from this pack's parsed manifest
    /// (ADR-0038). Absent key means false, the schema default; a non-bool
    /// value counts as absent. The U07 scenario-help codes are an opt-in
    /// promise: a pack that never declared it keeps installing.
    pub(crate) fn help_guarantee_declared(&self) -> bool {
        self.manifest
            .as_ref()
            .and_then(|m| m.get("capabilities"))
            .and_then(|c| c.get("scenario_help"))
            .and_then(Value::as_bool)
            .unwrap_or(false)
    }

    /// IN-APP-IME-001 phase 2: the pack's declared in-app input methods
    /// (`capabilities.input_methods`, ADR-0038 pattern) read from this
    /// pack's parsed manifest. Declarative only: the map says which input
    /// methods the pack offers; the engine interprets ids and packs never
    /// execute code. An absent key means `None` — the pack declares
    /// nothing and current behavior stands. A present map is returned as
    /// id → bool with non-bool entries skipped: a bool-safe read that a
    /// malformed value can never panic (same posture as
    /// `help_guarantee_declared`).
    pub fn declared_input_methods(&self) -> Option<BTreeMap<String, bool>> {
        let m = self
            .manifest
            .as_ref()?
            .get("capabilities")?
            .get("input_methods")?
            .as_object()?;
        Some(
            m.iter()
                .filter_map(|(k, v)| Some((k.clone(), v.as_bool()?)))
                .collect(),
        )
    }

    /// Load every classified document under `root`. Parse failures are
    /// collected, not fatal, so one bad file does not hide the rest.
    pub fn load_dir(root: &Path) -> Result<Pack, io::Error> {
        // The manifest selects the contract before we classify anything.
        let version = fs::read_to_string(root.join("manifest.yaml"))
            .or_else(|_| fs::read_to_string(root.join("manifest.yml")))
            .ok()
            .and_then(|text| parse_document("manifest.yaml", &text).ok())
            .and_then(|m| {
                m.get("schema_version")
                    .and_then(Value::as_str)
                    .map(str::to_owned)
            })
            .unwrap_or_else(|| "0.2".to_string());
        let v1 = version == "0.1";

        let mut pack = Pack {
            root: root.to_path_buf(),
            version,
            instances: Vec::new(),
            structural: Vec::new(),
            media: Vec::new(),
            unknown_files: Vec::new(),
            parse_errors: Vec::new(),
            manifest: None,
            word_timings: BTreeMap::new(),
            grammar_labels: BTreeMap::new(),
        };
        let mut files = Vec::new();
        collect_files(root, root, &mut files)?;
        files.sort();
        for rel in files {
            let classified = if v1 {
                layout::classify_v1(&rel)
            } else {
                layout::classify(&rel)
            };
            let Some(classified) = classified else {
                if !layout::is_documentation(&rel) && !layout::is_governance(&rel) {
                    pack.unknown_files.push(rel);
                }
                continue;
            };
            // Word timings (WORD-TIMING-001) are validated data under
            // `media/`, like the manifest: an overlay keyed by clip id, never
            // an opaque audio asset. A malformed row surfaces as a
            // `parse_error` naming its line.
            if rel == "media/words.jsonl" {
                let text = fs::read_to_string(root.join(&rel))?;
                match parse_word_timings(&text) {
                    Ok(map) => pack.word_timings.extend(map),
                    Err(msg) => pack.parse_errors.push((rel, msg)),
                }
                continue;
            }
            // Grammar labels (GRAMMAR-LABELS-001) are the same posture:
            // validated data under `media/`, an overlay keyed by sentence
            // id, never an asset needing a manifest row.
            if rel == "media/labels.jsonl" {
                let text = fs::read_to_string(root.join(&rel))?;
                match parse_grammar_labels(&text) {
                    Ok(map) => pack.grammar_labels.extend(map),
                    Err(msg) => pack.parse_errors.push((rel, msg)),
                }
                continue;
            }
            // Everything under `media/` is an opaque binary asset *except* the
            // manifest, which is validated data: the manifest is what carries
            // audio provenance, so it must be parsed (ADR-0016).
            if rel.starts_with("media/") && rel != "media/manifest.jsonl" {
                let meta = fs::metadata(root.join(&rel))?;
                if meta.len() == 0 {
                    pack.parse_errors.push((rel, "empty media asset".into()));
                } else {
                    pack.media.push(rel);
                }
                continue;
            }
            let text = fs::read_to_string(root.join(&rel))?;
            let schema = classified.schema;
            match classified.shape {
                DocShape::Single => match parse_document(&rel, &text) {
                    Ok(value) => match schema {
                        Some(schema) => pack.instances.push(Instance {
                            file: rel,
                            schema,
                            pointer: String::new(),
                            value,
                            v2: !v1,
                        }),
                        None => pack.structural.push((rel, value)),
                    },
                    Err(msg) => pack.parse_errors.push((rel, msg)),
                },
                DocShape::ArrayField(field) => match parse_document(&rel, &text) {
                    Ok(doc) => {
                        if let Some(items) = doc.get(field).and_then(Value::as_array) {
                            for (i, item) in items.iter().enumerate() {
                                pack.instances.push(Instance {
                                    file: rel.clone(),
                                    schema: schema.unwrap(),
                                    pointer: format!("/{field}/{i}"),
                                    value: item.clone(),
                                    v2: !v1,
                                });
                            }
                        } else {
                            pack.parse_errors.push((
                                rel,
                                format!("document must be an object with a `{field}` array"),
                            ));
                        }
                    }
                    Err(msg) => pack.parse_errors.push((rel, msg)),
                },
                DocShape::ArrayRoot => match parse_document(&rel, &text) {
                    Ok(doc) => {
                        if let Some(items) = doc.as_array() {
                            for (i, item) in items.iter().enumerate() {
                                pack.instances.push(Instance {
                                    file: rel.clone(),
                                    schema: schema.unwrap(),
                                    pointer: format!("/{i}"),
                                    value: item.clone(),
                                    v2: !v1,
                                });
                            }
                        } else {
                            pack.parse_errors
                                .push((rel, "document must be a top-level array".into()));
                        }
                    }
                    Err(msg) => pack.parse_errors.push((rel, msg)),
                },
                DocShape::Jsonl => {
                    for (line, text) in text.lines().enumerate() {
                        if text.trim().is_empty() {
                            continue;
                        }
                        match serde_json::from_str::<Value>(text) {
                            Ok(value) => pack.instances.push(Instance {
                                file: rel.clone(),
                                schema: schema.unwrap(),
                                pointer: format!("/{line}"),
                                value,
                                v2: !v1,
                            }),
                            Err(e) => pack
                                .parse_errors
                                .push((rel.clone(), format!("line {}: {e}", line + 1))),
                        }
                    }
                }
            }
        }
        pack.manifest = pack
            .instances
            .iter()
            .find(|i| i.schema == "language-pack-manifest")
            .map(|i| i.value.clone());
        Ok(pack)
    }

    pub fn root(&self) -> &Path {
        &self.root
    }

    pub fn schema_version(&self) -> &str {
        &self.version
    }

    /// Run schema + semantic checks. Diagnostics are sorted by file.
    ///
    /// The check families live in the `validate_*` sibling modules
    /// (REFACTOR-PACK-VALIDATE-001, review §4). The call order below IS
    /// the contract: diagnostic emission order is observable (the final
    /// sort is stable, so ties keep emission order), so the families run
    /// in exactly the order the monolithic body ran them.
    pub fn validate(&self, mode: Mode, engine_version: Option<&str>) -> Vec<Diagnostic> {
        let v2 = self.version != "0.1";
        let schemas = match SchemaSet::load() {
            Ok(s) => s,
            Err(e) => return vec![Diagnostic::new("", "", "internal", e, Severity::Error)],
        };
        let mut ctx = ValidateCtx {
            mode,
            engine_version,
            v2,
            schemas: &schemas,
            validators: HashMap::new(),
            defined: HashSet::new(),
            checked: HashMap::new(),
            unit_ids: HashSet::new(),
            declared_unresolved: HashSet::new(),
        };
        let mut diags: Vec<Diagnostic> = Vec::new();
        self.check_preamble(&mut diags, &mut ctx);
        self.check_schema(&mut diags, &mut ctx);
        self.check_ids(&mut diags, &mut ctx);
        self.check_declared_unresolved(&mut diags, &mut ctx);
        self.check_references(&mut diags, &mut ctx);
        self.check_environments(&mut diags, &mut ctx);
        self.check_unit_gates(&mut diags, &mut ctx);
        self.check_curriculum_graph(&mut diags, &mut ctx);
        self.check_migrated_prerequisites(&mut diags, &mut ctx);
        self.check_engine_compat(&mut diags, &mut ctx);
        self.check_manifest_scripts(&mut diags, &mut ctx);
        self.check_manifest_world(&mut diags, &mut ctx);
        self.check_promotion_gates(&mut diags, &mut ctx);
        self.check_trust_promotion(&mut diags, &mut ctx);
        self.check_media_integrity(&mut diags, &mut ctx);
        self.check_learner_visible_lexicon(&mut diags, &mut ctx);
        diags.sort_by(|a, b| {
            a.file
                .cmp(&b.file)
                .then(a.path.cmp(&b.path))
                .then(a.code.cmp(&b.code))
        });
        diags
    }
}

pub(crate) fn array<'a>(value: &'a Value, field: &str) -> Vec<(usize, &'a Value)> {
    value
        .get(field)
        .and_then(Value::as_array)
        .map(|items| items.iter().enumerate().collect())
        .unwrap_or_default()
}

/// Reference fields per schema kind: (pointer, target, field-name).
pub(crate) fn references(
    schema: &str,
    v2: bool,
    value: &Value,
) -> Vec<(String, String, &'static str)> {
    let mut out = Vec::new();
    let mut c = RefCollector { out: &mut out };
    c.collect(schema, v2, value);
    out
}

struct RefCollector<'a> {
    out: &'a mut Vec<(String, String, &'static str)>,
}

impl RefCollector<'_> {
    fn push(&mut self, pointer: String, target: Option<&Value>, field: &'static str) {
        if let Some(Value::String(s)) = target {
            self.out.push((pointer, s.clone(), field));
        }
    }

    fn push_array(&mut self, base: String, items: Option<&Vec<Value>>, field: &'static str) {
        if let Some(items) = items {
            for (i, item) in items.iter().enumerate() {
                if let Value::String(s) = item {
                    self.out.push((format!("{base}/{i}"), s.clone(), field));
                }
            }
        }
    }

    fn collect(&mut self, schema: &str, v2: bool, value: &Value) {
        match schema {
            "goal" => {
                if v2 {
                    for (i, p) in array(value, "prerequisites") {
                        self.push(
                            format!("/prerequisites/{i}/target"),
                            p.get("target"),
                            "prerequisite target",
                        );
                    }
                } else {
                    self.push_array(
                        "/prerequisites".into(),
                        value.get("prerequisites").and_then(Value::as_array),
                        "prerequisites",
                    );
                }
                self.push_array(
                    "/assessment_ids".into(),
                    value.get("assessment_ids").and_then(Value::as_array),
                    "assessment_ids",
                );
                self.push_array(
                    "/required_concepts".into(),
                    value.get("required_concepts").and_then(Value::as_array),
                    "required_concepts",
                );
                self.push_array(
                    "/contexts".into(),
                    value.get("contexts").and_then(Value::as_array),
                    "contexts",
                );
                self.push_array(
                    "/sources".into(),
                    value.get("sources").and_then(Value::as_array),
                    "sources",
                );
            }
            "unit" => {
                if v2 {
                    self.push("/goal_id".into(), value.get("goal_id"), "goal_id");
                } else {
                    self.push_array(
                        "/goal_ids".into(),
                        value.get("goal_ids").and_then(Value::as_array),
                        "goal_ids",
                    );
                }
                // K-70/ADR-0022: phase-gate targets are references like any
                // other unit pointer, so a dangling id reports through the
                // ordinary unresolved_reference path.
                for (i, gate) in array(value, "requires_unit") {
                    self.push(
                        format!("/requires_unit/{i}/unit"),
                        gate.get("unit"),
                        "requires_unit",
                    );
                }
                for (i, act) in array(value, "activities") {
                    self.push(
                        format!("/activities/{i}/scenario_id"),
                        act.get("scenario_id"),
                        "scenario_id",
                    );
                    self.push_array(
                        format!("/activities/{i}/content_refs"),
                        act.get("content_refs").and_then(Value::as_array),
                        "content_refs",
                    );
                    self.push_array(
                        format!("/activities/{i}/concept_refs"),
                        act.get("concept_refs").and_then(Value::as_array),
                        "concept_refs",
                    );
                    if !v2 {
                        self.push_array(
                            format!("/activities/{i}/targets"),
                            act.get("targets").and_then(Value::as_array),
                            "targets",
                        );
                    }
                }
                if let Some(gc) = value.get("generation_contract") {
                    for (field, label) in [
                        ("allowed_vocab", "allowed_vocab"),
                        ("allowed_grammar", "allowed_grammar"),
                        ("register", "register"),
                    ] {
                        self.push_array(
                            format!("/generation_contract/{field}"),
                            gc.get(field).and_then(Value::as_array),
                            label,
                        );
                    }
                }
                self.push_array(
                    "/sources".into(),
                    value.get("sources").and_then(Value::as_array),
                    "sources",
                );
            }
            "scenario" => {
                self.push("/goal_id".into(), value.get("goal_id"), "goal_id");
                for (i, node) in array(value, "nodes") {
                    self.push_array(
                        format!("/nodes/{i}/next"),
                        node.get("next").and_then(Value::as_array),
                        "next",
                    );
                }
            }
            "assessment" => {
                self.push("/goal_id".into(), value.get("goal_id"), "goal_id");
                self.push(
                    "/speech_profile_id".into(),
                    value.get("speech_profile_id"),
                    "speech_profile_id",
                );
            }
            "lexicon-entry" => {
                self.push_array(
                    "/prerequisite_orthography".into(),
                    value
                        .get("prerequisite_orthography")
                        .and_then(Value::as_array),
                    "prerequisite_orthography",
                );
                self.push_array(
                    "/example_refs".into(),
                    value.get("example_refs").and_then(Value::as_array),
                    "example_refs",
                );
                self.push_array(
                    "/sources".into(),
                    value.get("sources").and_then(Value::as_array),
                    "sources",
                );
            }
            "concept" | "lexical-entry" => {
                self.push_array(
                    "/sources".into(),
                    value.get("sources").and_then(Value::as_array),
                    "sources",
                );
            }
            "license-inventory" => {
                if let Some(scope) = value.get("scope") {
                    self.push(
                        "/scope/source_id".into(),
                        scope.get("source_id"),
                        "scope.source_id",
                    );
                }
            }
            "review-record" => {
                self.push("/target_id".into(), value.get("target_id"), "target_id");
            }
            "speech-profile" => {
                for (i, f) in array(value, "features") {
                    self.push(
                        format!("/features/{i}/feature_id"),
                        f.get("feature_id"),
                        "feature_id",
                    );
                }
            }
            "phonology-contrast" => {
                self.push("/feature_id".into(), value.get("feature_id"), "feature_id");
            }
            "story" => {
                for (i, s) in array(value, "sentences") {
                    self.push(format!("/sentences/{i}"), Some(s), "sentences");
                }
            }
            "pragmatics" => {
                for (i, s) in array(value, "situations") {
                    self.push_array(
                        format!("/situations/{i}/typical_registers"),
                        s.get("typical_registers").and_then(Value::as_array),
                        "typical_registers",
                    );
                }
            }
            _ => {}
        }
    }
}

/// serde_yaml 0.9 has no recursion limit: pack-supplied flow nesting
/// (`[[[[…`) overflows the parser stack, and a stack overflow cannot be
/// caught. A cheap pre-scan refuses such documents as ordinary parse
/// errors (`parse_error` diagnostics) before the parser ever sees them.
/// Legitimate packs nest a handful of levels deep, nowhere near this
/// cap — which matches the depth serde_json itself refuses.
const MAX_YAML_FLOW_DEPTH: usize = 128;

/// Count `[`/`{` nesting across the document while tracking quoted
/// states (double quotes with `\` escapes, single quotes with `''`
/// escapes) and `#` comments, so quoted or commented brackets do not
/// count. The scan is deliberately heuristic: it only has to refuse
/// input no real pack contains, so a mis-tracked quote can at worst
/// reject a document that adversarial input would have crashed anyway.
fn yaml_flow_too_deep(text: &str) -> bool {
    let mut depth: usize = 0;
    let mut quote: Option<char> = None;
    let mut escaped = false;
    let mut prev: Option<char> = None;
    let mut chars = text.chars().peekable();
    while let Some(c) = chars.next() {
        match quote {
            Some('"') => {
                if escaped {
                    escaped = false;
                } else if c == '\\' {
                    escaped = true;
                } else if c == '"' {
                    quote = None;
                }
            }
            Some('\'') => {
                if c == '\'' {
                    if chars.peek() == Some(&'\'') {
                        chars.next();
                    } else {
                        quote = None;
                    }
                }
            }
            None => {
                if c == '#' && prev.is_none_or(|p| p == ' ' || p == '\t' || p == '\n') {
                    // A comment runs to end of line: its brackets and
                    // quotes carry no structure.
                    while chars.peek().is_some_and(|&n| n != '\n') {
                        chars.next();
                    }
                } else if c == '"' || c == '\'' {
                    quote = Some(c);
                } else if c == '[' || c == '{' {
                    depth += 1;
                    if depth > MAX_YAML_FLOW_DEPTH {
                        return true;
                    }
                } else if c == ']' || c == '}' {
                    depth = depth.saturating_sub(1);
                }
            }
            _ => unreachable!("quote only ever holds a quote character"),
        }
        prev = Some(c);
    }
    false
}

fn parse_document(rel: &str, text: &str) -> Result<Value, String> {
    if rel.ends_with(".json") {
        serde_json::from_str(text).map_err(|e| e.to_string())
    } else {
        if yaml_flow_too_deep(text) {
            return Err(format!(
                "YAML flow nesting exceeds {MAX_YAML_FLOW_DEPTH} levels; refused because \
                 serde_yaml 0.9 has no recursion limit and deeper input crashes the parser"
            ));
        }
        let yaml: serde_yaml::Value = serde_yaml::from_str(text).map_err(|e| e.to_string())?;
        serde_json::to_value(&yaml)
            .map_err(|e| format!("non-JSON-compatible YAML mapping keys: {e}"))
    }
}

pub(crate) fn collect_files(
    root: &Path,
    dir: &Path,
    out: &mut Vec<String>,
) -> Result<(), io::Error> {
    for entry in fs::read_dir(dir)? {
        let entry = entry?;
        let path = entry.path();
        if path.is_dir() {
            collect_files(root, &path, out)?;
        } else if let Ok(rel) = path.strip_prefix(root) {
            let rel = rel.to_string_lossy().replace('\\', "/");
            if !rel.is_empty() {
                out.push(rel);
            }
        }
    }
    Ok(())
}
