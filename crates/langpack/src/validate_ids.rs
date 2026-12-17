//! Identity, reference, and cross-file structure check families
//! (REFACTOR-PACK-VALIDATE-001, review §4). Carved from `Pack::validate`
//! as a pure move: id collection (namespaced content ids, unit
//! activities/generation-contract/capabilities, scenario nodes and
//! guarantees, local ids per schema family, cloze targets, 0.1
//! structural ids, then id grammar + locale consistency), the
//! manifest's declared unresolved references, reference resolution,
//! the cross-file curriculum graph, and migrated prerequisites. The
//! emission order is pinned by validate()'s call list.

use crate::diagnose::{Diagnostic, Severity};
use crate::pack::{Mode, Pack, ValidateCtx, array, references};
use lts_domain::ContentId;
use serde_json::Value;
use std::collections::HashMap;

impl Pack {
    /// Id collection: namespaced content ids (grammar/locale/duplicate),
    /// per-schema-family local ids, unit generation contracts and
    /// capabilities, scenario guarantees, cloze targets, 0.1 structural
    /// ids, then id grammar + locale consistency.
    pub(crate) fn check_ids(&self, diags: &mut Vec<Diagnostic>, ctx: &mut ValidateCtx) {
        // --- ID collection ---
        // `checked`: namespaced content ids (grammar/locale/duplicate).
        // `defined`: every id seen anywhere, for reference resolution.
        // `checked`/`defined`/`unit_ids` live on the ValidateCtx; later
        // check families consume them in the pinned emission order.
        // K-70/ADR-0022: ids of declared units — the targets a `requires_unit`
        // phase gate may name.
        let target_locale = self
            .manifest
            .as_ref()
            .and_then(|m| m.get("target_locale"))
            .and_then(Value::as_str)
            .unwrap_or("");
        let locale_primary = target_locale
            .split('-')
            .next()
            .unwrap_or("")
            .to_ascii_lowercase();

        for inst in &self.instances {
            let content = matches!(
                inst.schema,
                "goal"
                    | "assessment"
                    | "orthography-unit"
                    | "phonology-contrast"
                    | "sentence"
                    | "kanji"
                    | "story"
                    | "concept"
                    | "lexical-entry"
                    | "lexicon-entry"
                    | "unit"
                    | "scenario"
            );
            if let Some(id) = inst.value.get("id").and_then(Value::as_str) {
                ctx.defined.insert(id.to_string());
                if content {
                    register(&mut ctx.checked, id, &inst.file, &inst.pointer, &mut *diags);
                }
                // ORTHO-LETTER-UNITS-001 (docs/04 Orthography): the letter
                // is the orthography entity; its printed case forms are a
                // `forms` attribute. A per-case row id (-upper/-lower) is
                // the ghost-duplicate-row bug, refused at bake time.
                if inst.schema == "orthography-unit"
                    && (id.ends_with("-upper") || id.ends_with("-lower"))
                {
                    diags.push(Diagnostic::new(
                        &inst.file,
                        inst.pointer.clone(),
                        "per_case_orthography_entity",
                        "orthography ids name ONE letter with its case forms as `forms`; a -upper/-lower row splits a letter into per-case entities (state/notes/LETTER-TEACHING-DESIGN-001.md rules 1-3)",
                        Severity::Error,
                    ));
                }
            }
            match inst.schema {
                "unit" => {
                    if let Some(id) = inst.value.get("id").and_then(Value::as_str) {
                        ctx.unit_ids.insert(id.to_string());
                    }
                    for (i, act) in array(&inst.value, "activities") {
                        if let Some(id) = act.get("id").and_then(Value::as_str) {
                            ctx.defined.insert(id.to_string());
                            if ctx.v2 {
                                register(
                                    &mut ctx.checked,
                                    id,
                                    &inst.file,
                                    &format!("{}/activities/{}", inst.pointer, i),
                                    &mut *diags,
                                );
                            }
                        }
                    }
                    // K-21: a declared generation contract is a hard
                    // envelope — every content/concept the unit uses
                    // must be inside it (docs/03 §12).
                    if let Some(gc) = inst.value.get("generation_contract") {
                        let mut allowed: std::collections::HashSet<&str> =
                            std::collections::HashSet::new();
                        for field in ["allowed_vocab", "allowed_grammar"] {
                            for (_, v) in array(gc, field) {
                                if let Some(s) = v.as_str() {
                                    allowed.insert(s);
                                }
                            }
                        }
                        for (i, act) in array(&inst.value, "activities") {
                            for field in ["content_refs", "concept_refs"] {
                                for (j, r) in array(act, field) {
                                    if let Some(s) = r.as_str() {
                                        if !allowed.contains(s) {
                                            diags.push(Diagnostic::new(
                                                &inst.file,
                                                format!("{}/activities/{}/{}/{}", inst.pointer, i, field, j),
                                                "content_outside_generation_contract",
                                                format!(
                                                    "{s:?} is used by the unit but not in the generation contract"
                                                ),
                                                Severity::Error,
                                            ));
                                        }
                                    }
                                }
                            }
                        }
                    }
                    // K-67/ADR-0021: a capability is a claim the app may
                    // surface, and it is meaningless unless the unit carries
                    // content items to surface. Unknown capability names
                    // never reach here: the 0.2 unit schema's enum rejects
                    // them as a `schema` Error, so a typo cannot silently
                    // disable the feature.
                    if let Some(caps) = inst.value.get("capabilities").and_then(Value::as_array) {
                        let has_content =
                            array(&inst.value, "activities").iter().any(|(_, act)| {
                                act.get("content_refs")
                                    .and_then(Value::as_array)
                                    .is_some_and(|refs| !refs.is_empty())
                            });
                        if !has_content {
                            let id = inst.value.get("id").and_then(Value::as_str).unwrap_or("");
                            for (j, cap) in caps.iter().enumerate() {
                                diags.push(Diagnostic::new(
                                    &inst.file,
                                    format!("{}/capabilities/{j}", inst.pointer),
                                    "unit_capability_items_missing",
                                    format!(
                                        "unit {id:?} declares capability {:?} but references no content items for it to introduce",
                                        cap.as_str().unwrap_or(&cap.to_string())
                                    ),
                                    Severity::Error,
                                ));
                            }
                        }
                    }
                }
                "scenario" => {
                    for (i, node) in array(&inst.value, "nodes") {
                        if let Some(id) = node.get("id").and_then(Value::as_str) {
                            ctx.defined.insert(id.to_string());
                            if ctx.v2 {
                                register(
                                    &mut ctx.checked,
                                    id,
                                    &inst.file,
                                    &format!("{}/nodes/{}", inst.pointer, i),
                                    &mut *diags,
                                );
                            }
                        }
                    }
                    if inst.v2 && self.help_guarantee_declared() {
                        // U07/ADR-0038: a ladder rung the learner can press
                        // is a promise, but strictness applies only to packs
                        // that declared `capabilities.scenario_help`; 0.2
                        // archives published before the promise stay
                        // installable.
                        scenario_help_guarantees(
                            &inst.file,
                            &inst.pointer,
                            &inst.value,
                            &mut *diags,
                        );
                        // SCENARIO-TRANSFER-001 (finding S-04): a transfer
                        // requirement is only honest if the pack carries a
                        // completable payload behind the required variants.
                        scenario_transfer_guarantees(
                            &inst.file,
                            &inst.pointer,
                            &inst.value,
                            &mut *diags,
                        );
                    }
                }
                "orthography" => {
                    for (i, s) in array(&inst.value, "scripts") {
                        if let Some(id) = s.get("id").and_then(Value::as_str) {
                            ctx.defined.insert(id.to_string());
                            if ctx.v2 {
                                register(
                                    &mut ctx.checked,
                                    id,
                                    &inst.file,
                                    &format!("{}/scripts/{}", inst.pointer, i),
                                    &mut *diags,
                                );
                            }
                        }
                    }
                }
                "phonology" => {
                    for field in ["phonotactics", "prosody"] {
                        for (i, f) in array(&inst.value, field) {
                            if let Some(id) = f.get("id").and_then(Value::as_str) {
                                ctx.defined.insert(id.to_string());
                                if ctx.v2 {
                                    register(
                                        &mut ctx.checked,
                                        id,
                                        &inst.file,
                                        &format!("{}/{}/{}", inst.pointer, field, i),
                                        &mut *diags,
                                    );
                                }
                            }
                        }
                    }
                }
                "pragmatics" => {
                    for field in ["registers", "situations"] {
                        for (i, f) in array(&inst.value, field) {
                            if let Some(id) = f.get("id").and_then(Value::as_str) {
                                ctx.defined.insert(id.to_string());
                                if ctx.v2 {
                                    register(
                                        &mut ctx.checked,
                                        id,
                                        &inst.file,
                                        &format!("{}/{}/{}", inst.pointer, field, i),
                                        &mut *diags,
                                    );
                                }
                            }
                        }
                    }
                }
                "sentence" => {
                    // Cross-field rule JSON Schema cannot express: every
                    // cloze target must occur verbatim in the sentence
                    // text, or the engine could never blank it.
                    let text = inst.value.get("text").and_then(Value::as_str).unwrap_or("");
                    for (i, t) in array(&inst.value, "cloze_targets") {
                        if let Some(target) = t.as_str() {
                            if !text.contains(target) {
                                diags.push(Diagnostic::new(
                                    &inst.file,
                                    format!("{}/cloze_targets/{}", inst.pointer, i),
                                    "cloze_target_not_in_text",
                                    format!("cloze target {target:?} does not occur in text"),
                                    Severity::Error,
                                ));
                            }
                        }
                    }
                }
                _ => {}
            }
        }
        // 0.1 structural files contribute defined ids (scenarios,
        // situations, registers, scripts, license entries) without
        // grammar checks on local names.
        for (file, doc) in &self.structural {
            collect_ids(doc, &mut Vec::new(), &mut |path, id| {
                ctx.defined.insert(id.to_string());
                if id.contains('.') {
                    register(&mut ctx.checked, id, file, path, &mut *diags);
                }
            });
        }

        // ID grammar + locale consistency for namespaced content ids.
        for (id, (file, pointer)) in &ctx.checked {
            match ContentId::parse(id) {
                Ok(_) => {
                    let first = id.split('.').next().unwrap_or("");
                    if !locale_primary.is_empty() && first != locale_primary {
                        diags.push(Diagnostic::new(
                            file,
                            pointer,
                            "locale_mismatch",
                            format!("content id {id:?} starts with {first:?} but the pack target_locale primary subtag is {locale_primary:?}"),
                            Severity::Error,
                        ));
                    }
                }
                Err(e) => diags.push(Diagnostic::new(
                    file,
                    pointer,
                    "id_grammar",
                    format!("content id {id:?} is invalid: {e}"),
                    Severity::Error,
                )),
            }
        }
    }

