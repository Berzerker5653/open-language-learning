// ARCH-HOTSPOT-2026-11-28: shared default props for the Settings screen's
// test suite. The same ~57-line inert SettingsProps block sat verbatim in
// settings.test.tsx, settings-feel.test.tsx and settings-speech-catalog.test.tsx
// (and a near-copy in loading-feel.test.tsx). It lives here once so a
// SettingsProps change lands in one place instead of four drifting clones.
// Variant differences (speech model id, kana-keyboard declares, build
// identity) ride as explicit overrides at each call site.
import type { SettingsProps } from "./settings";

export const settingsTestBase: SettingsProps = {
  microphoneEnabled: false,
  onSetMicrophone: () => {},
  explainSettings: null,
  onSetExplainEnabled: () => {},
  onSetExplainEndpoint: () => {},
  onSetExplainConsent: () => {},
  microphoneDevice: null,
  microphoneDevices: [],
  onPickMicrophone: () => {},
  onDetectMicrophones: () => {},
  playbackDevice: null,
  playbackOutputs: [],
  canRouteOutput: false,
  onPickPlaybackDevice: () => {},
  romajiMode: "auto",
  onSetRomajiMode: () => {},
  kanaKeyboard: "off",
  onSetKanaKeyboard: () => {},
  packDeclaresKanaKeyboard: true,
  packDeclaresRomanizationDisplay: true,
  micDetectUnavailableReason: null,
  speechModel: "off",
  speechModels: [
    {
      id: "org.openlanguage.speech.whisper-ggml-tiny",
      version: "1.0.0",
      license_code: "MIT",
      installed: false,
      installable: true,
      size_bytes: 77691713,
    },
  ],
  onSelectSpeechModel: () => {},
  onInstallModel: () => {},
  onDeleteModel: () => {},
  aligner: null,
  deviceTier: null,
  exportPath: null,
  onExport: () => {},
  restorePath: "",
  restorePreview: null,
  restoreOutcome: null,
  onRestorePathChange: () => {},
  onPreviewRestore: () => {},
  onConfirmRestore: () => {},
  deleteArmed: false,
  onArmDelete: () => {},
  onCancelDelete: () => {},
  onConfirmDelete: () => {},
  switchArmed: false,
  onArmSwitch: () => {},
  onCancelSwitch: () => {},
  onConfirmSwitch: () => {},
  error: null,
  buildIdentity: { version: "0.4.0-alpha.1", commit: "172d2a2", dirty: false },
};
