/**
 * APP-SPLIT-003H: the onboarding / profile / speech-model wiring slice,
 * moved out of App() without behavior change. App.tsx still owns every hook
 * and all state; this module owns the bodies of the wizard/profile lifecycle
 * (createProfile, the wizard pack install/locate, finishOnboarding,
 * resumeProfile, toggleProfileHidden, speech components) and the speech
 * model management family (refresh/install/delete/select model, per-locale
 * pref, model-catalog refresh). The deps object is built once per render in
 * App() (after every referenced binding is in scope) and the thin wrappers
 * App keeps are hoisted `function` declarations called only from JSX event
 * handlers — no boot effect reads this bundle, so there is no TDZ race.
 * Same pattern as APP-SPLIT-003A..G.
 */
import type { Dispatch, SetStateAction } from "react";
import type { OnboardingStep, PackCandidate, ProfileSummary, SpeechComponent } from "../onboarding";
import type {
  FirstRunStep,
  NextGoalView,
  NextOffer,
  SessionPlan,
  UnitPathNode,
  WorldEnvironment,
} from "../home";
import { readFileB64, type InstalledPack, type SpeechModel, type DeviceTier } from "../language";
import type { SpeechPref } from "../settings";
import type { DisplaySettingsView } from "../stress";
import type { EngineProgress } from "../progress";
import { errorMessage, type Invoke } from "./primitives";

/** Every dependency of the onboarding wiring slice: plain render values +
 *  setters + App-owned callbacks (no hooks). Mirrors exactly what the old
 *  inline closures in App() captured. */
export interface OnboardingWiringDeps {
  inv: Invoke | null;
  profileId: string | null;
  profileName: string;
  selectedPack: string | null;
  speechComponents: SpeechComponent[];
  speechPref: SpeechPref | null;
  setOnboardError: (v: string | null) => void;
  setProfiles: (v: ProfileSummary[]) => void;
  setProfileId: (v: string | null) => void;
  setDisplayName: (v: string) => void;
  setStep: (v: OnboardingStep) => void;
  setPacks: (v: PackCandidate[]) => void;
  // The raw useState setter: locatePackOnboarding applies a functional
  // update, exactly like the old inline closure did.
  setInstalled: Dispatch<SetStateAction<InstalledPack[]>>;
  setSelectedPack: (v: string | null) => void;
  setInstallingPack: (v: string | null) => void;
  setEngineProgress: (v: EngineProgress | null) => void;
  setLangError: (v: string | null) => void;
  setSpeechModels: (v: SpeechModel[]) => void;
  setSpeechModel: (v: string) => void;
  setSpeechPref: (v: SpeechPref | null) => void;
  setDeviceTier: (v: DeviceTier | null) => void;
  setCatalogBusy: (v: boolean) => void;
  setInstallingSpeechModel: (v: string | null) => void;
  setSpeechInstalling: (v: boolean) => void;
  setSpeechComponents: (v: SpeechComponent[]) => void;
  setNextGoal: (v: NextGoalView | null | undefined) => void;
  setFirstRunSteps: (v: FirstRunStep[]) => void;
  setPathNodes: (v: UnitPathNode[]) => void;
  setNextOffer: (v: NextOffer | null | undefined) => void;
  setEnvironments: (v: WorldEnvironment[] | null) => void;
  setDisplay: (v: DisplaySettingsView) => void;
  setPacksPending: (v: boolean) => void;
  // App-owned callbacks (hoisted wrappers over the other wiring slices).
  applyPlan: (next: SessionPlan) => void;
  loadProfilePrefs: (pid: string) => Promise<void>;
  refreshMine: () => Promise<void>;
  refreshLanguages: (pid?: string) => Promise<void>;
  refreshInstalled: () => Promise<InstalledPack[] | null>;
  markSettingsSaved: () => void;
}

export async function runInstallSpeechModel(
  deps: OnboardingWiringDeps,
  modelId: string,
): Promise<void> {
  const { inv, setInstallingSpeechModel, setLangError, setEngineProgress } = deps;

  if (!inv) return;
  // FEEL-LOADING-001: a hundreds-of-MB transfer gets an honest state —
  // Settings disables every model button and names this one as installing.
  setInstallingSpeechModel(modelId);
  try {
    await inv("install_model", { modelId });
    setLangError(null);
  } catch (e) {
    setLangError(errorMessage(e));
  } finally {
    setEngineProgress(null);
    setInstallingSpeechModel(null);
  }
  try {
    await runRefreshSpeech(deps);
  } catch (e) {
    setLangError(errorMessage(e, "The speech model list could not be re-read"));
  }
}

