//! Source-provenance and license/redistribution audit + the attribution
//! report (PACK-003/PACK-005, docs/10). Carved from `audit.rs` as a pure
//! move (REFACTOR-PACK-VALIDATE-001, review §4): `audit_sources`
//! (provenance completeness), `audit_licenses` (v1/v2 license audit),
//! and the attribution report builder.

use crate::diagnose::{Diagnostic, Severity};
use crate::pack::Pack;
use serde::Serialize;
use serde_json::Value;
use std::collections::HashMap;

#[derive(Serialize, Clone, Debug)]
pub struct AttributionEntry {
    pub source_id: String,
    pub title: String,
    pub license: String,
    pub attribution: String,
}

fn unknown_license(spdx: Option<&str>) -> bool {
    match spdx {
        None => true,
        Some(s) => {
            let s = s.trim();
            s.is_empty()
                || s.eq_ignore_ascii_case("unknown")
                || s.eq_ignore_ascii_case("tbd")
                || s == "null"
        }
    }
}

/// The three obligations a Creative-Commons-style id can impose on downstream
/// copies. This is the toolchain's only licence comparison and it answers one
/// question: does the licence a pack declares for its material drop an
/// obligation the source's licence imposes? Ids outside this table —
/// proprietary terms, "All rights reserved", a bespoke pack licence — are
/// deliberately left unjudged rather than guessed at. LIC-002,
/// docs/adr/0028-license-permissiveness-detection.md.
#[derive(Clone, Copy, PartialEq, Eq, Debug)]
struct Obligations {
    share_alike: bool,
    non_commercial: bool,
    no_derivatives: bool,
}

/// LIC-002 data constants (docs/adr/0028-license-permissiveness-detection.md):
/// the ids that impose no downstream obligations at all, and the CC-family
/// suffix that imposes each obligation a declared licence can drop. Ids
/// outside this table stay unjudged (see `Obligations`).
const CC0_IDS: [&str; 2] = ["CC0", "CC0-1.0"];
const CC_SHARE_ALIKE_SUFFIX: &str = "-SA";
const CC_NON_COMMERCIAL_SUFFIX: &str = "-NC";
const CC_NO_DERIVATIVES_SUFFIX: &str = "-ND";

fn obligations(spdx: Option<&str>) -> Option<Obligations> {
    if unknown_license(spdx) {
        return None;
    }
    let dashes = spdx?.trim().to_ascii_uppercase().replace(' ', "-");
    if CC0_IDS.contains(&dashes.as_str()) {
        return Some(Obligations {
            share_alike: false,
            non_commercial: false,
            no_derivatives: false,
        });
    }
    if !dashes.starts_with("CC-BY") {
        return None;
    }
    Some(Obligations {
        share_alike: dashes.contains(CC_SHARE_ALIKE_SUFFIX),
        non_commercial: dashes.contains(CC_NON_COMMERCIAL_SUFFIX),
        no_derivatives: dashes.contains(CC_NO_DERIVATIVES_SUFFIX),
    })
}

/// Names the obligations `source` imposes that `declared` does not carry.
/// `None` means "not comparable" or "nothing dropped" — the two are
/// intentionally indistinguishable here, because neither is a finding.
fn dropped_obligations(source: Option<&str>, declared: Option<&str>) -> Option<String> {
    let (s, d) = (obligations(source)?, obligations(declared)?);
    let mut lost: Vec<&str> = Vec::new();
    if s.share_alike && !d.share_alike {
        lost.push("ShareAlike");
    }
    if s.non_commercial && !d.non_commercial {
        lost.push("NonCommercial");
    }
    if s.no_derivatives && !d.no_derivatives {
        lost.push("NoDerivatives");
    }
    if lost.is_empty() {
        return None;
    }
    Some(lost.join(" + "))
}

