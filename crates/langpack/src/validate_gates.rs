//! Gate and promotion check families (REFACTOR-PACK-VALIDATE-001, review
//! §4). Carved from `Pack::validate` as a pure move: environment unlock
//! rules (ADR-0018), unit phase gates (K-70/ADR-0022), install-mode
//! promotion gates, and trust-promotion enforcement (REVIEW-001,
//! docs/16). The emission order is pinned by validate()'s call list.

use crate::diagnose::{Diagnostic, Severity};
use crate::pack::{Instance, Mode, Pack, ValidateCtx, array};
use serde_json::Value;
use std::collections::{HashMap, HashSet};

impl Pack {
    /// Environment unlock rules (ADR-0018): every content_id must be a
    /// content id this pack declares.
    pub(crate) fn check_environments(&self, diags: &mut Vec<Diagnostic>, ctx: &mut ValidateCtx) {
        // --- environment unlock rules (ADR-0018): every content_id must be
        // a content id this pack declares. Unlike ordinary references, a
        // dangling unlock target is never a warning: the environment could
        // never unlock, and no draft workflow needs forward references here.
        // A `comprehension-listening` rule additionally needs the pack to
        // declare audio for that content when it declares any audio at all —
        // otherwise the requirement asks for a capability no activity in this
        // pack can ever record (ADR-0016).
        let declared_media: HashSet<&str> = self
            .instances
            .iter()
            .filter(|i| i.schema == "media-asset")
            .filter_map(|i| i.value.get("id").and_then(Value::as_str))
            .collect();
        let mut env_ids: HashSet<&str> = HashSet::new();
        for inst in self.instances.iter().filter(|i| i.schema == "environment") {
            if let Some(id) = inst.value.get("id").and_then(Value::as_str) {
                if !env_ids.insert(id) {
                    diags.push(Diagnostic::new(
                        &inst.file,
                        format!("{}/id", inst.pointer),
                        "duplicate_environment_id",
                        format!("environment id {id:?} is defined more than once in this pack"),
                        Severity::Error,
                    ));
                }
            }
            for (i, req) in array(&inst.value, "requires") {
                let Some(target) = req.get("content_id").and_then(Value::as_str) else {
                    continue;
                };
                if ctx.checked.contains_key(target) {
                    diags.extend(environment_requirement_check(
                        inst,
                        i,
                        target,
                        req,
                        &declared_media,
                    ));
                    continue;
                }
                diags.push(Diagnostic::new(
                    &inst.file,
                    format!("{}/requires/{i}/content_id", inst.pointer),
                    "environment_unknown_content",
                    format!("environment requires content id {target:?}, which is not a content id declared by this pack"),
                    Severity::Error,
                ));
            }
        }
    }

    /// Unit phase gates (K-70/ADR-0022): self-gates, non-unit targets,
    /// and gate cycles.
    pub(crate) fn check_unit_gates(&self, diags: &mut Vec<Diagnostic>, ctx: &mut ValidateCtx) {
        // --- unit phase gates (K-70/ADR-0022) ---
        // `requires_unit: [{unit, state}]` defers NEW selection of a unit's
        // items until every content item the named unit schedules has reached
        // at least `state`. An entry naming something that is not a declared
        // unit, naming the unit itself, or closing a cycle of gates locks the
        // gated content forever, so those are Errors in every mode — the same
        // posture as ADR-0018's unlock rules: no draft workflow needs them,
        // and a permanently-locked gate can never pass. Dangling ids still
        // travel the ordinary unresolved_reference path.
        let mut gate_edges: HashMap<&str, Vec<&str>> = HashMap::new();
        for inst in self.instances.iter().filter(|i| i.schema == "unit") {
            let Some(id) = inst.value.get("id").and_then(Value::as_str) else {
                continue;
            };
            for (i, gate) in array(&inst.value, "requires_unit") {
                let Some(target) = gate.get("unit").and_then(Value::as_str) else {
                    continue;
                };
                if !ctx.defined.contains(target) {
                    continue; // already reported by reference resolution
                }
                if target == id {
                    diags.push(Diagnostic::new(
                        &inst.file,
                        format!("{}/requires_unit/{i}/unit", inst.pointer),
                        "unit_gate_self_reference",
                        format!(
                            "unit {id:?} gates its NEW material on itself: its content could never be introduced"
                        ),
                        Severity::Error,
                    ));
                    continue;
                }
                if !ctx.unit_ids.contains(target) {
                    diags.push(Diagnostic::new(
                        &inst.file,
                        format!("{}/requires_unit/{i}/unit", inst.pointer),
                        "unit_gate_not_a_unit",
                        format!(
                            "unit {id:?} gates its NEW material on {target:?}, which this pack declares but which is not a unit"
                        ),
                        Severity::Error,
                    ));
                    continue;
                }
                gate_edges.entry(id).or_default().push(target);
            }
        }
        // A gate cycle locks every unit on it forever: each waits on content
        // that can never be introduced, so none of them can ever seed.
        for inst in self.instances.iter().filter(|i| i.schema == "unit") {
            let Some(id) = inst.value.get("id").and_then(Value::as_str) else {
                continue;
            };
            let part_of_cycle = gate_edges
                .get(id)
                .is_some_and(|targets| targets.iter().any(|t| gate_reaches(&gate_edges, t, id)));
            if part_of_cycle {
                diags.push(Diagnostic::new(
                    &inst.file,
                    format!("{}/requires_unit", inst.pointer),
                    "unit_gate_cycle",
                    format!(
                        "unit {id:?} takes part in a requires_unit gate cycle: the units in a cycle wait on each other forever and can never introduce NEW material"
                    ),
                    Severity::Error,
                ));
            }
        }
    }

