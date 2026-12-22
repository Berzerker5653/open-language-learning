/**
 * SPLIT-REACT-SURFACES-001-D: the profile-restore flow — a slice hook, the
 * one cohesive group the settings-wiring hand-off still let App own. The
 * slice OWNS the restorePath/restoreChecked/restoreOutcome trio (3 useStates
 * moved verbatim from App()'s declarations with the R06 comment) plus the
 * two restore runner bodies moved out of ./settings-wiring (preview/check +
 * confirm); that module keeps the prime/export/delete/switch family, whose
 * remaining runners read fields the D-card census assigned to other owners.
 * Deps are the two genuine cross-slice inputs (measured: the restore
 * runners' read-set at base is exactly the trio + settingsError + the
 * picker profile list + inv — and inv comes from a local detectInvoke(),
 * the free-writing/settings-slice precedent).
 */
import { useState } from "react";
import type { ProfileSummary } from "../onboarding";
import type { ImportOutcome, ImportPreview } from "../settings";
import { detectInvoke, errorMessage } from "./primitives";

/** What the restore slice does NOT own: the Settings banner error channel
 *  (useSettingsSlice) and the profile picker list (App state). */
export interface ProfileRestoreSliceDeps {
  setSettingsError: (v: string | null) => void;
  setProfiles: (v: ProfileSummary[]) => void;
}

export function useProfileRestoreSlice(deps: ProfileRestoreSliceDeps) {
  const { setSettingsError, setProfiles } = deps;

  // ---- owned state (moved verbatim from App()'s declarations) ----
  // R06: restoring is preview-first. `restoreChecked` remembers exactly which
  // path was checked, so editing the field drops a stale preview instead of
  // letting a confirm write a file the learner never saw.
  const [restorePath, setRestorePath] = useState("");
  const [restoreChecked, setRestoreChecked] = useState<{
    path: string;
    preview: ImportPreview;
  } | null>(null);
  const [restoreOutcome, setRestoreOutcome] = useState<ImportOutcome | null>(null);

  // R06: the check is read-only; the write only happens on the labelled
  // confirm control, always as a new profile, never over the profile in use.
  async function profileRestorePreview() {
    const inv = detectInvoke();
    if (!inv) return;
    setSettingsError(null);
    setRestoreOutcome(null);
    const path = restorePath.trim();
    try {
      const preview = (await inv("profile_import_preview", {
        path,
        mode: "new",
      })) as ImportPreview;
      setRestoreChecked({ path, preview });
    } catch (e) {
      setRestoreChecked(null);
      setSettingsError(errorMessage(e));
    }
  }

  async function profileRestoreConfirm() {
    const inv = detectInvoke();
    if (!inv || !restoreChecked || !restoreChecked.preview.supported) return;
    setSettingsError(null);
    try {
      const outcome = (await inv("profile_import", {
        path: restoreChecked.path,
        mode: "new",
      })) as ImportOutcome;
      setRestoreOutcome(outcome);
      // The restored profile is in the picker without a restart.
      setProfiles((await inv("list_profiles")) as ProfileSummary[]);
    } catch (e) {
      setSettingsError(errorMessage(e));
    }
  }

  return {
    restorePath,
    restoreChecked,
    restoreOutcome,
    setRestorePath,
    setRestoreOutcome,
    profileRestorePreview,
    profileRestoreConfirm,
  };
}