impl Pack {
    /// Source provenance completeness audit (PACK-005 `audit-sources`).
    pub fn audit_sources(&self) -> Vec<Diagnostic> {
        let mut referenced: std::collections::HashSet<String> = std::collections::HashSet::new();
        for inst in &self.instances {
            for (_, target, field) in crate::pack::references(inst.schema, inst.v2, &inst.value) {
                if field == "sources" || field == "scope.source_id" {
                    referenced.insert(target);
                }
            }
        }
        let mut diags = Vec::new();
        for inst in self.instances.iter().filter(|i| i.schema == "source-entry") {
            let v = &inst.value;
            let id = v.get("id").and_then(Value::as_str).unwrap_or("?");
            if v.get("url").and_then(Value::as_str).is_none() {
                diags.push(Diagnostic::new(
                    &inst.file,
                    inst.pointer.clone(),
                    "source_missing_url",
                    format!("source {id:?} records no URL/DOI locator (docs/10 source registry)"),
                    Severity::Warning,
                ));
            }
            if v.get("retrieved").is_none() {
                diags.push(Diagnostic::new(
                    &inst.file,
                    inst.pointer.clone(),
                    "source_missing_retrieved",
                    format!("source {id:?} records no accessed/retrieved date"),
                    Severity::Warning,
                ));
            }
            let reference_only = v
                .get("access")
                .and_then(|a| a.get("mode"))
                .and_then(Value::as_str)
                == Some("reference-only");
            let redistribution = v
                .get("use")
                .and_then(|u| u.get("redistribution_allowed"))
                .and_then(Value::as_bool);
            if reference_only && redistribution == Some(true) {
                diags.push(Diagnostic::new(
                    &inst.file,
                    format!("{}/use", inst.pointer),
                    "source_terms_inconsistent",
                    format!("source {id:?} is access mode reference-only but claims redistribution_allowed true; verify exact upstream terms"),
                    Severity::Warning,
                ));
            }
            if !referenced.contains(id) {
                diags.push(Diagnostic::new(
                    &inst.file,
                    inst.pointer.clone(),
                    "unused_source",
                    format!("source {id:?} is not referenced by any content record"),
                    Severity::Info,
                ));
            }
        }
        diags
    }

    /// License/redistribution audit + attribution report.
    pub fn audit_licenses(&self) -> (Vec<Diagnostic>, Vec<AttributionEntry>) {
        if self.schema_version() == "0.1" {
            self.audit_v1()
        } else {
            self.audit_v2()
        }
    }