export async function runDeleteSpeechModel(
  deps: OnboardingWiringDeps,
  modelId: string,
): Promise<void> {
  const { inv, setLangError } = deps;

  if (!inv) return;
  try {
    await inv("delete_model", { modelId });
    setLangError(null);
  } catch (e) {
    setLangError(errorMessage(e));
  }
  try {
    await runRefreshSpeech(deps);
  } catch (e) {
    setLangError(errorMessage(e, "The speech model list could not be re-read"));
  }
}

export async function runRefreshSpeech(deps: OnboardingWiringDeps): Promise<void> {
  const { inv, setSpeechModels, setSpeechModel, setSpeechPref, setDeviceTier } = deps;

  if (!inv) return;
  const models = (await inv("available_models")) as Array<{
    id: string;
    version: string;
    runtime: string;
    license_code: string;
    installed: boolean;
    installable: boolean;
    size_bytes: number;
  }>;
  setSpeechModels(
    models
      .filter((m) => m.runtime === "whisper.cpp")
      .map((m) => ({
        id: m.id,
        version: m.version,
        license_code: m.license_code,
        installed: m.installed,
        installable: m.installable,
        size_bytes: m.size_bytes,
      })),
  );
  setSpeechModel((await inv("get_speech_model")) as string);
  try {
    setSpeechPref((await inv("get_speech_pref")) as SpeechPref);
  } catch {
    // A pref read that fails leaves the override UI hidden, not wrong.
    setSpeechPref(null);
  }
  setDeviceTier((await inv("recommended_speech_model")) as DeviceTier);
}

export async function runSelectSpeechModel(
  deps: OnboardingWiringDeps,
  modelId: string,
): Promise<void> {
  const { inv, setLangError, markSettingsSaved } = deps;

  if (!inv) return;
  setLangError(null);
  try {
    await inv("set_speech_model", { modelId });
    markSettingsSaved();
  } catch (e) {
    setLangError(errorMessage(e));
  }
  try {
    await runRefreshSpeech(deps);
  } catch (e) {
    setLangError(errorMessage(e, "The speech model list could not be re-read"));
  }
}

/** K-72: plain names for the speech components, so the onboarding step
 * reads as capabilities, not raw catalog ids the learner cannot act on.
 * Since ADR-0024 deleted runtime synthesis the catalog carries recognition
 * models only, so the model size is what distinguishes the rows. */
function speechLabel(m: { id: string; runtime: string }): string {
  const tail = m.id.slice(m.id.lastIndexOf(".") + 1);
  if (m.runtime === "whisper.cpp")
    return `Speech recognition (Whisper ${tail.charAt(0).toUpperCase()}${tail.slice(1)})`;
  if (m.runtime === "sherpa-onnx") return "Speech recognition (sherpa-onnx Whisper)";
  return m.id;
}

export async function runCreateProfile(deps: OnboardingWiringDeps): Promise<void> {
  const { inv, profileName, setOnboardError, setProfileId, setDisplayName, setStep } = deps;

  setOnboardError(null);
  if (inv) {
    try {
      const p = (await inv("create_profile", { displayName: profileName })) as {
        id: string;
        display_name: string;
      };
      setProfileId(p.id);
      setDisplayName(p.display_name);
    } catch (e) {
      setOnboardError(
        `${errorMessage(e, "Could not create the local profile")} You can try again; nothing was sent off this device.`,
      );
      return;
    }
  } else {
    setProfileId("local-dev-profile");
    setDisplayName(profileName);
  }
  setStep("packs");
}

export async function runInstallOnboardingPack(
  deps: OnboardingWiringDeps,
  id: string,
): Promise<void> {
  const { inv, setOnboardError, refreshInstalled, setInstallingPack, setEngineProgress } = deps;

  setOnboardError(null);
  if (inv) {
    // sweep-ts-dup-install: the disabled-state may be stale if the launch
    // read failed; a fresh check keeps the label honest and skips a
    // pointless call (the engine no-ops an already-current install).
    const fresh = await refreshInstalled();
    if (fresh?.some((i) => i.pack_id === id)) return;
    setInstallingPack(id);
    try {
      // K-73 made this command async, so `engine-progress` events now
      // actually reach the webview while it runs; the stage line above
      // the pack list is what makes the minute-long wait visible (K-69).
      await inv("install_pack", { packId: id });
    } catch (e) {
      setOnboardError(errorMessage(e, "Could not install that pack"));
      return;
    } finally {
      setInstallingPack(null);
      setEngineProgress(null);
    }
    // PACK-UPDATE-UX-001: take the record from the same authoritative
    // read every other surface uses. `install_pack` answers a
    // PackCandidate with no version (lib.rs:422-432), so nothing here
    // invents one; a failed re-read leaves the step saying its state is
    // unknown, where retry, another pack, the file input and "Skip for
    // now" all stay available.
    await refreshInstalled();
  }
}

