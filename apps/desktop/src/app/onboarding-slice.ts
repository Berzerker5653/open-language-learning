/**
 * SPLIT-REACT-SURFACES-001-C (review §5 phase 3): the onboarding slice —
 * a slice hook that OWNS its state, the ladder's end-state change. The 10
 * speech/mic/profileName useStates moved here verbatim from App()'s
 * declarations; the 14 wizard/profile/speech handler bodies moved here from
 * onboarding-wiring.ts (deleted with this module), where they were
 * pass-throughs over App-owned state, plus the 2 App-local wizard handlers
 * (skipPackChoice, chooseMicrophone).
 *
 * OWNERSHIP MEASURED at the move: step/profiles/onboardError stay
 * App-owned — settings-wiring (profile delete/switch), walkthrough and the
 * boot effect write them too, so the slice borrows their setters as deps.
 * The speech family + profileName + micChosen have NO writer outside this
 * slice. Every handler calls detectInvoke() locally (the free-writing
 * precedent), so `inv` is not a dep. The remaining deps are the genuine
 * cross-slice inputs finishOnboarding/resumeProfile need to fill the home
 * surface plus the shared pack/lang/error state.
 */
import { useState, type Dispatch, type SetStateAction } from "react";
import type { OnboardingStep, PackCandidate, ProfileSummary, SpeechComponent } from "../onboarding";
import type {
  FirstRunStep,
  NextGoalView,
  NextOffer,
  SessionPlan,
  UnitPathNode,
  WorldEnvironment,
} from "../home";
import { readFileB64, type DeviceTier, type InstalledPack, type SpeechModel } from "../language";
import type { SpeechPref } from "../settings";
import type { DisplaySettingsView } from "../stress";
import type { EngineProgress } from "../progress";
import { detectInvoke, errorMessage } from "./primitives";

/** Everything the onboarding slice does NOT own: App-level inputs the
 *  wizard/profile/speech handlers reach across the slice boundary. */
export interface OnboardingSliceDeps {
  profileId: string | null;
  selectedPack: string | null;
  setStep: (v: OnboardingStep) => void;
  setProfiles: (v: ProfileSummary[]) => void;
  setOnboardError: (v: string | null) => void;
  setProfileId: (v: string | null) => void;
  setDisplayName: (v: string) => void;
  // The raw useState setter: locatePackOnboarding applies a functional
  // update, exactly like the old inline closure did.
  setInstalled: Dispatch<SetStateAction<InstalledPack[]>>;
  setPacks: (v: PackCandidate[]) => void;
  setSelectedPack: (v: string | null) => void;
  setInstallingPack: (v: string | null) => void;
  setEngineProgress: (v: EngineProgress | null) => void;
  setLangError: (v: string | null) => void;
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

export function useOnboardingSlice(deps: OnboardingSliceDeps) {
  const {
    profileId,
    selectedPack,
    setStep,
    setProfiles,
    setOnboardError,
    setProfileId,
    setDisplayName,
    setInstalled,
    setPacks,
    setSelectedPack,
    setInstallingPack,
    setEngineProgress,
    setLangError,
    setNextGoal,
    setFirstRunSteps,
    setPathNodes,
    setNextOffer,
    setEnvironments,
    setDisplay,
    setPacksPending,
    applyPlan,
    loadProfilePrefs,
    refreshMine,
    refreshLanguages,
    refreshInstalled,
    markSettingsSaved,
  } = deps;

  // ---- owned state (moved verbatim from App()'s declarations) ----
  const [profileName, setProfileName] = useState("");
  const [speechModels, setSpeechModels] = useState<SpeechModel[]>([]);
  // FEEL-LOADING-001: the model whose install_model transfer is in flight;
  // the Download button must not stay live through a hundreds-of-MB pull.
  const [installingSpeechModel, setInstallingSpeechModel] = useState<string | null>(null);
  const [speechModel, setSpeechModel] = useState<string>("off");
  // K-98 (ADR-0042): device default + per-locale overrides, and the model-list
  // refresh in flight. Optional surfaces — Settings renders nothing if absent.
  const [speechPref, setSpeechPref] = useState<SpeechPref | null>(null);
  const [catalogBusy, setCatalogBusy] = useState(false);
  const [deviceTier, setDeviceTier] = useState<DeviceTier | null>(null);
  const [micChosen, setMicChosen] = useState(false);
  const [speechComponents, setSpeechComponents] = useState<SpeechComponent[]>([]);
  const [speechInstalling, setSpeechInstalling] = useState(false);

  // ---- speech model management family ----

  async function installSpeechModel(modelId: string) {
    const inv = detectInvoke();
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
      await refreshSpeech();
    } catch (e) {
      setLangError(errorMessage(e, "The speech model list could not be re-read"));
    }
  }

  async function deleteSpeechModel(modelId: string) {
    const inv = detectInvoke();
    if (!inv) return;
    try {
      await inv("delete_model", { modelId });
      setLangError(null);
    } catch (e) {
      setLangError(errorMessage(e));
    }
    try {
      await refreshSpeech();
    } catch (e) {
      setLangError(errorMessage(e, "The speech model list could not be re-read"));
    }
  }