    fn audit_v2(&self) -> (Vec<Diagnostic>, Vec<AttributionEntry>) {
        let mut diags = Vec::new();
        let sources: HashMap<&str, &Value> = self
            .instances
            .iter()
            .filter(|i| i.schema == "source-entry")
            .filter_map(|i| {
                i.value
                    .get("id")
                    .and_then(Value::as_str)
                    .map(|id| (id, &i.value))
            })
            .collect();

        for inst in self
            .instances
            .iter()
            .filter(|i| i.schema == "license-inventory")
        {
            let id = inst.value.get("id").and_then(Value::as_str).unwrap_or("?");
            let kind = inst
                .value
                .get("scope")
                .and_then(|s| s.get("kind"))
                .and_then(Value::as_str)
                .unwrap_or("");
            let lic = inst.value.get("license");
            let spdx = lic.and_then(|l| l.get("spdx")).and_then(Value::as_str);
            if lic.and_then(|l| l.get("pending")).and_then(Value::as_bool) == Some(true) {
                diags.push(Diagnostic::new(
                    &inst.file,
                    format!("{}/license", inst.pointer),
                    "license_pending",
                    format!("inventory entry {id:?} has a pending license (owner decision LIC-001); reference build blocked"),
                    Severity::Error,
                ));
            } else if unknown_license(spdx) {
                diags.push(Diagnostic::new(
                    &inst.file,
                    format!("{}/license", inst.pointer),
                    "missing_license",
                    format!("inventory entry {id:?} has no resolvable license (spdx missing/unknown); reference build blocked"),
                    Severity::Error,
                ));
            }

            if kind == "pack-original"
                && inst
                    .value
                    .get("redistribution_allowed")
                    .and_then(Value::as_bool)
                    != Some(true)
            {
                diags.push(Diagnostic::new(
                    &inst.file,
                    inst.pointer.clone(),
                    "original_redistribution_blocked",
                    format!("original content {id:?} may not be redistributed until the owner resolves licensing (LIC-001)"),
                    Severity::Error,
                ));
            }

            if kind == "derived-from-source" || kind == "third-party-asset" {
                let src_id = inst
                    .value
                    .get("scope")
                    .and_then(|s| s.get("source_id"))
                    .and_then(Value::as_str);
                let Some(src_id) = src_id else {
                    diags.push(Diagnostic::new(
                        &inst.file,
                        format!("{}/scope", inst.pointer),
                        "missing_source_record",
                        format!("third-party inventory entry {id:?} must reference a source record (require_source_record)"),
                        Severity::Error,
                    ));
                    continue;
                };
                let Some(src) = sources.get(src_id) else {
                    diags.push(Diagnostic::new(
                        &inst.file,
                        format!("{}/scope/source_id", inst.pointer),
                        "unknown_source",
                        format!("inventory entry {id:?} references unknown source {src_id:?}"),
                        Severity::Error,
                    ));
                    continue;
                };
                let src_redistribution = src
                    .get("use")
                    .and_then(|u| u.get("redistribution_allowed"))
                    .and_then(Value::as_bool);
                if src_redistribution != Some(true) {
                    diags.push(Diagnostic::new(
                        &inst.file,
                        format!("{}/scope/source_id", inst.pointer),
                        "blocked_redistribution",
                        format!("source {src_id:?} does not permit redistribution, but {id:?} bundles/derives from it"),
                        Severity::Error,
                    ));
                }
                if kind == "third-party-asset"
                    && src
                        .get("access")
                        .and_then(|a| a.get("mode"))
                        .and_then(Value::as_str)
                        == Some("reference-only")
                {
                    diags.push(Diagnostic::new(
                        &inst.file,
                        format!("{}/scope", inst.pointer),
                        "reference_only_bundled",
                        format!("source {src_id:?} is reference-only and cannot be marked as a bundled asset ({id:?})"),
                        Severity::Error,
                    ));
                }
                if unknown_license(
                    src.get("license")
                        .and_then(|l| l.get("spdx"))
                        .and_then(Value::as_str),
                ) {
                    diags.push(Diagnostic::new(
                        &inst.file,
                        format!("{}/scope/source_id", inst.pointer),
                        "missing_license",
                        format!("source {src_id:?} has no resolvable license for bundled/derived content {id:?}"),
                        Severity::Error,
                    ));
                }
                // LIC-002: the direction 0.4.0 lost — a BY-SA source with the
                // derived work declared under BY. Info severity, not Warning:
                // the reference packs still carry an unresolved terms decision
                // (owner gate O-01(a)), so this reports rather than blocks.
                // docs/adr/0028-license-permissiveness-detection.md records the
                // promotion path.
                if let Some(lost) = dropped_obligations(
                    src.get("license")
                        .and_then(|l| l.get("spdx"))
                        .and_then(Value::as_str),
                    spdx,
                ) {
                    diags.push(Diagnostic::new(
                        &inst.file,
                        format!("{}/license/spdx", inst.pointer),
                        "license_less_permissive_than_source",
                        format!(
                            "derived material {id:?} is declared {} but cites source {src_id:?} under {}; the declaration drops {}",
                            spdx.unwrap_or("?"),
                            src.get("license")
                                .and_then(|l| l.get("spdx"))
                                .and_then(Value::as_str)
                                .unwrap_or("?"),
                            lost
                        ),
                        Severity::Info,
                    ));
                }

                let attribution_required = src
                    .get("use")
                    .and_then(|u| u.get("attribution_required"))
                    .and_then(Value::as_bool)
                    != Some(false);
                let has_attribution = inst
                    .value
                    .get("attribution")
                    .and_then(Value::as_str)
                    .is_some()
                    || src
                        .get("use")
                        .and_then(|u| u.get("attribution_text"))
                        .and_then(Value::as_str)
                        .is_some();
                if attribution_required && !has_attribution {
                    diags.push(Diagnostic::new(
                        &inst.file,
                        inst.pointer.clone(),
                        "missing_attribution",
                        format!("source {src_id:?} requires attribution but inventory entry {id:?} carries none"),
                        Severity::Error,
                    ));
                }
            }
        }

        // The same direction at the level a learner sees: the manifest's
        // declared content licence versus every source the pack contributes
        // from. A ShareAlike or NonCommercial source obliges the whole derived
        // work, so a pack cannot declare BY over one. Sources in
        // `access.mode: reference-only` are skipped: they contribute no
        // distributed material (the audit rejects a bundled asset that cites
        // one), so a CC0 declaration over a verification pointer is honest, not
        // a dropped obligation.
        let manifest_inst = self
            .instances
            .iter()
            .find(|i| i.schema == "language-pack-manifest");
        if let Some(manifest) = self.manifest.as_ref().zip(manifest_inst.as_ref()) {
            let declared = manifest
                .0
                .get("license")
                .and_then(|l| l.get("content_license"))
                .and_then(Value::as_str)
                .filter(|s| !unknown_license(Some(*s)));
            if let Some(declared) = declared {
                for inst in self.instances.iter().filter(|i| i.schema == "source-entry") {
                    let Some(src_id) = inst.value.get("id").and_then(Value::as_str) else {
                        continue;
                    };
                    let source_spdx = inst
                        .value
                        .get("license")
                        .and_then(|l| l.get("spdx"))
                        .and_then(Value::as_str);
                    if inst
                        .value
                        .get("access")
                        .and_then(|a| a.get("mode"))
                        .and_then(Value::as_str)
                        == Some("reference-only")
                    {
                        continue;
                    }
                    let Some(lost) = dropped_obligations(source_spdx, Some(declared)) else {
                        continue;
                    };
                    diags.push(Diagnostic::new(
                        &manifest.1.file,
                        "/license/content_license",
                        "license_less_permissive_than_source",
                        format!(
                            "pack content_license {declared:?} drops {lost} imposed by cited source {src_id:?} ({}); the derived work has to carry those terms",
                            source_spdx.unwrap_or("?")
                        ),
                        Severity::Info,
                    ));
                }
            }
        }

        let report = build_report(&self.instances);
        (diags, report)
    }