    /// Manifest-declared unresolved references (scaffold: info; install:
    /// error). The target set feeds check_references.
    pub(crate) fn check_declared_unresolved(
        &self,
        diags: &mut Vec<Diagnostic>,
        ctx: &mut ValidateCtx,
    ) {
        // --- declared unresolved references (manifest) ---
        if let Some(manifest) = &self.manifest {
            for (i, entry) in array(manifest, "unresolved_references") {
                let target = entry.get("target_id").and_then(Value::as_str).unwrap_or("");
                let owner = entry.get("owner_id").and_then(Value::as_str).unwrap_or("");
                let ptr = format!("/unresolved_references/{i}");
                if !target.is_empty() {
                    ctx.declared_unresolved.insert(target.to_string());
                    if ctx.mode == Mode::Install {
                        diags.push(Diagnostic::new(
                            "manifest.yaml",
                            &ptr,
                            "declared_unresolved_reference",
                            format!("declared unresolved reference to {target:?} blocks install/promotion"),
                            Severity::Error,
                        ));
                    } else {
                        diags.push(Diagnostic::new(
                            "manifest.yaml",
                            &ptr,
                            "declared_unresolved_reference",
                            format!("draft pack declares unresolved reference to {target:?}; scaffold-only"),
                            Severity::Info,
                        ));
                    }
                }
                if !owner.is_empty() && !ctx.defined.contains(owner) {
                    diags.push(Diagnostic::new(
                        "manifest.yaml",
                        &ptr,
                        "unresolved_reference",
                        format!(
                            "unresolved_references owner {owner:?} is not defined in this pack"
                        ),
                        Severity::Error,
                    ));
                }
            }
        }
    }