  async function refreshSpeech() {
    const inv = detectInvoke();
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

  async function selectSpeechModel(modelId: string) {
    const inv = detectInvoke();
    if (!inv) return;
    setLangError(null);
    try {
      await inv("set_speech_model", { modelId });
      markSettingsSaved();
    } catch (e) {
      setLangError(errorMessage(e));
    }
    try {
      await refreshSpeech();
    } catch (e) {
      setLangError(errorMessage(e, "The speech model list could not be re-read"));
    }
  }

  // ---- wizard / profile lifecycle ----

  async function createProfile() {
    const inv = detectInvoke();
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

  async function install(id: string) {
    const inv = detectInvoke();
    setOnboardError(null);
    if (inv) {
      // sweep-ts-dup-install: the disabled-state may be stale if the launch
      // read failed; a fresh check keeps the label honest and skips a
      // pointless call (the engine no-ops an already-current install).
      const fresh = await refreshInstalled();
      if (fresh?.some((i) => i.pack_id === id)) {
        // FIX-UX-INSTALL-SELECT-DEADEND-001: an Install click that re-checks
        // and CONFIRMS the pack on the device ends on the same surface as a
        // fresh install — so it gets the same rule: mark Installed AND select,
        // never leave the learner behind a disabled Continue.
        setSelectedPack(id);
        return;
      }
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
      // FIX-UX-INSTALL-SELECT-DEADEND-001: one rule, reused from the import
      // path (locatePackOnboarding below): a successful install marks the row
      // Installed AND selects it, so the learner is never stranded with
      // Continue disabled until they separately discover the radio
      // (2026-12-22 adversarial UX sweep, install/Continue dead end).
      setSelectedPack(id);
    }
  }

  // Owner 2026-10-12: a pack downloaded outside the app has to be usable the
  // moment the wizard asks for a language. Same command and validation as
  // Settings -> import; the record it returns marks the row Installed and
  // selects it, so no second install is asked for.
  async function locatePackOnboarding(file: File) {
    const inv = detectInvoke();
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

  // Choosing a learning language is not a gate: skipping leaves the profile
  // with no active pack, and Settings sets it later.
  function skipPackChoice() {
    setOnboardError(null);
    setSelectedPack(null);
    setStep("microphone");
  }

  // K-98 (ADR-0042): pull the model list from the internet now. The automatic
  // path is the startup check (7-day freshness window) — there is no timer
  // inside a running session; this is the "check right now" affordance the
  // owner asked for — the model may change every release.
  async function refreshModelCatalog() {
    const inv = detectInvoke();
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
      await refreshSpeech();
    } catch (e) {
      setLangError(errorMessage(e, "The speech model list could not be re-read"));
    }
  }

  // K-98: one per-locale override changed. null clears it (back to following
  // the device default). Keyed by pack target locale, never the UI language.
  async function selectPackSpeechModel(locale: string, modelId: string | null) {
    const inv = detectInvoke();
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

  async function loadSpeechComponents() {
    const inv = detectInvoke();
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

  // K-72: "yes" to the microphone does not end setup — it chains into
  // the speech setup step, so the downloads are handled (or consciously
  // skipped) the moment the learner opts into speaking.
  function chooseMicrophone() {
    setMicChosen(true);
    setStep("speech-setup");
    void loadSpeechComponents();
  }

  async function installSpeechComponents() {
    const inv = detectInvoke();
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
    await loadSpeechComponents();
  }

  async function finishOnboarding(micEnabled: boolean) {
    const inv = detectInvoke();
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

  // UI-HYGIENE-001: archive a chooser profile (a test run or an old
  // experiment) without deleting any of its data.
  async function toggleProfileHidden(id: string, hidden: boolean) {
    const inv = detectInvoke();
    if (!inv) return;
    try {
      await inv("set_profile_hidden", { profileId: id, hidden });
      setProfiles((await inv("list_profiles")) as ProfileSummary[]);
    } catch (e) {
      setOnboardError(errorMessage(e, "Could not update this profile"));
    }
  }

  // K-05: resume an existing local profile at launch. The native side
  // validates the id; nothing is sent off this device.
  async function resumeProfile(id: string) {
    const inv = detectInvoke();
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

  return {
    profileName,
    micChosen,
    speechModels,
    installingSpeechModel,
    speechModel,
    speechPref,
    catalogBusy,
    deviceTier,
    speechComponents,
    speechInstalling,
    setProfileName,
    installSpeechModel,
    deleteSpeechModel,
    refreshSpeech,
    selectSpeechModel,
    createProfile,
    install,
    locatePackOnboarding,
    refreshModelCatalog,
    selectPackSpeechModel,
    installSpeechComponents,
    finishOnboarding,
    toggleProfileHidden,
    resumeProfile,
    skipPackChoice,
    chooseMicrophone,
  };
}
