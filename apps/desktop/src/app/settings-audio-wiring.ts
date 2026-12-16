/**
 * APP-SPLIT-003K: the settings/audio-device wiring slice, moved out of App() without
 * behavior change. App.tsx still owns every hook and all settings/microphone/output
 * state (plus the shared `saveSetting` helper and the `markSettingsSaved` notice
 * path); this module owns the bodies of the engine-backed settings family — budget,
 * display (stress marks / grammar labels), profile prefs reads, the Settings open
 * prime, microphone + output device discovery, and the romaji/kana/explain toggles.
 * The deps object is built once per render in App() at the EARLIEST point where
 * every referenced binding is in scope (the 003C rule), and the thin wrappers App
 * keeps are hoisted `async function` declarations called from JSX event handlers,
 * switchLearning and the deps bundles below — no boot effect reads this bundle.
 * Same pattern as APP-SPLIT-003A..J.
 */
import { after, errorMessage, type Invoke } from "./primitives";
import { listMicrophones, listOutputs, type Microphone, type SpeakerOutput } from "../capture";
import type { SessionPlan } from "../home";
import type { DisplaySettingsView } from "../stress";
import type { KanaKeyboardMode, RomajiMode } from "../settings";
import type { ExplainSettingsView } from "./explain-wiring";

/** Every dependency of the settings/audio-device wiring slice: plain render
 *  values + setters + App-owned refs and callbacks (no hooks). Mirrors exactly
 *  what the old inline closures in App() captured. `saveSetting` and
 *  `primeSettingsReads` stay in App.tsx and are read as values here.
 *  No dep of this slice is read only in a type position — the 003J
 *  typeof-cast trap does not arise. */
export interface SettingsAudioWiringDeps {
  applyPlan: (next: SessionPlan) => void;
  budget: number;
  display: DisplaySettingsView | null;
  inv: Invoke | null;
  packSwitchGen: { current: number };
  primeSettingsReads: () => Promise<void>;
  profileId: string | null;
  saveSetting: <T>(
    cmd: string,
    args: Record<string, unknown>,
    apply: (result: T) => void,
  ) => Promise<void>;
  setBudget: (v: number) => void;
  setCanRouteOutput: (v: boolean) => void;
  setDisplay: (v: DisplaySettingsView) => void;
  setExplainSettings: (v: ExplainSettingsView) => void;
  setKanaKeyboard: (v: KanaKeyboardMode) => void;
  setMicDevice: (v: string | null) => void;
  setMicDevices: (v: Microphone[]) => void;
  setMicEnabled: (v: boolean) => void;
  setPlaybackDevice: (v: string | null) => void;
  setPlaybackOutputs: (v: SpeakerOutput[]) => void;
  setRomajiMode: (v: RomajiMode) => void;
  setRoute: (v: "settings") => void;
  setSettingsDeleteArmed: (v: boolean) => void;
  setSettingsError: (v: string | null) => void;
  setSettingsExportPath: (v: string | null) => void;
  setSettingsLoading: (v: boolean) => void;
}

export async function runChangeBudget(
  deps: SettingsAudioWiringDeps,
  minutes: number,
): Promise<void> {
  const { applyPlan, budget, inv, packSwitchGen, profileId, setBudget, setSettingsError } = deps;

  const previous = budget;
  setBudget(minutes);
  if (inv && profileId) {
    const gen = packSwitchGen.current;
    try {
      const next = (await inv("practice_plan", { profileId, minutes })) as SessionPlan;
      if (gen !== packSwitchGen.current) return;
      applyPlan(next);
    } catch (e) {
      // The optimistic value is only real once the engine has rebuilt the
      // plan around it; otherwise the learner keeps the old budget.
      setBudget(previous);
      setSettingsError(
        `${errorMessage(e, "The study budget could not be saved")}. Reverted to ${previous} minutes.`,
      );
    }
  }
}

export async function runSetStressMode(
  deps: SettingsAudioWiringDeps,
  mode: "auto" | "on" | "off",
): Promise<void> {
  const { inv, profileId, setDisplay, setSettingsError } = deps;

  if (!inv || !profileId) return;
  setSettingsError(null);
  try {
    setDisplay(
      (await inv("set_display_settings", { profileId, stressMode: mode })) as DisplaySettingsView,
    );
  } catch (e) {
    // The engine did not answer, so `display` never changed — the toggle
    // on screen still shows the real stored value. Say the write failed.
    setSettingsError(errorMessage(e, "The stress-mark setting could not be saved"));
  }
}

export async function runSetGrammarLabelsSetting(
  deps: SettingsAudioWiringDeps,
  on: boolean,
): Promise<void> {
  const { display, inv, profileId, setDisplay, setSettingsError } = deps;

  if (!inv || !profileId) return;
  setSettingsError(null);
  try {
    setDisplay(
      (await inv("set_display_settings", {
        profileId,
        stressMode: display?.stress_mode ?? "auto",
        grammarLabels: on,
      })) as DisplaySettingsView,
    );
  } catch (e) {
    setSettingsError(errorMessage(e, "The grammar-label setting could not be saved"));
  }
}