    /// Reference resolution: every reference field of every instance and
    /// structural document must name a defined (or declared-unresolved)
    /// id.
    pub(crate) fn check_references(&self, diags: &mut Vec<Diagnostic>, ctx: &mut ValidateCtx) {
        // --- reference resolution ---
        let ref_severity = if ctx.mode == Mode::Install {
            Severity::Error
        } else {
            Severity::Warning
        };
        for inst in &self.instances {
            for (pointer, target, field) in references(inst.schema, ctx.v2, &inst.value) {
                let pointer = format!("{}{pointer}", inst.pointer);
                if ctx.defined.contains(&target) {
                    continue;
                }
                if ctx.declared_unresolved.contains(&target) {
                    continue; // already reported above
                }
                diags.push(Diagnostic::new(
                    &inst.file,
                    pointer,
                    "unresolved_reference",
                    format!("{field} references {target:?}, which is not defined in this pack and not declared in manifest.unresolved_references"),
                    ref_severity,
                ));
            }
        }
        for (file, doc) in &self.structural {
            for (pointer, target, field) in structural_references(doc) {
                if ctx.defined.contains(&target) || ctx.declared_unresolved.contains(&target) {
                    continue;
                }
                diags.push(Diagnostic::new(
                    file,
                    pointer,
                    "unresolved_reference",
                    format!("{field} references {target:?}, which is not defined in this pack and not declared in manifest.unresolved_references"),
                    ref_severity,
                ));
            }
        }
    }