    /// Install-mode promotion gates: redistribution, license inventory,
    /// pending licenses, provenance sources.
    pub(crate) fn check_promotion_gates(&self, diags: &mut Vec<Diagnostic>, ctx: &mut ValidateCtx) {
        // --- install-mode promotion gates ---
        if ctx.mode == Mode::Install {
            if let Some(manifest) = &self.manifest {
                let allowed = manifest
                    .get("license")
                    .and_then(|l| l.get("redistribution_allowed"))
                    .and_then(Value::as_bool)
                    .unwrap_or(false);
                if !allowed {
                    diags.push(Diagnostic::new(
                        "manifest.yaml",
                        "/license",
                        "redistribution_blocked",
                        "manifest.license.redistribution_allowed must be true for install; resolve the license inventory first (LIC-001)",
                        Severity::Error,
                    ));
                }
            }
            let licenses: Vec<&Instance> = self
                .instances
                .iter()
                .filter(|i| i.schema == "license-inventory")
                .collect();
            if licenses.is_empty() {
                diags.push(Diagnostic::new(
                    "licenses.jsonl",
                    "",
                    "license_inventory_missing",
                    "install requires a non-empty licenses.jsonl (0.1 packs must migrate first)",
                    Severity::Error,
                ));
            }
            for inst in &self.instances {
                if inst.schema == "license-inventory" {
                    if inst
                        .value
                        .get("redistribution_allowed")
                        .and_then(Value::as_bool)
                        == Some(false)
                    {
                        diags.push(Diagnostic::new(
                            &inst.file,
                            inst.pointer.clone(),
                            "license_redistribution_blocked",
                            format!("inventory entry {:?} forbids redistribution; install is blocked until resolved", inst.value.get("id").and_then(Value::as_str).unwrap_or("?")),
                            Severity::Error,
                        ));
                    }
                    if inst
                        .value
                        .get("license")
                        .and_then(|l| l.get("pending"))
                        .and_then(Value::as_bool)
                        == Some(true)
                    {
                        diags.push(Diagnostic::new(
                            &inst.file,
                            format!("{}/license", inst.pointer),
                            "license_pending",
                            "license selection is pending (owner decision LIC-001); install is blocked",
                            Severity::Error,
                        ));
                    }
                }
            }
            if !self.instances.iter().any(|i| i.schema == "source-entry") {
                diags.push(Diagnostic::new(
                    "sources.jsonl",
                    "",
                    "sources_missing",
                    "install requires provenance sources in sources.jsonl",
                    Severity::Error,
                ));
            }
        }
    }

