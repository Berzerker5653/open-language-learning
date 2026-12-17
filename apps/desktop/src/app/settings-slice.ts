/**
 * SPLIT-REACT-SURFACES-001-C (review §5 phase 3): the settings slice — a
 * slice hook that OWNS its state, the ladder's end-state change. The
 * settings/audio-device family moves here from settings-audio-wiring.ts
 * (deleted): budget, the microphone/output device discovery + selection,
 * the romaji/kana/explain toggles, the profile-prefs read, the Settings
 * open prime, and the shared `saveSetting` path. The 12 owned useStates
 * moved here verbatim from App()'s declarations.
 *
 * OWNERSHIP MEASURED at the move: micEnabled/display/settingsDeleteArmed
 * stay App-owned (the walkthrough smoke handshake, the boot/pack-switch
 * effects and settings-wiring write them too), as do route, the notice
 * path (markSettingsSaved), applyPlan, profileId, the pack-switch
 * generation ref and primeSettingsReads (the settings-wiring bridge) —
 * the slice borrows them. Every handler calls detectInvoke() locally (the
 * free-writing precedent), so `inv` is not a dep. `saveSetting` and
 * `pickMicrophoneSetting` move in whole: their only callers are in this
 * family. Deps = the 10 genuine cross-slice inputs.
 */
import { useState } from "react";
import { after, detectInvoke, errorMessage } from "./primitives";
import { listMicrophones, listOutputs, type Microphone, type SpeakerOutput } from "../capture";
import type { SessionPlan } from "../home";
import type { DisplaySettingsView } from "../stress";
import type { KanaKeyboardMode, RomajiMode } from "../settings";
import type { ExplainSettingsView } from "./explain-wiring";

/** Everything the settings slice does NOT own: App-level inputs the
 *  settings/audio-device handlers reach across the slice boundary. */
export interface SettingsSliceDeps {
  profileId: string | null;
  /** The pack-switch generation guard (a ref): changeBudget bails when the
   *  learner switched packs mid-write. */
  packSwitchGen: { current: number };
  applyPlan: (next: SessionPlan) => void;
  /** The settings-wiring bridge: openSettings primes the six reads. */
  primeSettingsReads: () => Promise<void>;
  setRoute: (v: "settings") => void;
  // display is shared (walkthrough + boot/pack-switch effects write it) —
  // the slice borrows the setter and reads the value for the grammar toggle.
  display: DisplaySettingsView | null;
  setDisplay: (v: DisplaySettingsView) => void;
  // micEnabled is shared (walkthrough + settings-wiring prime write it).
  setMicEnabled: (v: boolean) => void;
  // settingsDeleteArmed is shared (settings-wiring + the Settings JSX write it).
  setSettingsDeleteArmed: (v: boolean) => void;
  markSettingsSaved: () => void;
}