    /// Cross-file curriculum graph (PACK-002).
    pub(crate) fn check_curriculum_graph(
        &self,
        diags: &mut Vec<Diagnostic>,
        ctx: &mut ValidateCtx,
    ) {
        // --- cross-file curriculum graph (PACK-002) ---
        let graph = crate::graph::build(&self.instances, &self.structural, ctx.v2);
        diags.extend(crate::graph::check(&graph));
    }

    /// Migrated prerequisites need human review (0.2 only).
    pub(crate) fn check_migrated_prerequisites(
        &self,
        diags: &mut Vec<Diagnostic>,
        ctx: &mut ValidateCtx,
    ) {
        // --- migrated prerequisites need human review ---
        if ctx.v2 {
            for inst in &self.instances {
                if inst.schema != "goal" {
                    continue;
                }
                for (i, prereq) in array(&inst.value, "prerequisites") {
                    if prereq.get("migrated_from").is_some() {
                        diags.push(Diagnostic::new(
                            &inst.file,
                            format!("{}/prerequisites/{}", inst.pointer, i),
                            "migrated_prerequisite",
                            "prerequisite was auto-migrated from a bare 0.1 id; its dimension/state defaults require human review",
                            Severity::Warning,
                        ));
                    }
                }
            }
        }
    }
}

fn register(
    map: &mut HashMap<String, (String, String)>,
    id: &str,
    file: &str,
    pointer: &str,
    diags: &mut Vec<Diagnostic>,
) {
    if let Some((prev_file, prev_ptr)) =
        map.insert(id.to_string(), (file.to_string(), pointer.to_string()))
    {
        diags.push(Diagnostic::new(
            file,
            pointer,
            "duplicate_id",
            format!("id {id:?} is already defined at {prev_file}{prev_ptr}"),
            Severity::Error,
        ));
    }
}

/// Walk a JSON document collecting every string `id` field with its path.
fn collect_ids(doc: &Value, path: &mut Vec<String>, visit: &mut dyn FnMut(&str, &str)) {
    match doc {
        Value::Object(map) => {
            for (key, value) in map {
                if key == "id" {
                    if let Value::String(id) = value {
                        let joined = path.join("/");
                        visit(&joined, id);
                    }
                } else {
                    path.push(key.clone());
                    collect_ids(value, path, visit);
                    path.pop();
                }
            }
        }
        Value::Array(items) => {
            for (i, item) in items.iter().enumerate() {
                path.push(i.to_string());
                collect_ids(item, path, visit);
                path.pop();
            }
        }
        _ => {}
    }
}

/// References inside 0.1 structural documents (scenarios reference goals).
fn structural_references(doc: &Value) -> Vec<(String, String, &'static str)> {
    let mut out = Vec::new();
    if let Some(id) = doc.get("id").and_then(Value::as_str) {
        let _ = id; // scenario identity already collected
    }
    for (i, t) in array(doc, "target_goal_ids") {
        if let Value::String(s) = t {
            out.push((
                format!("/target_goal_ids/{i}"),
                s.clone(),
                "target_goal_ids",
            ));
        }
    }
    out
}

