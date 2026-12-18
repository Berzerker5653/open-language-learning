//! REFACTOR-RUST-INFRA-001 S5: the profile's active-pack preamble,
//! written once. The review §2 family (61x `Store::open` + 51x
//! `current_version` + 28x `active_pack` at review time) resolved the
//! same four things at every command entry: the profile's active pack,
//! its installed version, the open store, and the pack root. `Ctx::open`
//! is that preamble; the two pack-absence errors are defined once below
//! and referenced by every preamble site.
//!
//! The error strings are byte-identical pins: the TS side branches on
//! exactly these tokens (app/primitives.ts `PACK_ABSENCE_TOKENS`,
//! app/error-message.test.ts, App.test.tsx, journeys/harness.tsx,
//! ipc.test.ts, speech-readiness.test.tsx, path-view.test.tsx).

use std::path::{Path, PathBuf};

use lts_storage::Store;

use crate::packs;

/// The profile has no selected/active pack. Defined once; every
/// preamble site references this const.
pub const NO_ACTIVE_PACK: &str = "no active language pack";

/// The active pack has no installed version on disk (no `current`
/// file under `packs/<pack_id>/`). Defined once; every preamble site
/// references this const.
pub const PACK_NOT_INSTALLED: &str = "pack not installed";

/// Everything a command needs once the profile's active pack is
/// resolved: the opened store, the pack id, its installed version,
/// and the pack root (`packs/<pack_id>/<version>`).
pub struct Ctx {
    pub store: Store,
    pub pack_id: String,
    pub version: String,
    pub pack_root: PathBuf,
}

impl Ctx {
    /// The preamble, in the order every site has always run it:
    /// resolve the active pack, require an installed version, open
    /// the store, derive the pack root. (`packs::active_pack` opens
    /// the store itself to read the selections, so the `Store::open`
    /// here never creates a file that the first line did not already
    /// create.)
    pub fn open(data: &Path, profile_id: &str) -> Result<Self, String> {
        let active = packs::active_pack(data, profile_id)?;
        let pack_id = active.first().ok_or(NO_ACTIVE_PACK)?.clone();
        let version = lts_langpack::archive::current_version(&pack_id, &data.join("packs"))
            .ok_or(PACK_NOT_INSTALLED)?;
        let store = Store::open(data.join("profiles.db")).map_err(|e| e.to_string())?;
        let pack_root = data.join("packs").join(&pack_id).join(&version);
        Ok(Self {
            store,
            pack_id,
            version,
            pack_root,
        })
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn open_without_an_active_pack_names_the_cause() {
        let tmp = tempfile::tempdir().unwrap();
        let p = crate::create_local_profile(tmp.path(), "Solo").unwrap();
        match Ctx::open(tmp.path(), &p.id) {
            Ok(_) => panic!("expected the no-active-pack error"),
            Err(err) => assert_eq!(err, NO_ACTIVE_PACK),
        }
    }

    #[test]
    fn open_with_an_uninstalled_active_pack_names_the_cause() {
        let tmp = tempfile::tempdir().unwrap();
        let p = crate::create_local_profile(tmp.path(), "Solo").unwrap();
        let store = Store::open(tmp.path().join("profiles.db")).unwrap();
        store
            .set_active_pack(&p.id, "org.openlanguage.ja-demo", "9.9.9")
            .unwrap();
        match Ctx::open(tmp.path(), &p.id) {
            Ok(_) => panic!("expected the pack-not-installed error"),
            Err(err) => assert_eq!(err, PACK_NOT_INSTALLED),
        }
    }

    #[test]
    fn open_resolves_the_store_pack_version_and_root() {
        let tmp = tempfile::tempdir().unwrap();
        let p = crate::create_local_profile(tmp.path(), "Solo").unwrap();
        std::fs::create_dir_all(tmp.path().join("packs/org.openlanguage.ja-demo")).unwrap();
        std::fs::write(
            tmp.path().join("packs/org.openlanguage.ja-demo/current"),
            "9.9.9",
        )
        .unwrap();
        let store = Store::open(tmp.path().join("profiles.db")).unwrap();
        store
            .set_active_pack(&p.id, "org.openlanguage.ja-demo", "9.9.9")
            .unwrap();
        let ctx = Ctx::open(tmp.path(), &p.id).unwrap();
        assert_eq!(ctx.pack_id, "org.openlanguage.ja-demo");
        assert_eq!(ctx.version, "9.9.9");
        assert_eq!(
            ctx.pack_root,
            tmp.path().join("packs/org.openlanguage.ja-demo/9.9.9")
        );
    }
}