// Owner 2026-10-12: a pack downloaded outside the app has to be usable the
// moment the wizard asks for a language. Same command and validation as
// Settings -> import; the record it returns marks the row Installed and
// selects it, so no second install is asked for.
export async function runLocatePackOnboarding(
  deps: OnboardingWiringDeps,
  file: File,
): Promise<void> {
  const {
    inv,
    setOnboardError,
    setInstalled,
    setPacks,
    setSelectedPack,
    setInstallingPack,
    setEngineProgress,
  } = deps;

  setOnboardError(null);
  if (!inv) return;
  setInstallingPack("__locate__");
  try {
    const imported = (await inv("import_pack", {
      dataB64: await readFileB64(file),
    })) as InstalledPack;
    setInstalled((prev) =>
      prev.some((i) => i.pack_id === imported.pack_id) ? prev : [...prev, imported],
    );
    setPacks((await inv("available_packs")) as PackCandidate[]);
    setSelectedPack(imported.pack_id);
  } catch (e) {
    setOnboardError(errorMessage(e, "That pack file could not be installed"));
  } finally {
    setInstallingPack(null);
    setEngineProgress(null);
  }
}

// K-98 (ADR-0042): pull the model list from the internet now. The automatic
// path is the startup check (7-day freshness window) — there is no timer
// inside a running session; this is the "check right now" affordance the
// owner asked for — the model may change every release.
export async function runRefreshModelCatalog(deps: OnboardingWiringDeps): Promise<void> {
  const { inv, setLangError, setCatalogBusy } = deps;

  if (!inv) return;
  setLangError(null);
  setCatalogBusy(true);
  try {
    await inv("refresh_model_catalog");
  } catch (e) {
    setLangError(errorMessage(e, "The model list could not be refreshed"));
  } finally {
    setCatalogBusy(false);
  }
  try {
    await runRefreshSpeech(deps);
  } catch (e) {
    setLangError(errorMessage(e, "The speech model list could not be re-read"));
  }
}

// K-98: one per-locale override changed. null clears it (back to following
// the device default). Keyed by pack target locale, never the UI language.
export async function runSelectPackSpeechModel(
  deps: OnboardingWiringDeps,
  locale: string,
  modelId: string | null,
): Promise<void> {
  const { inv, speechPref, setLangError, setSpeechPref, markSettingsSaved } = deps;

  if (!inv || !speechPref) return;
  setLangError(null);
  const per_language = { ...speechPref.per_language };
  if (modelId === null) {
    delete per_language[locale];
  } else {
    per_language[locale] = modelId;
  }
  const next: SpeechPref = {
    schema_version: 2,
    default_model: speechPref.default_model,
    per_language,
  };
  try {
    await inv("set_speech_pref", { pref: next });
    setSpeechPref(next);
    markSettingsSaved();
  } catch (e) {
    setLangError(errorMessage(e));
  }
}

export async function runLoadSpeechComponents(deps: OnboardingWiringDeps): Promise<void> {
  const { inv, setSpeechComponents } = deps;

  if (!inv) return;
  try {
    const all = (await inv("available_models")) as Array<{
      id: string;
      runtime: string;
      installed: boolean;
      installable: boolean;
      size_bytes: number;
      role: "recognition" | "synthesis";
    }>;
    setSpeechComponents(
      all.map((m) => ({
        id: m.id,
        name: speechLabel(m),
        installed: m.installed,
        installable: m.installable,
        size_bytes: m.size_bytes,
        role: m.role,
      })),
    );
  } catch {
    // A failed catalog read leaves the list empty; the step then offers
    // nothing to install rather than pretending components exist.
    setSpeechComponents([]);
  }
}

export async function runInstallSpeechComponents(deps: OnboardingWiringDeps): Promise<void> {
  const { inv, speechComponents, setOnboardError, setSpeechInstalling, setEngineProgress } = deps;

  if (!inv) return;
  setOnboardError(null);
  setSpeechInstalling(true);
  try {
    for (const c of speechComponents.filter((x) => !x.installed && x.installable)) {
      await inv("install_model", { modelId: c.id });
    }
  } catch (e) {
    setOnboardError(errorMessage(e, "Speech download failed"));
  } finally {
    setSpeechInstalling(false);
    setEngineProgress(null);
  }
  await runLoadSpeechComponents(deps);
}

