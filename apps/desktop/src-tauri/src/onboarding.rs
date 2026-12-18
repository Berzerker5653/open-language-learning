//! The UX-001 onboarding surface carved out of lib.rs (SPLIT-RUST-LIBRS-001
//! slice D): the privacy-first onboarding commands, the bundled/dev pack
//! candidate resolution, the data-dir resolver, and the pack warm-up
//! helpers that share the section's banner range. Pure move - only the
//! 'pub(crate)' visibility the module boundary requires was added. lib.rs
//! keeps `mod onboarding;` + a pub(crate) re-export so every bare
//! reference and the tests-mod `use super::*` resolve unchanged.

use crate::{
    claims_for, lexicon_index, media_ids, now_secs, pack_assessments, pack_units, packcache, packs,
    progress, rfc3339_utc, writing_tasks,
};
use serde::Serialize;
use std::path::{Path, PathBuf};

// ---------------------------------------------------------------------------
// UX-001: privacy-first onboarding
// ---------------------------------------------------------------------------

#[derive(Serialize)]
pub(crate) struct PrivacyNotice {
    pub(crate) title: String,
    pub(crate) points: Vec<String>,
}

/// The privacy behavior the app actually implements today (docs/08);
/// never overstates.
#[tauri::command]
pub(crate) fn privacy_notice() -> PrivacyNotice {
    PrivacyNotice {
        title: "Your data stays on this device".into(),
        points: vec![
            "No account, no sign-up, no network required. Profiles are local.".into(),
            // UX-PERSONA-001: the old bullet carried this repo's ledger terms
            // ("learning evidence", "support use"); the claims are the same,
            // now named as the concrete things a learner recognizes.
            "Your answers, the help you ask for, and how long things take are saved on this device \
             only — nothing is sent anywhere."
                .into(),
            "The microphone is optional. You can skip it now and enable it later; skipping never blocks progress."
                .into(),
            // Same policy, said in learner terms: local by default, and an
            // opt-in plus an on-screen notice before anything leaves the device.
            "With the microphone on, audio is handled on this device. Any option that would send \
             audio to another service only turns on after you switch it on yourself and see a \
             clear notice on screen."
                .into(),
            "You can export or delete your local profile data at any time."
                .into(),
        ],
    }
}

#[derive(Serialize, Clone)]
pub(crate) struct PackCandidate {
    pub(crate) pack_id: String,
    pub(crate) display_name: String,
    pub(crate) locale: String,
    pub(crate) maturity: String,
    /// `capabilities.rtl` from the candidate's manifest.yaml; the renderer
    /// flips its text containers on this (ADR-0029). Absent means false.
    pub rtl: bool,
}

/// Pack display names come from the pack manifest's own `display_name`
/// field — any posture suffix travels with the pack metadata, never a
/// hardcoded app-side string (K-47). Falls back to the pack id when no
/// manifest is present.
pub(crate) fn manifest_display_name(pack_path: &Path, pack_id: &str) -> String {
    std::fs::read_to_string(pack_path.join("manifest.yaml"))
        .ok()
        .and_then(|s| serde_yaml::from_str::<serde_yaml::Value>(&s).ok())
        .and_then(|v| {
            v.get("display_name")
                .and_then(|d| d.as_str())
                .map(String::from)
        })
        .unwrap_or_else(|| pack_id.to_string())
}

/// K-59 (ADR-0019 variant pattern): where a pack-bundled build's staged
/// pack sources live (`<resource_dir>/packs`). Set once at startup from
/// the resource dir, exactly like `BUNDLED_SIDECAR`; unset for bare/dev
/// builds, which resolve from the repo tree as always.
pub(crate) static BUNDLED_PACKS: std::sync::OnceLock<PathBuf> = std::sync::OnceLock::new();

/// `capabilities.rtl` read from the pack directory's own manifest.yaml.
/// Absent key or absent file means false, the schema default
/// (`schemas/language-pack-manifest.schema.json`); a non-bool value counts
/// as absent. ADR-0029: this is the only renderer-facing use of the flag —
/// the engine never consults it.
pub(crate) fn manifest_rtl(pack_dir: &Path) -> bool {
    std::fs::read_to_string(pack_dir.join("manifest.yaml"))
        .ok()
        .and_then(|s| serde_yaml::from_str::<serde_yaml::Value>(&s).ok())
        .and_then(|v| {
            v.get("capabilities")
                .and_then(|c| c.get("rtl"))
                .and_then(|x| x.as_bool())
        })
        .unwrap_or(false)
}