    fn audit_v1(&self) -> (Vec<Diagnostic>, Vec<AttributionEntry>) {
        let mut diags = Vec::new();
        for (file, doc) in &self.structural {
            if file != "LICENSES.yaml" {
                continue;
            }
            if let Some(orig) = doc.get("pack_original_content") {
                if orig.get("redistribution").and_then(Value::as_bool) != Some(true) {
                    diags.push(Diagnostic::new(
                        file,
                        "/pack_original_content",
                        "original_redistribution_blocked",
                        "original content may not be redistributed until the owner resolves licensing (LIC-001)",
                        Severity::Error,
                    ));
                }
                if orig
                    .get("status")
                    .and_then(Value::as_str)
                    .map(str::to_lowercase)
                    .unwrap_or_default()
                    .contains("pending")
                {
                    diags.push(Diagnostic::new(
                        file,
                        "/pack_original_content/status",
                        "license_pending",
                        "original content license is an unresolved owner decision (LIC-001)",
                        Severity::Warning,
                    ));
                }
            }
        }
        for inst in self.instances.iter().filter(|i| i.schema == "source-entry") {
            let id = inst.value.get("id").and_then(Value::as_str).unwrap_or("?");
            let status = inst
                .value
                .get("redistribution")
                .and_then(Value::as_str)
                .unwrap_or("unknown");
            if status == "unknown" {
                diags.push(Diagnostic::new(
                    &inst.file,
                    format!("{}/redistribution", inst.pointer),
                    "unknown_redistribution",
                    format!(
                        "source {id:?} has unknown redistribution status; reference build blocked"
                    ),
                    Severity::Error,
                ));
            }
            if status == "allowed"
                && inst
                    .value
                    .get("license")
                    .and_then(Value::as_str)
                    .map(str::to_owned)
                    .is_none()
            {
                diags.push(Diagnostic::new(
                    &inst.file,
                    format!("{}/license", inst.pointer),
                    "missing_license",
                    format!(
                        "source {id:?} claims redistribution is allowed but records no license"
                    ),
                    Severity::Error,
                ));
            }
        }
        let report = self
            .instances
            .iter()
            .filter(|i| i.schema == "source-entry")
            .map(|i| AttributionEntry {
                source_id: i
                    .value
                    .get("id")
                    .and_then(Value::as_str)
                    .unwrap_or("")
                    .to_string(),
                title: i
                    .value
                    .get("title")
                    .and_then(Value::as_str)
                    .unwrap_or("")
                    .to_string(),
                license: i
                    .value
                    .get("license")
                    .and_then(Value::as_str)
                    .unwrap_or("unknown")
                    .to_string(),
                attribution: i
                    .value
                    .get("attribution")
                    .and_then(Value::as_str)
                    .unwrap_or("")
                    .to_string(),
            })
            .collect();
        (diags, report)
    }
}

fn build_report(instances: &[crate::pack::Instance]) -> Vec<AttributionEntry> {
    let mut report = Vec::new();
    let mut by_source: HashMap<String, String> = HashMap::new();
    for inst in instances.iter().filter(|i| i.schema == "license-inventory") {
        if let (Some(src), Some(attr)) = (
            inst.value
                .get("scope")
                .and_then(|s| s.get("source_id"))
                .and_then(Value::as_str),
            inst.value.get("attribution").and_then(Value::as_str),
        ) {
            by_source.insert(src.to_string(), attr.to_string());
        }
    }
    for inst in instances.iter().filter(|i| i.schema == "source-entry") {
        let v = &inst.value;
        if v.get("use")
            .and_then(|u| u.get("attribution_required"))
            .and_then(Value::as_bool)
            == Some(false)
        {
            continue;
        }
        let id = v
            .get("id")
            .and_then(Value::as_str)
            .unwrap_or("")
            .to_string();
        let attribution = by_source
            .get(&id)
            .cloned()
            .or_else(|| {
                v.get("use")
                    .and_then(|u| u.get("attribution_text"))
                    .and_then(Value::as_str)
                    .map(str::to_string)
            })
            .unwrap_or_else(|| "attribution required; text missing".to_string());
        report.push(AttributionEntry {
            source_id: id,
            title: v
                .get("title")
                .and_then(Value::as_str)
                .unwrap_or("")
                .to_string(),
            license: v
                .get("license")
                .and_then(|l| l.get("spdx"))
                .and_then(Value::as_str)
                .unwrap_or("unknown")
                .to_string(),
            attribution,
        });
    }
    report.sort_by(|a, b| a.source_id.cmp(&b.source_id));
    report
}