export async function runLoadProfilePrefs(
  deps: SettingsAudioWiringDeps,
  pid: string,
): Promise<void> {
  const { inv, setKanaKeyboard, setMicDevice, setMicEnabled, setPlaybackDevice, setRomajiMode } =
    deps;

  if (!inv) return;
  try {
    setMicEnabled((await inv("get_microphone_enabled", { profileId: pid })) as boolean);
    setMicDevice((await inv("get_microphone_device", { profileId: pid })) as string | null);
    setPlaybackDevice((await inv("get_playback_device", { profileId: pid })) as string | null);
    setRomajiMode((await inv("get_romaji_mode", { profileId: pid })) as RomajiMode);
    setKanaKeyboard((await inv("get_kana_keyboard", { profileId: pid })) as KanaKeyboardMode);
  } catch {
    /* keep the conservative defaults; opening Settings re-reads them */
  }
}

export async function runOpenSettings(deps: SettingsAudioWiringDeps): Promise<void> {
  const {
    inv,
    primeSettingsReads,
    profileId,
    setRoute,
    setSettingsDeleteArmed,
    setSettingsError,
    setSettingsExportPath,
    setSettingsLoading,
  } = deps;

  setRoute("settings");
  setSettingsError(null);
  setSettingsExportPath(null);
  setSettingsDeleteArmed(false);
  if (!inv || !profileId) return;
  // FEEL-LOADING-001: six reads, no signal, until now.
  setSettingsLoading(true);
  try {
    await primeSettingsReads();
  } finally {
    setSettingsLoading(false);
  }
}

export async function runRefreshMicrophones(deps: SettingsAudioWiringDeps): Promise<void> {
  const { setMicDevices } = deps;

  try {
    const listed = await Promise.race([
      listMicrophones(navigator.mediaDevices),
      after<Microphone[]>(2000, []),
    ]);
    setMicDevices(listed);
  } catch {
    setMicDevices([]);
  }
}

export async function runRefreshOutputs(deps: SettingsAudioWiringDeps): Promise<void> {
  const { setCanRouteOutput, setPlaybackOutputs } = deps;

  const probe = new Audio();
  setCanRouteOutput(
    typeof (probe as HTMLMediaElement & { setSinkId?: unknown }).setSinkId === "function",
  );
  try {
    const listed = await Promise.race([
      listOutputs(navigator.mediaDevices),
      after<SpeakerOutput[]>(2000, []),
    ]);
    setPlaybackOutputs(listed);
  } catch {
    setPlaybackOutputs([]);
  }
}

export async function runSetMicSetting(
  deps: SettingsAudioWiringDeps,
  enabled: boolean,
): Promise<void> {
  const { profileId, saveSetting, setMicEnabled } = deps;

  await saveSetting<boolean>("set_microphone_enabled", { profileId, enabled }, setMicEnabled);
}

export async function runPickPlaybackSetting(
  deps: SettingsAudioWiringDeps,
  deviceId: string | null,
): Promise<void> {
  const { profileId, saveSetting, setPlaybackDevice } = deps;

  await saveSetting<string | null>(
    "set_playback_device",
    { profileId, deviceId },
    setPlaybackDevice,
  );
}

export async function runSetRomajiSetting(
  deps: SettingsAudioWiringDeps,
  mode: RomajiMode,
): Promise<void> {
  const { profileId, saveSetting, setRomajiMode } = deps;

  await saveSetting<RomajiMode>("set_romaji_mode", { profileId, mode }, setRomajiMode);
}

export async function runSetKanaKeyboardSetting(
  deps: SettingsAudioWiringDeps,
  mode: KanaKeyboardMode,
): Promise<void> {
  const { profileId, saveSetting, setKanaKeyboard } = deps;

  await saveSetting<KanaKeyboardMode>("set_kana_keyboard", { profileId, mode }, setKanaKeyboard);
}

export async function runSetExplainEnabledSetting(
  deps: SettingsAudioWiringDeps,
  enabled: boolean,
): Promise<void> {
  const { profileId, saveSetting, setExplainSettings } = deps;

  await saveSetting<ExplainSettingsView>(
    "set_explain_settings",
    { profileId, aiEnabled: enabled },
    setExplainSettings,
  );
}

export async function runSetExplainEndpointSetting(
  deps: SettingsAudioWiringDeps,
  baseUrl: string,
  model: string,
): Promise<void> {
  const { profileId, saveSetting, setExplainSettings } = deps;

  await saveSetting<ExplainSettingsView>(
    "set_explain_settings",
    { profileId, aiBaseUrl: baseUrl, aiModel: model },
    setExplainSettings,
  );
}

export async function runSetExplainConsentSetting(
  deps: SettingsAudioWiringDeps,
  granted: boolean,
): Promise<void> {
  const { profileId, saveSetting, setExplainSettings } = deps;

  await saveSetting<ExplainSettingsView>(
    "set_explain_consent",
    { profileId, granted },
    setExplainSettings,
  );
}