/// The dev-tree candidate table, named for reuse: production
/// `bundled_packs()` and the K-59 dev-precedence test read the same
/// table — one source of truth for the dev candidates.
pub(crate) const DEV_PACK_CANDIDATES: [(&str, &str, &str, &str); 3] = [
    (
        "org.openlanguage.ja-jp.reference",
        "ja-JP",
        "experimental",
        "languages/ja-JP",
    ),
    // PACK-BUNDLE-RU-001: the ru-RU reference pack (4,856/4,856 certified
    // audio, word-timing sidecar) was missing here, so repo-tree builds -
    // including the release binary run against the tree - never offered
    // Russian on a fresh install.
    (
        "org.openlanguage.ru-ru.reference",
        "ru-RU",
        "experimental",
        "languages/ru-RU",
    ),
    (
        "org.openlanguage.eo-demo",
        "eo",
        "community",
        "tests/fixtures/packs/eo-demo",
    ),
];

/// The pack-bundled variant's per-root sidecar, written by
/// `scripts/stage-pack-bundle.sh stage`. Fail-closed like the aligner
/// payload manifest: wrong schema version, unparsable shape, or an entry
/// whose pack directory is absent is an error that empties the candidate
/// list; a bundle never installs a pack it cannot name honestly.
#[derive(serde::Deserialize)]
pub(crate) struct BundledPacksSidecar {
    pub(crate) schema_version: u32,
    pub(crate) packs: Vec<BundledPackEntry>,
}

#[derive(serde::Deserialize)]
pub(crate) struct BundledPackEntry {
    pub(crate) pack_id: String,
    pub(crate) locale: String,
    pub(crate) maturity: String,
}

pub(crate) fn bundled_packs_at(
    repo_root: &Path,
    resource_root: Option<&Path>,
) -> Vec<(PackCandidate, PathBuf)> {
    // Dev first, exactly as before K-59: a repo tree is the fastest and
    // most current answer, and a shipped machine has none.
    if DEV_PACK_CANDIDATES
        .iter()
        .any(|(_, _, _, rel)| repo_root.join(rel).is_dir())
    {
        return DEV_PACK_CANDIDATES
            .iter()
            .map(|(pack_id, locale, maturity, rel)| {
                let path = repo_root.join(rel);
                (
                    PackCandidate {
                        pack_id: (*pack_id).into(),
                        display_name: manifest_display_name(&path, pack_id),
                        locale: (*locale).into(),
                        maturity: (*maturity).into(),
                        rtl: manifest_rtl(&path),
                    },
                    path,
                )
            })
            .collect();
    }
    let Some(root) = resource_root.filter(|r| r.is_dir()) else {
        return Vec::new();
    };
    let sidecar = match std::fs::read_to_string(root.join("BUNDLED.yaml")) {
        Ok(text) => match serde_yaml::from_str::<BundledPacksSidecar>(&text) {
            Ok(s) => s,
            Err(e) => {
                eprintln!("bundled packs: BUNDLED.yaml unreadable ({e}); abstaining");
                return Vec::new();
            }
        },
        Err(_) => {
            eprintln!(
                "bundled packs: no BUNDLED.yaml under {}; abstaining",
                root.display()
            );
            return Vec::new();
        }
    };
    if sidecar.schema_version != 1 {
        eprintln!(
            "bundled packs: unsupported BUNDLED.yaml schema_version {}; abstaining",
            sidecar.schema_version
        );
        return Vec::new();
    }
    sidecar
        .packs
        .iter()
        .filter_map(|entry| {
            let path = root.join(&entry.pack_id);
            if path.join("manifest.yaml").is_file() {
                Some((
                    PackCandidate {
                        pack_id: entry.pack_id.clone(),
                        display_name: manifest_display_name(&path, &entry.pack_id),
                        locale: entry.locale.clone(),
                        maturity: entry.maturity.clone(),
                        rtl: manifest_rtl(&path),
                    },
                    path,
                ))
            } else {
                eprintln!(
                    "bundled packs: {} named in BUNDLED.yaml but no manifest at {}; skipping",
                    entry.pack_id,
                    path.display()
                );
                None
            }
        })
        .collect()
}