export async function runFinishOnboarding(
  deps: OnboardingWiringDeps,
  micEnabled: boolean,
): Promise<void> {
  const {
    inv,
    profileId,
    selectedPack,
    setOnboardError,
    setDisplayName,
    setNextGoal,
    setFirstRunSteps,
    setPathNodes,
    setNextOffer,
    setEnvironments,
    setDisplay,
    loadProfilePrefs,
    setPacksPending,
    refreshLanguages,
    setStep,
    applyPlan,
  } = deps;

  setOnboardError(null);
  if (inv && profileId) {
    try {
      await inv("complete_onboarding", { profileId, packId: selectedPack ?? null, micEnabled });
    } catch (e) {
      // Worth stopping for: nothing was recorded, so the same button is the
      // retry.
      setOnboardError(errorMessage(e, "Setup could not be completed"));
      return;
    }
    // Same entry invariant as resume — the profile exists from here on, so a
    // failed fill-in read must not hold the learner inside the wizard.
    try {
      const home = (await inv("home_state", { profileId })) as {
        display_name: string;
        plan: SessionPlan;
        next_goal: NextGoalView | null;
      };
      setDisplayName(home.display_name);
      applyPlan(home.plan);
      setNextGoal(home.next_goal);
      setFirstRunSteps((await inv("first_run_steps", { profileId })) as FirstRunStep[]);
      setPathNodes((await inv("unit_path", { profileId })) as UnitPathNode[]);
      setNextOffer((await inv("current_offer", { profileId })) as NextOffer | null);
      const envs = (await inv("world_state", { profileId })) as WorldEnvironment[];
      setEnvironments(envs);
      setDisplay((await inv("display_settings", { profileId })) as DisplaySettingsView);
      await loadProfilePrefs(profileId);
    } catch (e) {
      console.error("setup fill-in reads failed", e);
    }
    // HOME-FLASH-001: the pack read is still in flight — Home renders the
    // neutral state (no pack-absent warning) until refreshLanguages settles.
    setPacksPending(true);
    void refreshLanguages(profileId).catch(() => {});
  }
  setStep("done");
}

// K-05: resume an existing local profile at launch. The native side
// validates the id; nothing is sent off this device.
// UI-HYGIENE-001: archive a chooser profile (a test run or an old
// experiment) without deleting any of its data.
export async function runToggleProfileHidden(
  deps: OnboardingWiringDeps,
  id: string,
  hidden: boolean,
): Promise<void> {
  const { inv, setProfiles, setOnboardError } = deps;

  if (!inv) return;
  try {
    await inv("set_profile_hidden", { profileId: id, hidden });
    setProfiles((await inv("list_profiles")) as ProfileSummary[]);
  } catch (e) {
    setOnboardError(errorMessage(e, "Could not update this profile"));
  }
}

export async function runResumeProfile(deps: OnboardingWiringDeps, id: string): Promise<void> {
  const {
    inv,
    setOnboardError,
    setProfileId,
    setDisplayName,
    setPacksPending,
    setStep,
    applyPlan,
    setNextGoal,
    setFirstRunSteps,
    setPathNodes,
    setNextOffer,
    setEnvironments,
    refreshMine,
    setDisplay,
    loadProfilePrefs,
    refreshLanguages,
  } = deps;

  setOnboardError(null);
  if (!inv) return;
  let p: ProfileSummary;
  try {
    p = (await inv("resume_profile", { profileId: id })) as ProfileSummary;
  } catch (e) {
    setOnboardError(errorMessage(e, "Could not resume this profile"));
    return;
  }
  setProfileId(p.id);
  setDisplayName(p.display_name);
  // HOME-FLASH-001: the pack read is still in flight — Home renders the
  // neutral state (no pack-absent warning) until refreshLanguages settles.
  setPacksPending(true);
  // Owner 2026-10-12: opening your own profile must never depend on a
  // content read. The step flips here, so every read below only fills the
  // screens in — if one fails the learner is still inside the app, where
  // Home says plainly that no language is set, instead of being held at
  // the resume gate by an error they cannot act on.
  setStep("done");
  try {
    const home = (await inv("home_state", { profileId: p.id })) as {
      display_name: string;
      plan: SessionPlan;
      next_goal: NextGoalView | null;
    };
    setDisplayName(home.display_name);
    applyPlan(home.plan);
    setNextGoal(home.next_goal);
    setFirstRunSteps((await inv("first_run_steps", { profileId: p.id })) as FirstRunStep[]);
    setPathNodes((await inv("unit_path", { profileId: p.id })) as UnitPathNode[]);
    setNextOffer((await inv("current_offer", { profileId: p.id })) as NextOffer | null);
    const envs = (await inv("world_state", { profileId: p.id })) as WorldEnvironment[];
    setEnvironments(envs);
    // ACCUMULATION-METERS-001: prime the kept-words count for the Today
    // header meters in parallel with the world read.
    void refreshMine();
    setDisplay((await inv("display_settings", { profileId: p.id })) as DisplaySettingsView);
    await loadProfilePrefs(p.id);
  } catch (e) {
    console.error("profile entry reads failed", e);
  }
  void refreshLanguages(p.id).catch(() => {});
}
