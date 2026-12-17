//! Schema-contract check families (REFACTOR-PACK-VALIDATE-001, review §4).
//! Carved from `Pack::validate` as a pure move: the layout preamble
//! (parse failures, unknown files, missing manifest), the jsonschema
//! pass, and the manifest-level contract checks (engine range,
//! scripts, world declaration). The emission order is pinned by
//! validate()'s call list — do not reorder without re-running the
//! parity gate.

use crate::diagnose::{Diagnostic, Severity};
use crate::pack::{Pack, ValidateCtx, array};
use lts_domain::EngineCompat;
use serde_json::Value;

impl Pack {
    /// Layout preamble: parse failures, unknown files, missing manifest.
    pub(crate) fn check_preamble(&self, diags: &mut Vec<Diagnostic>, ctx: &mut ValidateCtx) {
        for (file, msg) in &self.parse_errors {
            diags.push(Diagnostic::new(
                file,
                "",
                "parse_error",
                msg.clone(),
                Severity::Error,
            ));
        }
        for file in &self.unknown_files {
            diags.push(Diagnostic::new(
                file,
                "",
                "unknown_file",
                format!(
                    "path is not part of the {ver} pack layout contract (see schemas/README.md)",
                    ver = if ctx.v2 { "0.2" } else { "0.1" }
                ),
                Severity::Warning,
            ));
        }
        if self.manifest.is_none() {
            diags.push(Diagnostic::new(
                "manifest.yaml",
                "",
                "manifest_missing",
                "pack root must contain manifest.yaml",
                Severity::Error,
            ));
        }
    }

    /// Schema validation against the embedded contract schemas.
    pub(crate) fn check_schema(&self, diags: &mut Vec<Diagnostic>, ctx: &mut ValidateCtx) {
        // --- schema validation ---
        let schemas = ctx.schemas;
        for inst in &self.instances {
            let entry = ctx
                .validators
                .entry((inst.schema, inst.v2))
                .or_insert_with(|| schemas.validator(inst.schema, inst.v2));
            match entry {
                Ok(validator) => {
                    for err in validator.iter_errors(&inst.value) {
                        let path = format!("{}{}", inst.pointer, err.instance_path());
                        diags.push(Diagnostic::new(
                            &inst.file,
                            path,
                            "schema",
                            err.to_string(),
                            Severity::Error,
                        ));
                    }
                }
                Err(e) => diags.push(Diagnostic::new(
                    &inst.file,
                    "",
                    "internal",
                    e.clone(),
                    Severity::Error,
                )),
            }
        }
    }

    /// Engine compatibility: declared range sanity, then the running
    /// engine version against the pack's compatibility requirement.
    pub(crate) fn check_engine_compat(&self, diags: &mut Vec<Diagnostic>, ctx: &mut ValidateCtx) {
        // --- engine compatibility ---
        if let Some(manifest) = &self.manifest {
            if let Some(engine) = manifest.get("engine") {
                let min = engine.get("min_version").and_then(Value::as_str);
                let max = engine.get("max_version_exclusive").and_then(Value::as_str);
                if let (Some(min), Some(max)) = (min, max) {
                    let min_v = semver::Version::parse(min);
                    let max_v = semver::Version::parse(max);
                    if let (Ok(min_v), Ok(max_v)) = (min_v, max_v) {
                        if min_v >= max_v {
                            diags.push(Diagnostic::new(
                                "manifest.yaml",
                                "/engine",
                                "engine_range",
                                format!("engine.min_version {min:?} must be lower than engine.max_version_exclusive {max:?}"),
                                Severity::Error,
                            ));
                        }
                    }
                }
                if let Some(engine_version) = ctx.engine_version {
                    if let Some(req) = compat_requirement(min, max) {
                        match EngineCompat::parse(&req) {
                            Ok(compat) => {
                                if let Ok(v) = semver::Version::parse(engine_version) {
                                    if !compat.matches(&v) {
                                        diags.push(Diagnostic::new(
                                            "manifest.yaml",
                                            "/engine",
                                            "engine_incompatible",
                                            format!("engine {engine_version:?} does not satisfy pack compatibility {req:?}"),
                                            Severity::Error,
                                        ));
                                    }
                                }
                            }
                            Err(e) => diags.push(Diagnostic::new(
                                "manifest.yaml",
                                "/engine",
                                "engine_range",
                                e.to_string(),
                                Severity::Error,
                            )),
                        }
                    }
                }
            }
        }
    }

    /// Manifest scripts vs orthography (0.2 only; 0.1 used display
    /// names, a known legacy quirk): every scripts entry must be a
    /// script id declared in language/orthography.yaml.
    pub(crate) fn check_manifest_scripts(
        &self,
        diags: &mut Vec<Diagnostic>,
        ctx: &mut ValidateCtx,
    ) {
        if ctx.v2 {
            if let Some(manifest) = &self.manifest {
                for (i, script) in array(manifest, "scripts") {
                    let Some(script) = script.as_str() else {
                        continue;
                    };
                    if !ctx.defined.contains(script) {
                        diags.push(Diagnostic::new(
                            "manifest.yaml",
                            format!("/scripts/{i}"),
                            "script_unknown",
                            format!("manifest scripts entry {script:?} must be a script id declared in language/orthography.yaml"),
                            Severity::Error,
                        ));
                    }
                }
            }
        }
    }

    /// World declaration vs collection (ADR-0018): a manifest may opt
    /// into the world collection by naming it; naming it without
    /// shipping parsable rows is a pack bug, never a draft state.
    pub(crate) fn check_manifest_world(&self, diags: &mut Vec<Diagnostic>, ctx: &mut ValidateCtx) {
        if let Some(manifest) = &self.manifest {
            if ctx.v2
                && manifest.get("world").and_then(Value::as_str).is_some()
                && !self.instances.iter().any(|i| i.schema == "environment")
            {
                diags.push(Diagnostic::new(
                    "manifest.yaml",
                    "/world",
                    "world_collection_missing",
                    "manifest declares a world collection but the pack ships no environment rows",
                    Severity::Error,
                ));
            }
        }
    }
}

fn compat_requirement(min: Option<&str>, max: Option<&str>) -> Option<String> {
    match (min, max) {
        (Some(min), Some(max)) => Some(format!(">= {min}, < {max}")),
        (Some(min), None) => Some(format!(">= {min}")),
        _ => None,
    }
}