/// Pack candidates the wizard can offer: the compiled-in reference packs
/// plus every pack this device already holds (imported `.lpk` files,
/// catalog installs). Owner 2026-10-12: a pack that is already on the
/// device has to be selectable without installing anything again, so the
/// wizard list cannot be bundled-only. The bundled entry wins when a pack
/// is both compiled in and installed, because it carries the pinned
/// version the release was built against.
pub(crate) fn available_packs_at(repo_root: &Path, data: &Path) -> Vec<PackCandidate> {
    let mut out: Vec<PackCandidate> =
        bundled_packs_at(repo_root, BUNDLED_PACKS.get().map(PathBuf::as_path))
            .into_iter()
            .map(|(c, _)| c)
            .collect();
    let packs_dir = data.join("packs");
    for installed in packs::installed_packs(data) {
        // A store record whose archive was deleted off disk would otherwise be
        // offered as Installed and then fail when the profile is created.
        // Offer only what the engine can read — the same check
        // `finish_onboarding` applies.
        if out.iter().any(|c| c.pack_id == installed.pack_id)
            || lts_langpack::archive::current_version(&installed.pack_id, &packs_dir).is_none()
        {
            continue;
        }
        out.push(PackCandidate {
            pack_id: installed.pack_id,
            display_name: installed.display_name,
            locale: installed.locale,
            maturity: installed.trust_state,
            rtl: installed.rtl,
        });
    }
    out
}

#[tauri::command]
pub(crate) fn available_packs() -> Vec<PackCandidate> {
    let repo_root = PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../..");
    available_packs_at(&repo_root, &data_dir())
}

/// DATA-DIR-WIN-001: pure per-platform resolver for the profile-data
/// directory, with os and the environment injected so every platform branch
/// is unit-testable from any host. Windows sets no `HOME`: the pre-card code
/// fell back to cwd, which put profiles.db in the working directory —
/// write-denied under Program Files (onboarding stalled) and silent scatter
/// everywhere else. Contract:
///
/// - `LTS_DATA_DIR` wins verbatim on every platform (serve mode pins it).
/// - windows: `%APPDATA%\org.openlanguage.app`, falling back to
///   `%LOCALAPPDATA%\…` then `%USERPROFILE%\AppData\Roaming\…`. Key lookup
///   is case-insensitive on Windows at the OS level (`std::env::var_os`),
///   which is the only host this branch runs on, so the resolver matches
///   standard spellings only. All-missing stays cwd-relative — unreachable
///   in a real session (winlogon always provides USERPROFILE).
/// - macos: `~/Library/Application Support/org.openlanguage.app`.
/// - linux (and unknown os): `$HOME/.local/share/openlang`, byte-identical
///   to the pre-card path — packaged dogfood profiles live there and must
///   not migrate.
pub(crate) fn resolve_data_dir(
    os: &str,
    env: impl Fn(&str) -> Option<std::ffi::OsString>,
) -> PathBuf {
    const APP_ID: &str = "org.openlanguage.app";
    if let Some(over) = env("LTS_DATA_DIR") {
        return PathBuf::from(over);
    }
    match os {
        "windows" => {
            if let Some(v) = env("APPDATA") {
                return PathBuf::from(v).join(APP_ID);
            }
            if let Some(v) = env("LOCALAPPDATA") {
                return PathBuf::from(v).join(APP_ID);
            }
            if let Some(v) = env("USERPROFILE") {
                return PathBuf::from(v)
                    .join("AppData")
                    .join("Roaming")
                    .join(APP_ID);
            }
            PathBuf::from(".").join(APP_ID)
        }
        "macos" => {
            let home = env("HOME")
                .map(PathBuf::from)
                .unwrap_or_else(|| PathBuf::from("."));
            home.join("Library/Application Support").join(APP_ID)
        }
        _ => {
            let home = env("HOME")
                .map(PathBuf::from)
                .unwrap_or_else(|| PathBuf::from("."));
            home.join(".local/share/openlang")
        }
    }
}

pub(crate) fn data_dir() -> PathBuf {
    // The closure wrapper is load-bearing: passing `std::env::var_os` bare
    // instantiates one specific lifetime and fails the resolver's
    // `for<'a> Fn(&'a str)` bound (rustc fn-item limitation).
    let dir = resolve_data_dir(std::env::consts::OS, |key| std::env::var_os(key));
    // rusqlite will not create missing parent directories; without this a
    // first run fails to open profiles.db and onboarding silently stalls.
    let _ = std::fs::create_dir_all(&dir);
    dir
}