    /// Trust-promotion enforcement (REVIEW-001 GitHub review flow):
    /// items claiming validated/verified need a qualifying approved
    /// review record (docs/16).
    pub(crate) fn check_trust_promotion(&self, diags: &mut Vec<Diagnostic>, ctx: &mut ValidateCtx) {
        // Trust promotion enforcement (REVIEW-001 GitHub review flow):
        // items claiming `validated`/`verified` must be targeted by an
        // approved review record in reviews.jsonl with a qualifying
        // reviewer category. ai-assisted/automated-check records may
        // document screening but never promote content (docs/16).
        {
            let mut approvals: HashMap<&str, Vec<&str>> = HashMap::new();
            for inst in &self.instances {
                if inst.schema != "review-record" {
                    continue;
                }
                let outcome = inst.value.get("outcome").and_then(Value::as_str);
                if !matches!(outcome, Some("approved") | Some("approved-with-notes")) {
                    continue;
                }
                if let (Some(t), Some(c)) = (
                    inst.value.get("target_id").and_then(Value::as_str),
                    inst.value.get("reviewer_category").and_then(Value::as_str),
                ) {
                    approvals.entry(t).or_default().push(c);
                }
            }
            for inst in &self.instances {
                let (Some(status), Some(id)) = (
                    inst.value.get("status").and_then(Value::as_str),
                    inst.value.get("id").and_then(Value::as_str),
                ) else {
                    continue;
                };
                let qualified = match status {
                    "validated" => Some("qualified human or community reviewer"),
                    "verified" => Some("qualified-human-expert or qualified-human-native-speaker"),
                    _ => None,
                };
                let Some(needed) = qualified else { continue };
                let cats: &[&str] = approvals.get(id).map(|v| v.as_slice()).unwrap_or(&[]);
                let ok = match status {
                    "validated" => cats.iter().any(|c| {
                        matches!(
                            *c,
                            "qualified-human-expert"
                                | "qualified-human-native-speaker"
                                | "community-reviewer"
                        )
                    }),
                    _ => cats.iter().any(|c| {
                        matches!(
                            *c,
                            "qualified-human-expert" | "qualified-human-native-speaker"
                        )
                    }),
                };
                if !ok {
                    diags.push(Diagnostic::new(
                        &inst.file,
                        inst.pointer.clone(),
                        "review_promotion_unsupported",
                        format!(
                            "item {id} claims status `{status}` but reviews.jsonl has no approved record from a qualifying reviewer category ({needed}); flip status only together with the review record"
                        ),
                        if ctx.mode == Mode::Install {
                            Severity::Error
                        } else {
                            Severity::Warning
                        },
                    ));
                }
            }
        }
    }
}

/// K-70/ADR-0022: reachability along `requires_unit` gate edges, for the
/// cycle check. Edges only exist from gated units, so every unit in a cycle
/// is a key in `edges`.
fn gate_reaches(edges: &HashMap<&str, Vec<&str>>, from: &str, target: &str) -> bool {
    let mut stack = vec![from];
    let mut seen: HashSet<&str> = HashSet::new();
    while let Some(node) = stack.pop() {
        if node == target {
            return true;
        }
        if seen.insert(node) {
            if let Some(next) = edges.get(node) {
                stack.extend(next.iter().copied());
            }
        }
    }
    false
}

/// One environment requirement checked against the pack's own declarations
/// (ADR-0018). A listening requirement is only satisfiable if the pack
/// declares audio for that content — checked only when the pack declares
/// audio at all, because an unbuilt media set is a legitimate draft state
/// (ADR-0016), while a pack that ships audio for hundreds of sentences and
/// points a listening rule at one without audio has a place that can never
/// open.
fn environment_requirement_check(
    inst: &Instance,
    index: usize,
    target: &str,
    req: &Value,
    declared_media: &HashSet<&str>,
) -> Vec<Diagnostic> {
    if declared_media.is_empty() {
        return Vec::new();
    }
    if req.get("modality").and_then(Value::as_str) != Some("comprehension-listening") {
        return Vec::new();
    }
    if declared_media.contains(target) {
        return Vec::new();
    }
    vec![Diagnostic::new(
        &inst.file,
        format!("{}/requires/{index}/content_id", inst.pointer),
        "environment_listening_without_audio",
        format!(
            "environment requires comprehension-listening on {target:?}, but this pack declares no audio for it, so the requirement can never be met"
        ),
        Severity::Error,
    )]
}