export function useSettingsSlice(deps: SettingsSliceDeps) {
  const {
    profileId,
    packSwitchGen,
    applyPlan,
    primeSettingsReads,
    setRoute,
    display,
    setDisplay,
    setMicEnabled,
    setSettingsDeleteArmed,
    markSettingsSaved,
  } = deps;

  // ---- owned state (moved verbatim from App()'s declarations) ----
  const [budget, setBudget] = useState(5);
  // K-64: the stored capture device (null = system default) plus the list the
  // browser will name. Labels only exist once access has been granted, so an
  // empty list is expected on a fresh profile and the copy says so.
  const [micDevice, setMicDevice] = useState<string | null>(null);
  const [micDevices, setMicDevices] = useState<Microphone[]>([]);
  // K-88: the output device this profile plays on (null = system default).
  const [playbackDevice, setPlaybackDevice] = useState<string | null>(null);
  const [playbackOutputs, setPlaybackOutputs] = useState<SpeakerOutput[]>([]);
  const [canRouteOutput, setCanRouteOutput] = useState(false);
  const [romajiMode, setRomajiMode] = useState<RomajiMode>("auto");
  const [kanaKeyboard, setKanaKeyboard] = useState<KanaKeyboardMode>("off");
  // G4-EXPLAIN-001: the opt-in explain provider settings (null until primed).
  const [explainSettings, setExplainSettings] = useState<ExplainSettingsView | null>(null);
  const [settingsExportPath, setSettingsExportPath] = useState<string | null>(null);
  const [settingsError, setSettingsError] = useState<string | null>(null);
  // FEEL-LOADING-001: the six prime reads of openSettings land at their own
  // pace and used to populate the page silently; the tick confirms the six
  // toggles/selects whose IPC write used to fire with no feedback.
  const [settingsLoading, setSettingsLoading] = useState(false);

  // K-MODULARIZE: one tiny save path for the engine-backed settings toggles —
  // the same guard, clear-error, apply-and-confirm shape was repeated verbatim
  // in five handlers. `saveSetting` is that shape; each handler is one line.
  // Moved in whole with this family: its only callers live here.
  async function saveSetting<T>(
    cmd: string,
    args: Record<string, unknown>,
    apply: (result: T) => void,
  ) {
    const inv = detectInvoke();
    if (!inv || !profileId) return;
    setSettingsError(null);
    try {
      apply((await inv(cmd, args)) as T);
      markSettingsSaved();
    } catch (e) {
      setSettingsError(errorMessage(e));
    }
  }

  async function changeBudget(minutes: number) {
    const inv = detectInvoke();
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

  async function setStressMode(mode: "auto" | "on" | "off") {
    const inv = detectInvoke();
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

  // GRAMMAR-LABELS-001: the one global show/hide for the interlinear
  // grammar labels (display setting only — grading and scheduling never
  // see it). The stress-mode key is sent unchanged so the write cannot
  // clobber it.
  async function setGrammarLabelsSetting(on: boolean) {
    const inv = detectInvoke();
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

  // SETTINGS-001: engine-backed settings are read back per profile; a failed
  // read keeps the conservative defaults (opening Settings re-reads them).
  async function loadProfilePrefs(pid: string) {
    const inv = detectInvoke();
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

  async function openSettings() {
    const inv = detectInvoke();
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

  // K-64: names exist only after the browser has granted microphone access
  // once, and a session with no microphone (or no permission handler) can
  // refuse the query outright. That must leave Settings intact: the picker
  // stays empty and the copy explains why. The timeout is not politeness —
  // WebKitGTK is entitled to sit on a device query it can never answer, and a
  // settings nicety is not allowed to freeze the app.
  async function refreshMicrophones() {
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

  // K-88: outputs, same discipline as microphones — WebKitGTK is entitled
  // to sit on a device query it can never answer, so the race and the empty
  // list are legal answers. The capability probe is what the Settings copy
  // branches on: we never show a picker this runtime cannot honour.
  async function refreshOutputs() {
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

  async function setMicSetting(enabled: boolean) {
    await saveSetting<boolean>("set_microphone_enabled", { profileId, enabled }, setMicEnabled);
  }

  async function pickMicrophoneSetting(deviceId: string | null) {
    await saveSetting<string | null>(
      "set_microphone_device",
      { profileId, deviceId },
      setMicDevice,
    );
  }

  async function pickPlaybackSetting(deviceId: string | null) {
    await saveSetting<string | null>(
      "set_playback_device",
      { profileId, deviceId },
      setPlaybackDevice,
    );
  }

  async function setRomajiSetting(mode: RomajiMode) {
    await saveSetting<RomajiMode>("set_romaji_mode", { profileId, mode }, setRomajiMode);
  }

  // Issue #2 phase 1: the in-app kana keyboard is a profile setting that
  // never touches the system layout.
  async function setKanaKeyboardSetting(mode: KanaKeyboardMode) {
    await saveSetting<KanaKeyboardMode>("set_kana_keyboard", { profileId, mode }, setKanaKeyboard);
  }

  // G4-EXPLAIN-001: the opt-in explanation provider. Off by default; the
  // endpoint is exactly what the learner typed (no vendor is baked in), the
  // first send is consent-gated, and consent is revocable right here.
  async function setExplainEnabledSetting(enabled: boolean) {
    await saveSetting<ExplainSettingsView>(
      "set_explain_settings",
      { profileId, aiEnabled: enabled },
      setExplainSettings,
    );
  }
  async function setExplainEndpointSetting(baseUrl: string, model: string) {
    await saveSetting<ExplainSettingsView>(
      "set_explain_settings",
      { profileId, aiBaseUrl: baseUrl, aiModel: model },
      setExplainSettings,
    );
  }
  async function setExplainConsentSetting(granted: boolean) {
    await saveSetting<ExplainSettingsView>(
      "set_explain_consent",
      { profileId, granted },
      setExplainSettings,
    );
  }

  return {
    budget,
    micDevice,
    micDevices,
    playbackDevice,
    playbackOutputs,
    canRouteOutput,
    romajiMode,
    kanaKeyboard,
    explainSettings,
    settingsExportPath,
    settingsError,
    settingsLoading,
    setMicDevice,
    setPlaybackDevice,
    setRomajiMode,
    setKanaKeyboard,
    setExplainSettings,
    setSettingsError,
    setSettingsExportPath,
    changeBudget,
    setStressMode,
    setGrammarLabelsSetting,
    loadProfilePrefs,
    openSettings,
    refreshMicrophones,
    refreshOutputs,
    setMicSetting,
    pickMicrophoneSetting,
    pickPlaybackSetting,
    setRomajiSetting,
    setKanaKeyboardSetting,
    setExplainEnabledSetting,
    setExplainEndpointSetting,
    setExplainConsentSetting,
  };
}