/// The same install, reporting every stage as it is entered (K-62). Building
/// the archive from the pack source is the slow part for a pack this size, so
/// the learner hears about it before it starts, not after.
pub(crate) fn install_bundled_pack_report(
    data: &Path,
    pack_id: &str,
    pack_source_root: Option<&Path>,
    mut report: impl FnMut(&packs::Progress),
) -> Result<PackCandidate, String> {
    // K-59: production passes None — resolution then goes through
    // `BUNDLED_PACKS`, which only a pack-bundled build sets, with the dev
    // repo tree preferred whenever it exists. An explicitly supplied
    // staged root (tests; no production caller) skips the dev preference
    // instead of sharing process state a parallel test could race.
    let repo_root = pack_source_root.map_or_else(
        || PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../.."),
        |_| PathBuf::from("/no-dev-tree"),
    );
    let (candidate, dir) = bundled_packs_at(
        &repo_root,
        pack_source_root.or(BUNDLED_PACKS.get().map(PathBuf::as_path)),
    )
    .into_iter()
    .find(|(c, _)| c.pack_id == pack_id)
    .ok_or_else(|| "unknown pack id".to_string())?;
    report(&progress::Progress::stage(
        "install-pack",
        pack_id,
        "prepare",
    ));
    let (bytes, _sha) = lts_langpack::archive::build(&dir).map_err(|e| e.to_string())?;
    report(&progress::Progress::stage(
        "install-pack",
        pack_id,
        "install",
    ));
    let outcome =
        lts_langpack::archive::install(&bytes, &data.join("packs")).map_err(|e| e.to_string())?;
    report(&progress::Progress::stage(
        "install-pack",
        pack_id,
        "record",
    ));
    let store = lts_storage::Store::open(data.join("profiles.db")).map_err(|e| e.to_string())?;
    store
        .record_installation(&lts_storage::PackInstallation {
            pack_id: outcome.pack_id.clone(),
            version: outcome.version.clone(),
            installed_at: rfc3339_utc(now_secs()),
            trust_state: "community".into(),
        })
        .map_err(|e| e.to_string())?;
    // K-63-follow: the install is already a wait the learner is told about, so
    // parse the pack here instead of making their first click pay for it.
    warm_pack(data, &outcome.pack_id, &outcome.version);
    Ok(candidate)
}

/// K-63-follow: warm every content cache for one installed pack version — the
/// parsed pack, its activity runtime, its lexicon, its claim tallies, and the
/// units and assessments a placement plan needs.
/// Best-effort by design: a pack that will not load stays uncached so the
/// command that actually needs it reports the real error rather than a priming
/// failure. Nothing here changes what any command returns.
pub(crate) fn warm_pack(data: &Path, pack_id: &str, version: &str) {
    let root = data.join("packs").join(pack_id).join(version);
    packcache::warm(&root);
    let _ = lexicon_index(data, pack_id, version);
    claims_for(&root);
    let _ = pack_assessments(&root);
    let _ = writing_tasks(data, pack_id, version);
    pack_units(&root);
    let _ = media_ids(&root);
}

/// Warm every pack this installation already has, off the main thread, while
/// the window is coming up. Measured rather than assumed: the Languages tab
/// cost 460 ms on a cold process and 81 ms on the same process with the
/// commands warm — the whole difference was one parse of content that cannot
/// change under a running app.
pub(crate) fn warm_installed(data: &Path) {
    for i in packs::installed_packs(data) {
        warm_pack(data, &i.pack_id, &i.version);
    }
}
#[tauri::command]
pub(crate) async fn install_pack(
    pack_id: String,
    app: tauri::AppHandle,
) -> Result<PackCandidate, String> {
    // K-73: sync commands run on the main thread in Tauri 2, which freezes
    // the webview AND blocks `engine-progress` delivery. Every heavy command
    // runs on the blocking pool so events flow while work runs.
    tauri::async_runtime::spawn_blocking(move || {
        install_bundled_pack_report(&data_dir(), &pack_id, None, progress::reporter(&app))
    })
    .await
    .map_err(|e| format!("install-pack failed: {e}"))?
}