/// U07 (review finding): scenario support buttons must promise help AND
/// deliver it, and internal intent tokens must never be learner-facing.
/// For a 0.2 scenario document: every ladder rung whose
/// `support_level` is above 0 needs a level-matching `support` payload on EVERY node; every
/// `expected_actions` token (node-level or in a recovery branch) needs
/// a learner-facing entry in the node's `action_labels` once the pack
/// is in the labelled regime (the node declares `action_labels` or the
/// ladder has any rung > 0); and `choices` help must offer at least two
/// readable replies. 0.1-era scenario docs predate the fields and stay
/// outside these rules, and packs that never made the promise (no
/// `capabilities.scenario_help`, ADR-0038) are exempt — both gates live at
/// the call site (`inst.v2 && help_guarantee_declared`).
fn scenario_help_guarantees(file: &str, base: &str, doc: &Value, diags: &mut Vec<Diagnostic>) {
    let scenario_id = doc.get("id").and_then(Value::as_str).unwrap_or("");
    let rungs: Vec<u64> = array(doc, "support_ladder")
        .into_iter()
        .filter_map(|(_, step)| step.get("support_level").and_then(Value::as_u64))
        .filter(|level| *level > 0)
        .collect();
    for (i, node) in array(doc, "nodes") {
        let node_path = format!("{base}/nodes/{i}");
        let node_id = node.get("id").and_then(Value::as_str).unwrap_or("");

        for rung in &rungs {
            let delivered = array(node, "support")
                .iter()
                .any(|(_, s)| s.get("level").and_then(Value::as_u64) == Some(*rung));
            if !delivered {
                diags.push(Diagnostic::new(
                    file,
                    node_path.clone(),
                    "scenario_support_rung_undelivered",
                    format!(
                        "scenario {scenario_id:?} ladder level {rung} is not delivered by a support payload on node {node_id:?}"
                    ),
                    Severity::Error,
                ));
            }
        }

        if !rungs.is_empty() || node.get("action_labels").is_some() {
            let labels = node.get("action_labels").and_then(Value::as_object);
            let mut tokens: Vec<(&str, String)> = Vec::new();
            for (j, a) in array(node, "expected_actions") {
                if let Some(t) = a.as_str() {
                    tokens.push((t, format!("{node_path}/expected_actions/{j}")));
                }
            }
            for (k, branch) in array(node, "recovery") {
                for (j, a) in array(branch, "expected_actions") {
                    if let Some(t) = a.as_str() {
                        tokens.push((t, format!("{node_path}/recovery/{k}/expected_actions/{j}")));
                    }
                }
            }
            for (token, path) in tokens {
                let labelled = labels
                    .and_then(|m| m.get(token))
                    .and_then(Value::as_str)
                    .is_some_and(|s| !s.is_empty());
                if !labelled {
                    diags.push(Diagnostic::new(
                        file,
                        path,
                        "scenario_action_label_missing",
                        format!(
                            "node {node_id:?} offers the internal intent token {token:?} without a learner-facing label in action_labels"
                        ),
                        Severity::Error,
                    ));
                }
            }
        }

        for (j, s) in array(node, "support") {
            if s.get("kind").and_then(Value::as_str) == Some("choices") {
                let offered = s
                    .get("options")
                    .and_then(Value::as_array)
                    .map_or(0, |opts| opts.len());
                if offered < 2 {
                    diags.push(Diagnostic::new(
                        file,
                        format!("{node_path}/support/{j}/options"),
                        "scenario_support_choices_small",
                        format!(
                            "choices support on node {node_id:?} offers {offered} option(s); a choice list needs at least 2 readable replies"
                        ),
                        Severity::Error,
                    ));
                }
            }
        }
    }
}

/// SCENARIO-TRANSFER-001 (finding S-04): `transfer_variants_required` is
/// a promise that the learner can actually DO the transfers, not a
/// checkbox gate. In the same gated regime as the U07 help guarantees
/// (`inst.v2 && help_guarantee_declared`), a scenario requiring N
/// transfer variants must declare at least N variants carrying a
/// completable `payload` (recall or walk). A pack that cannot honour
/// the requirement must set it to 0 — the requirement, not the
/// practice, is what comes off.
fn scenario_transfer_guarantees(file: &str, base: &str, doc: &Value, diags: &mut Vec<Diagnostic>) {
    let scenario_id = doc.get("id").and_then(Value::as_str).unwrap_or("");
    let required = doc
        .get("transfer_variants_required")
        .and_then(Value::as_u64)
        .unwrap_or(0);
    if required == 0 {
        return;
    }
    let variants = array(doc, "transfer_variants");
    let with_payload = variants
        .iter()
        .filter(|(_, v)| v.get("payload").and_then(Value::as_object).is_some())
        .count();
    if (with_payload as u64) < required {
        diags.push(Diagnostic::new(
            file,
            format!("{base}/transfer_variants_required"),
            "scenario_transfer_payload_missing",
            format!(
                "scenario {scenario_id:?} requires {required} transfer variant(s) but only \
                 {with_payload} carry a completable payload — a transfer is practice, not a \
                 checkbox (finding S-04): add recall/walk payloads to the required variants, \
                 or remove the requirement"
            ),
            Severity::Error,
        ));
    }
}
