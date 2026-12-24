/**
 * SETTINGS-001 + K-77: the single Settings surface. Every control here
 * persists through an engine command (`microphone-enabled`, `romaji-mode`,
 * the speech-model preference, `install_model`/`delete_model`, and profile
 * export/delete) — nothing is stored only in the UI. K-77 (owner
 * 2026-10-09): the Languages tab is gone; this route also renders the
 * Language-packs panel, and the speech model picker exists exactly once,
 * here, together with the runtime-availability statement. Copy follows
 * docs/18: it never claims a capability this build lacks. K-90 deleted the
 * synthesis payloads, so the remaining downloads are recognition models;
 * the speech-based checks (pronunciation feedback, dictation recognition)
 * also need a recognition runtime this build may not ship, so a model download here does not make them work —
 * the copy says so instead of implying otherwise. Presentational
 * component: state and IPC live in the App container so every control is
 * renderable in tests.
 */

import { useEffect, useState, type ReactNode } from "react";
import type { Microphone, SpeakerOutput } from "./capture";
import { inLtsServeMode, postServeJson } from "./ipc";
import { errorMessage } from "./app/primitives";
import type { ExplainSettingsView } from "./app/explain-wiring";
import { megabytes, type AlignerStatus, type DeviceTier } from "./language";
import { ErrorAlert } from "./feedback";
export type RomajiMode = "auto" | "always" | "off";

/** In-app input method (issue #2 phase 1); "off" keeps the app passive. */
export type KanaKeyboardMode = "off" | "romaji-kana";

export interface SpeechModelPref {
  id: string;
  version: string;
  license_code: string;
  installed: boolean;
  /// False when the catalog lists a payload this build cannot deliver;
  /// the card must not offer a download for it.
  installable: boolean;
  size_bytes: number;
}

/** K-98 (ADR-0042): the full speech preference as the engine stores it
 * (speech-pref.json) — device default plus per-locale overrides keyed by
 * the pack's TARGET locale, never the app's display language. */
export interface SpeechPref {
  schema_version: number;
  default_model: string;
  per_language: Record<string, string>;
}

/** What `build_identity` answers: the release this binary was built from. */
export interface BuildIdentity {
  version: string;
  commit: string;
  dirty: boolean;
}
/** What `profile_import_preview` answers: what a backup on disk holds, and
 *  whether this build can read it. Read-only — nothing has been written. */
export interface ImportPreview {
  format_version: number;
  supported: boolean;
  source_profile_name: string;
  exported_at: string;
  events: number;
  corrections: number;
  goals: number;
  mastery: number;
  saved_words: number;
  scheduled_items: number;
  pack_installs: number;
  selected_packs: number;
  recordings: number;
  warnings: string[];
}

/** What `profile_import` answers: the state the store actually holds after
 *  a restore, read back rather than echoed from the file. */
export interface ImportOutcome {
  profile_id: string;
  display_name: string;
  events: number;
  goals: number;
  saved_words: number;
  scheduled_items: number;
  warnings: string[];
}

export interface SettingsProps {
  /** Stored `microphone-enabled` for this profile (false when unset). */
  microphoneEnabled: boolean;
  onSetMicrophone(enabled: boolean): void;
  /** G4-EXPLAIN-001: the AI explanation settings (null until primed). */
  explainSettings: ExplainSettingsView | null;
  onSetExplainEnabled(enabled: boolean): void;
  onSetExplainEndpoint(baseUrl: string, model: string): void;
  onSetExplainConsent(granted: boolean): void;
  /** K-64: stored capture device for this profile (null = system default). */
  microphoneDevice: string | null;
  /** Named audio inputs; empty until the browser has granted access once. */
  microphoneDevices: Microphone[];
  onPickMicrophone(deviceId: string | null): void;
  /** Re-ask the browser for named inputs. */
  onDetectMicrophones(): void;
  /** K-88: stored output device for this profile (null = system default). */
  playbackDevice: string | null;
  /** Named audio outputs; empty when the system reveals none. */
  playbackOutputs: SpeakerOutput[];
  /** Whether this webview can route one element to one output at all. */
  canRouteOutput: boolean;
  onPickPlaybackDevice(deviceId: string | null): void;
  /** Stored `romaji-mode` (exactly the reader's vocabulary). */
  romajiMode: RomajiMode;
  onSetRomajiMode(mode: RomajiMode): void;
  /** Stored `kana-keyboard` (get/set_kana_keyboard). */
  kanaKeyboard: KanaKeyboardMode;
  onSetKanaKeyboard(mode: KanaKeyboardMode): void;
  /** SETTINGS-PACK-CAPABILITY-001: whether the active pack's manifest declares
   * a script the in-app keyboard can type. False hides the whole card — the
   * pack's declared metadata decides, never a language-code check. */
  packDeclaresKanaKeyboard: boolean;
  /** SETTINGS-SCOPE-001: whether ANY installed pack declares the
   * `romanization-display` settings capability on its own manifest. False
   * renders no romaji card at all — a learner with only packs that never
   * granted the control (e.g. Russian-only) never sees a Japanese-only
   * setting. The declaration, not a language constant, is the source. */
  packDeclaresRomanizationDisplay: boolean;
  /** SETTINGS-SCOPE-001: when non-null, "Detect microphones" is disabled and
   * this sentence names why. The reason comes from the serve bridge's
   * capability report (`/api/capabilities`) — the same source as the
   * browser-mode banner — never a local guess. */
  micDetectUnavailableReason: string | null;
  /** The one speech-model preference app-wide (get/set_speech_model). */
  speechModel: string;
  speechModels: SpeechModelPref[];
  onSelectSpeechModel(modelId: string): void;
  onInstallModel(modelId: string): void;
  onDeleteModel(modelId: string): void;
  /** D4 (ADR-0019): the speech runtime this build carries, null until read. */
  aligner: AlignerStatus | null;
  /** K-46: runtime device-tier detection for the recommended model. */
  deviceTier: DeviceTier | null;
  /** Path returned by the last `profile_export`, null until one runs. */
  exportPath: string | null;
  onExport(): void;
  /** R06: a backup path the learner named, plus what the engine said about
   *  it. Nothing is written until `onConfirmRestore`. */
  restorePath: string;
  restorePreview: ImportPreview | null;
  restoreOutcome: ImportOutcome | null;
  onRestorePathChange(path: string): void;
  onPreviewRestore(): void;
  onConfirmRestore(): void;
  /** Two-step delete: armed=false shows only the arming control. */
  deleteArmed: boolean;
  onArmDelete(): void;
  onCancelDelete(): void;
  onConfirmDelete(): void;
  /** O-06 2026-10-10: two-step "leave this profile" — nothing is deleted. */
  switchArmed: boolean;
  onArmSwitch(): void;
  onCancelSwitch(): void;
  onConfirmSwitch(): void;
  /** Release identity this binary reports; null until the read resolves. */
  buildIdentity: BuildIdentity | null;
  error: string | null;
  /** FEEL-LOADING-001: the `openSettings` prime chain is in flight (six
   *  independent reads today populate silently, late). True renders a
   *  breathing skeleton row set so the page announces it is filling. */
  loading?: boolean;
  /** FEEL-LOADING-001: a Settings write just landed in the engine — the
   *  container sets this on the SUCCESS path of a toggle/select and clears
   *  it on a timer. Rendered as a quiet "✓ Saved" live status. */
  saveNotice?: string | null;
  /** FEEL-LOADING-001: the model id whose `install_model` is in flight.
   *  Its button reads "Installing…" with aria-busy, and every model button
   *  (Download and Remove) disables while any install runs — one installer
   *  at a time is the honest state. */
  installingModelId?: string | null;
  /** K-98 (ADR-0042): the full speech preference — device default plus
   * per-locale overrides keyed by what an installed pack TEACHS, never by
   * the app's display language. Absent renders no override UI. */
  speechPref?: SpeechPref | null;
  /** Target locales of the installed packs, deduped — the override rows. */
  speechPackLocales?: string[];
  onSelectPackSpeechModel?: (locale: string, modelId: string | null) => void;
  /** Pull the model list from the internet now (the automatic path is a
   *  startup check gated on a 7-day freshness window — no in-session timer). */
  onRefreshCatalog?: () => void;
  catalogBusy?: boolean;
  /** SERVE-BANNER-001: the serve bridge's capability lines (market meta
   *  rule: this meta never rides the learner's first screen). The App
   *  collected them from the server's own report; they render quietly in
   *  the About this build card, under the build identity. */
  serveNotice?: string[] | null;
}

const ROMAJI_MODES: { value: RomajiMode; label: string }[] = [
  { value: "auto", label: "Auto — fade as my reading grows" },
  { value: "always", label: "Always show romaji" },
  { value: "off", label: "Off — Japanese script only" },
];

const KANA_KEYBOARD_MODES: { value: KanaKeyboardMode; label: string }[] = [
  { value: "off", label: "Off — I use the system keyboard or IME" },
  { value: "romaji-kana", label: "On — type romaji, get kana, inside the app" },
];

const SPEECH_MODEL_LABELS: Record<string, string> = {
  "org.openlanguage.speech.whisper-ggml-tiny": "Whisper Tiny — smallest, lightest",
  "org.openlanguage.speech.whisper-ggml-base": "Whisper Base — larger download and memory",
  "org.openlanguage.speech.whisper-ggml-small": "Whisper Small — largest download and memory",
  "org.openlanguage.speech.sherpa-whisper-tiny": "Whisper Tiny (sherpa-onnx) — smallest, lightest",
};

/// One honest sentence about the speech runtime, distinguishing the three ways
/// it can be missing. Never claims a runtime this build does not ship, and
/// never calls a CPU-floor abstention an absence.
function alignerLine(a: AlignerStatus | null): string {
  if (!a) return "Speech runtime: status could not be read.";
  if (a.available) {
    const from =
      a.source === "bundled" ? "bundled in this build" : "resolved from a development runtime path";
    return `Speech runtime: whisper.cpp ${a.runtime_version ?? "version unknown"}, ${from}.`;
  }
  switch (a.reason) {
    case "speech-model-off":
      return "Speech runtime: available, but the speech model is switched off in the picker above, so speaking checks abstain until you pick one.";
    case "aligner-cpu-unsupported":
      return `Speech runtime: this build carries it, but this CPU is below the instruction set it was compiled for (${a.requires_cpu ?? "x86-64-v3"}). Speaking checks abstain; every other activity works.`;
    default:
      return "Speech runtime: this build does not include whisper.cpp, so pronunciation feedback and dictation abstain. Downloading a model here does not change that.";
  }
}

/// English count agreement for the restore copy: `counted(1, "saved word")`
/// is "1 saved word", `counted(4, "saved word")` is "4 saved words". Sweep
/// finding 24 (2026-10-26): the restore preview/result hard-wrote plural
/// nouns, so a single item read "1 language packs" to the learner. Exported
/// so the export/restore journey derives its expected copy from the same
/// rule instead of restating the counts by hand.
export function counted(n: number, singular: string): string {
  return `${n} ${n === 1 ? singular : `${singular}s`}`;
}

/**
 * I03: readiness before the controls. A learner should learn what speaking can
 * actually do on this device before reaching a control that cannot do it —
 * microphone, the selected model's presence, and the runtime status, in one
 * line, with the fix or the alternative named.
 */
export function speechReadiness(
  microphoneEnabled: boolean,
  speechModel: string,
  speechModels: { id: string; installed: boolean }[],
  aligner: AlignerStatus | null,
): string {
  const mic = microphoneEnabled
    ? "Microphone: allowed."
    : "Microphone: off — speaking activities abstain and nothing is recorded.";
  const chosen = speechModels.find((m) => m.id === speechModel);
  const model =
    speechModel === "off" || !chosen
      ? "Speech model: off — speaking checks say so instead of guessing."
      : chosen.installed
        ? `Speech model: ${SPEECH_MODEL_LABELS[chosen.id] ?? chosen.id} is already on this device.`
        : `Speech model: ${SPEECH_MODEL_LABELS[chosen.id] ?? chosen.id} is selected but not on this device yet — download it below, or speaking checks abstain.`;
  return `${mic} ${model} ${alignerLine(aligner)}`;
}

/**
 * SETTINGS-TEXT-COLLAPSE-001: Settings prose folded, never cut. Each prose
 * block shows a faithful one-line summary behind a native `<details>`/
 * `<summary>` disclosure — the platform disclosure widget, so screen-reader
 * semantics come from the element itself, not from JS or ARIA re-invention.
 * The full canonical prose always renders inside the expander and is mirrored
 * verbatim in the docs bundle (docs/18_PUBLIC_CLAIMS_AND_SCOPE.md, "Settings
 * prose"); the app copy and the docs text are the same text, so collapsing
 * hides length, never information.
 */
function ProseNote(p: {
  /** Faithful one-line lead-in shown while collapsed. */
  summary: string;
  /** Preserves a journey-test hook on the full-text node. */
  testid?: string;
  children: ReactNode;
}) {
  return (
    <details className="prose-note">
      <summary>{p.summary}</summary>
      <p>
        <small {...(p.testid ? { "data-testid": p.testid } : {})}>{p.children}</small>
      </p>
    </details>
  );
}

/** FEEL-SETTINGS-001: the jump target for one Settings card. The jump rides
 *  buttons + scrollIntoView, NEVER an `<a href="#…">` — mobile-screens.tsx
 *  reads location.hash for screen routing, so a hash anchor would route the
 *  app instead of scrolling the page. */
function scrollToSettingsSection(id: string): void {
  const el = document.getElementById(id);
  if (!el) return;
  const reduce = window.matchMedia?.("(prefers-reduced-motion: reduce)").matches;
  el.scrollIntoView({ behavior: reduce ? "auto" : "smooth", block: "start" });
}

export function Settings(p: SettingsProps) {
  // FEEL-SETTINGS-001: per-domain contents row for the long Settings scroll.
  // One chip per VISIBLE card — conditional cards get a chip exactly when
  // their card renders, so a chip never jumps to nothing.
  const sections: { id: string; label: string }[] = [
    { id: "settings-mic", label: "Microphone" },
    ...(p.packDeclaresRomanizationDisplay ? [{ id: "settings-romaji", label: "Romaji" }] : []),
    ...(p.packDeclaresKanaKeyboard ? [{ id: "settings-kana", label: "Kana keyboard" }] : []),
    { id: "settings-ai", label: "AI explanations" },
    { id: "settings-profile", label: "Profile data" },
    { id: "settings-speech", label: "Speech" },
    { id: "settings-runtimes", label: "Speech runtimes" },
    ...(inLtsServeMode() ? [{ id: "settings-lan", label: "Local network" }] : []),
    { id: "settings-build", label: "About this build" },
  ];
  return (
    <section aria-label="Settings">
      <h2>Settings</h2>
      <nav
        aria-label="Settings sections"
        className="settings-contents"
        data-testid="settings-contents"
      >
        {sections.map((s) => (
          <button
            key={s.id}
            type="button"
            className="contents-chip"
            onClick={() => scrollToSettingsSection(s.id)}
          >
            {s.label}
          </button>
        ))}
      </nav>
      {p.loading && (
        // FEEL-LOADING-001: six prime reads land at their own pace today
        // with no signal at all — the skeleton says "filling in".
        <div
          className="skeleton-list"
          role="status"
          aria-label="Loading settings"
          data-testid="settings-loading-skeleton"
        >
          <span className="skeleton-row" />
          <span className="skeleton-row" />
          <span className="skeleton-row" />
        </div>
      )}
      {p.saveNotice && (
        // FEEL-LOADING-001: the write landed. A quiet live status — role=
        // "status" so assistive tech hears it, .save-tick (ok family) so it
        // reads as success, never as a warning.
        <p role="status" className="notice save-tick" data-testid="settings-save-tick">
          <span aria-hidden="true">✓ </span>
          {p.saveNotice}
        </p>
      )}
      {p.error && <ErrorAlert message={p.error} />}

      <div className="card" id="settings-mic" data-settings-anchor="settings-mic">
        <h3>Microphone</h3>
        <label htmlFor="mic-enabled" className="radio-row">
          <input
            id="mic-enabled"
            type="checkbox"
            checked={p.microphoneEnabled}
            onChange={(e) => p.onSetMicrophone(e.target.checked)}
          />{" "}
          Allow microphone access for speaking activities
        </label>
        <ProseNote summary="The setting is enforced: while it is off, the app never asks the system for microphone access.">
          The setting is enforced: while it is off, the app never asks the system for microphone
          access — pressing Record shows a note pointing here instead. Speaking activities abstain;
          reading, writing, listening, and every other activity work without a microphone, and
          turning this off never blocks progress.
        </ProseNote>
        <label htmlFor="mic-device">
          Microphone to record from
          <select
            id="mic-device"
            value={p.microphoneDevice ?? ""}
            onChange={(e) => p.onPickMicrophone(e.target.value || null)}
          >
            <option value="">System default</option>
            {p.microphoneDevices.map((d) => (
              <option key={d.deviceId} value={d.deviceId}>
                {d.label}
              </option>
            ))}
          </select>
        </label>
        <ProseNote
          summary={
            p.microphoneDevices.length === 0
              ? "Microphone names appear once you allow access; recording from the system default works until then."
              : "The chosen microphone is stored for this profile, with an honest fallback to the system default."
          }
        >
          {p.microphoneDevices.length === 0
            ? "There is nothing to list yet: the browser only reveals microphone names after you allow microphone access once. Recording from the system default works until then."
            : "The choice is stored for this profile. If the chosen microphone is unplugged, the app says so and records from the system default for that one recording instead of switching silently."}
        </ProseNote>
        <p>
          <button
            id="mic-detect"
            type="button"
            onClick={p.onDetectMicrophones}
            disabled={p.micDetectUnavailableReason !== null}
            title={p.micDetectUnavailableReason ?? undefined}
          >
            Detect microphones
          </button>
        </p>
        {/* SETTINGS-SCOPE-001: in a context where the browser cannot reveal
            inputs (e.g. serve mode over an insecure origin), the control is
            gray with the server's own reason — same capability source as the
            browser-mode banner — instead of a live button to a dead promise. */}
        {p.micDetectUnavailableReason && (
          <p className="notice" data-testid="mic-detect-unavailable">
            {p.micDetectUnavailableReason}
          </p>
        )}
      </div>

      {/* SETTINGS-SCOPE-001 (owner phone dogfood): the romanization card
          exists only while an INSTALLED pack's manifest grants it via
          `settings_capabilities: [romanization-display]`. A Russian-only
          learner never sees a Japanese-only control — the packs'
          declarations decide, never a language constant in this page. */}
      {p.packDeclaresRomanizationDisplay && (
        <div className="card" id="settings-romaji" data-settings-anchor="settings-romaji">
          <h3>Romaji (romanisation) display</h3>
          <fieldset>
            <legend>Show romaji alongside Japanese text</legend>
            {ROMAJI_MODES.map((m) => (
              <label key={m.value} className="radio-row">
                <input
                  type="radio"
                  name="romaji-mode"
                  value={m.value}
                  checked={p.romajiMode === m.value}
                  onChange={() => p.onSetRomajiMode(m.value)}
                />{" "}
                {m.label}
              </label>
            ))}
          </fieldset>
          <ProseNote summary="Romaji is a temporary scaffold: Auto fades it as reading grows, and the choice never blocks progression.">
            Romaji is a temporary scaffold: content is stored in Japanese script, and Auto fades
            romanisation as reading grows. Your choice is honored everywhere and never blocks
            progression.
          </ProseNote>
        </div>
      )}
      {/* SETTINGS-PACK-CAPABILITY-001: the card exists only while the active
          pack's own manifest declares a script this keyboard can type. A
          Cyrillic-only pack never sees the control, because the pack never
          granted it — not because the app knows "Russian". */}
      {p.packDeclaresKanaKeyboard && (
        <div className="card" id="settings-kana" data-settings-anchor="settings-kana">
          <h3>Kana keyboard (in-app)</h3>
          <fieldset>
            <legend>Type Japanese in the app without changing the system keyboard</legend>
            {KANA_KEYBOARD_MODES.map((m) => (
              <label key={m.value} className="radio-row">
                <input
                  type="radio"
                  name="kana-keyboard"
                  value={m.value}
                  checked={p.kanaKeyboard === m.value}
                  onChange={() => p.onSetKanaKeyboard(m.value)}
                />{" "}
                {m.label}
              </label>
            ))}
          </fieldset>
          <ProseNote summary="Romaji is converted to kana inside the app's own answer fields — nothing is installed and your system layout stays exactly as it is.">
            Romaji is converted to kana inside the app's own answer fields — nothing is installed
            and your system layout stays exactly as it is. A platform IME still works when you
            prefer it: the app steps back while an IME is composing, and turns no key when this is
            off. Kanji candidates follow the pack's own vocabulary in a later pass; free text
            outside it stays kana.
          </ProseNote>
        </div>
      )}

      <div className="card" id="settings-ai" data-settings-anchor="settings-ai">
        <h3>AI explanations</h3>
        <label htmlFor="ai-enabled" className="radio-row">
          <input
            id="ai-enabled"
            type="checkbox"
            checked={p.explainSettings?.ai_enabled ?? false}
            onChange={(e) => p.onSetExplainEnabled(e.target.checked)}
          />{" "}
          Instant explanations on exercise cards
        </label>
        <form
          onSubmit={(e) => {
            e.preventDefault();
            const form = new FormData(e.currentTarget);
            p.onSetExplainEndpoint(
              String(form.get("ai-base-url") ?? ""),
              String(form.get("ai-model") ?? ""),
            );
          }}
        >
          <label htmlFor="ai-base-url">
            Explanation model base URL
            <input
              id="ai-base-url"
              name="ai-base-url"
              type="text"
              autoComplete="off"
              key={`url:${p.explainSettings?.ai_base_url ?? ""}`}
              defaultValue={p.explainSettings?.ai_base_url ?? ""}
              placeholder="The OpenAI-compatible URL of a model server you run or choose"
            />
          </label>
          <label htmlFor="ai-model">
            Model name
            <input
              id="ai-model"
              name="ai-model"
              type="text"
              autoComplete="off"
              key={`model:${p.explainSettings?.ai_model ?? ""}`}
              defaultValue={p.explainSettings?.ai_model ?? ""}
              placeholder="The model name that endpoint accepts"
            />
          </label>
          <div className="btn-row">
            <button type="submit" className="btn btn--quiet">
              Save endpoint
            </button>
          </div>
        </form>
        {p.explainSettings?.consent_granted ? (
          <p className="radio-row">
            You allowed card text to be sent for explanations.{" "}
            <button
              type="button"
              className="btn btn--quiet"
              data-testid="explain-consent-revoke"
              onClick={() => p.onSetExplainConsent(false)}
            >
              Revoke
            </button>
          </p>
        ) : (
          <p>
            <small>
              The app will ask before sending anything the first time you press Explain.
            </small>
          </p>
        )}
        <ProseNote summary="Explanations are information only — never a grade — and sending only ever goes to the endpoint you typed.">
          With this off (the default) the app never contacts any model: the exercise cards behave
          exactly as they always have. When on, pressing Explain sends only the current card text
          and the learning direction to the base URL you configured — never your profile, history,
          or recordings. Nothing the model answers is stored, graded, or allowed to influence your
          plan; revoke the one-time consent above at any time.
        </ProseNote>
      </div>

      <div className="card" id="settings-profile" data-settings-anchor="settings-profile">
        <h3>Profile data</h3>
        <ProseNote summary="Export, restore, and switching all live here; an export is a readable JSON file, and no audio is ever part of one.">
          The privacy notice promises you can export or delete your local profile data at any time —
          both are here, and switching profiles starts here too. Switching only leaves the current
          profile; it deletes nothing. An export is a readable JSON file holding your profile,
          settings, your answers and the help you asked for, saved words, and review schedule.
          Recording metadata is not included, and no audio is ever part of an export.
        </ProseNote>
        <div className="btn-row">
          <button type="button" className="btn" onClick={p.onExport}>
            Export profile data
          </button>
        </div>
        {p.exportPath && (
          <p className="notice" data-testid="settings-export-path">
            Export written to: {p.exportPath}
          </p>
        )}
        <div className="field">
          <label htmlFor="restore-path">Restore from a backup file</label>
          <input
            id="restore-path"
            type="text"
            data-testid="settings-restore-path"
            value={p.restorePath}
            onChange={(e) => p.onRestorePathChange(e.target.value)}
            placeholder="path shown by Export profile data"
          />
        </div>
        <div className="btn-row">
          <button
            type="button"
            className="btn btn--quiet"
            data-testid="settings-restore-check"
            onClick={p.onPreviewRestore}
            disabled={p.restorePath.trim() === ""}
          >
            Check a backup…
          </button>
        </div>
        {p.restorePreview && (
          <div className="notice" data-testid="settings-restore-preview">
            <p>
              <strong>{p.restorePreview.source_profile_name}</strong>, exported{" "}
              {p.restorePreview.exported_at} (backup format version{" "}
              {p.restorePreview.format_version}).
            </p>
            <ul>
              <li>{counted(p.restorePreview.saved_words, "saved word")}</li>
              <li>{counted(p.restorePreview.events, "recorded attempt")}</li>
              <li>{counted(p.restorePreview.goals, "goal")}</li>
              <li>{counted(p.restorePreview.scheduled_items, "scheduled review")}</li>
              <li>{counted(p.restorePreview.pack_installs, "language pack")}</li>
            </ul>
            {p.restorePreview.warnings.length > 0 && (
              <ul data-testid="settings-restore-warnings">
                {p.restorePreview.warnings.map((warning) => (
                  <li key={warning}>{warning}</li>
                ))}
              </ul>
            )}
          </div>
        )}
        {p.restorePreview?.supported ? (
          <div className="btn-row">
            <button
              type="button"
              className="btn btn--primary"
              data-testid="settings-restore-confirm"
              onClick={p.onConfirmRestore}
            >
              Restore as a new profile
            </button>
          </div>
        ) : null}
        {p.restoreOutcome && (
          <div className="notice" data-testid="settings-restore-result">
            <p>
              Restored as {p.restoreOutcome.display_name}. On this device now:{" "}
              {counted(p.restoreOutcome.saved_words, "saved word")},{" "}
              {counted(p.restoreOutcome.events, "recorded attempt")},{" "}
              {counted(p.restoreOutcome.goals, "goal")}, and{" "}
              {counted(p.restoreOutcome.scheduled_items, "scheduled review")}.
            </p>
            <ProseNote
              summary="A restore reads a backup you exported and always creates a new profile — never a replacement."
              testid="settings-restore-note"
            >
              A restore reads a backup you exported. Nothing changed until you confirmed, the
              restore always creates a new profile instead of replacing the one you use, and a
              backup this version cannot read is refused rather than guessed at.
            </ProseNote>
          </div>
        )}
        {p.switchArmed ? (
          <div role="group" aria-label="Switch profile confirmation" className="btn-row">
            <button type="button" className="btn btn--primary" onClick={p.onConfirmSwitch}>
              Yes, switch profile
            </button>
            <button type="button" className="btn btn--quiet" onClick={p.onCancelSwitch}>
              Cancel
            </button>
          </div>
        ) : (
          <div className="btn-row">
            <button type="button" className="btn btn--quiet" onClick={p.onArmSwitch}>
              Switch profile…
            </button>
          </div>
        )}
        <ProseNote
          summary="Switching deletes nothing: each profile keeps its own data and waits for you in the picker."
          testid="settings-switch-note"
        >
          Switching deletes nothing: each profile keeps its own progress, saved words, and settings,
          and waits for you in the picker.
        </ProseNote>
        {p.deleteArmed ? (
          <div role="group" aria-label="Delete confirmation" className="btn-row">
            <button type="button" className="btn btn--primary" onClick={p.onConfirmDelete}>
              Yes, delete this profile and all its local data
            </button>
            <button type="button" className="btn btn--quiet" onClick={p.onCancelDelete}>
              Cancel
            </button>
          </div>
        ) : (
          <div className="btn-row">
            <button type="button" className="btn btn--quiet" onClick={p.onArmDelete}>
              Delete profile data…
            </button>
          </div>
        )}
        <ProseNote
          summary="Deleting is final: one explicit confirmation, then all of the profile's local data on this device is gone."
          testid="settings-delete-note"
        >
          Deleting removes this profile and all of its learning data on this device, and cannot be
          undone. The app asks for one explicit confirmation before anything is deleted.
        </ProseNote>
      </div>

      <div className="card" id="settings-speech" data-settings-anchor="settings-speech">
        <h3>Speech</h3>
        {/* I03: this summary sits above the picker on purpose — the status is
            read before the controls are offered, not after a dead end. */}
        <p
          className="meta pack-posture"
          data-aligner={p.aligner?.available ? "yes" : "no"}
          data-testid="settings-speech-readiness"
        >
          {speechReadiness(p.microphoneEnabled, p.speechModel, p.speechModels, p.aligner)}
        </p>
        <label htmlFor="speech-model">
          Active speech model
          <select
            id="speech-model"
            value={p.speechModel}
            onChange={(e) => p.onSelectSpeechModel(e.target.value)}
          >
            <option value="off">Off — speaking activities abstain</option>
            {p.speechModels.map((m) => (
              <option key={m.id} value={m.id}>
                {SPEECH_MODEL_LABELS[m.id] ?? m.id} — v{m.version}, {m.license_code}
                {m.installed ? " (installed)" : " (not downloaded)"}
              </option>
            ))}
          </select>
        </label>
        <ProseNote summary="This is the app's one speech-model preference; the models themselves are listed below with sizes, licenses, and downloads.">
          This is the app&apos;s one speech-model preference; the models themselves are listed below
          with their sizes, licenses, and downloads.
        </ProseNote>

        {p.onRefreshCatalog && (
          <p className="meta">
            <button
              type="button"
              className="btn btn--quiet"
              onClick={p.onRefreshCatalog}
              disabled={p.catalogBusy}
              aria-busy={p.catalogBusy || undefined}
              data-testid="settings-speech-refresh-catalog"
            >
              {p.catalogBusy ? "Checking…" : "Check for newer models"}
            </button>{" "}
            New speech models arrive from the model list on the internet — the app checks when it
            starts, if it hasn&apos;t checked in a week, and this button checks right now.
          </p>
        )}
        {p.speechPref &&
          p.speechPackLocales &&
          p.speechPackLocales.length > 0 &&
          p.onSelectPackSpeechModel && (
            <div data-testid="settings-speech-per-locale">
              <h4>Per-language speech models</h4>
              <ProseNote summary="Optional per-language overrides of the active speech model, keyed by what an installed pack teaches — never by the app's interface language.">
                Optional overrides per installed language. These follow what each installed pack{" "}
                <em>teaches</em>, never the language the app interface is written in. A language
                with no override follows the active speech model above.
              </ProseNote>
              <ProseNote summary="Being straight about what these choices do today: the app's built-in listening check always uses the small speech model that ships with the app, per-language picks take effect for what runs installed models, and Off makes speaking sit out.">
                Being straight about what these choices do today: the app's built-in listening check
                always uses the small speech model that ships with the app. Your picks here still
                matter everywhere: set a language to Off and its speaking activities sit out instead
                of guessing, and a chosen model is what runs wherever an installed model is used —
                including every newer model that arrives through the model list.
              </ProseNote>
              {p.speechPackLocales.map((locale) => (
                <label key={locale} htmlFor={`speech-model-${locale}`}>
                  {locale}
                  <select
                    id={`speech-model-${locale}`}
                    value={p.speechPref!.per_language[locale] ?? ""}
                    onChange={(e) =>
                      p.onSelectPackSpeechModel!(
                        locale,
                        e.target.value === "" ? null : e.target.value,
                      )
                    }
                  >
                    <option value="">Follow the active speech model</option>
                    <option value="off">Off — speaking activities abstain</option>
                    {p.speechModels.map((m) => (
                      <option key={m.id} value={m.id}>
                        {SPEECH_MODEL_LABELS[m.id] ?? m.id}
                        {m.installed ? "" : " (not downloaded)"}
                      </option>
                    ))}
                  </select>
                </label>
              ))}
            </div>
          )}

        <h4>Speech recognition &amp; pronunciation</h4>
        <ProseNote summary="Optional, fully on-device models: nothing is uploaded, feedback is guided only, and model size never changes pronunciation accuracy.">
          Optional. These local models feed the speech-based checks — pronunciation alignment and
          dictation recognition — or you can turn them off above. They run entirely on this device;
          nothing is uploaded. Pronunciation feedback is <em>guided only</em> (no automatic scoring
          or mastery) until it has been calibrated. For pronunciation feedback the model sizes give
          the same result — pick one your device can comfortably run. Larger models mainly help
          future listening/recognition features, not pronunciation accuracy.
          {p.deviceTier
            ? ` This device was detected as the ${p.deviceTier.tier} tier (${p.deviceTier.cores} cores, ${Math.round(p.deviceTier.total_ram_mb)} MB RAM).`
            : " This device's tier could not be detected, so no model is recommended — pick one your device can comfortably run."}
        </ProseNote>

        {p.speechModels.length > 0 && (
          <ul className="pack-list">
            {p.speechModels.map((m) => {
              // FEEL-LOADING-001: a model install is a real hundreds-of-MB
              // transfer. The button names the state, and no model button
              // stays live while an install is in flight.
              const installing = p.installingModelId === m.id;
              const installBusy = p.installingModelId != null;
              return (
                <li key={m.id}>
                  {SPEECH_MODEL_LABELS[m.id] ?? m.id} — {megabytes(m.size_bytes)} MB,{" "}
                  {m.license_code}
                  {m.installed ? " (installed)" : ""}
                  {p.deviceTier?.recommended_model === m.id ? (
                    <span className="badge">recommended for this device</span>
                  ) : null}
                  {m.installed ? (
                    <button
                      type="button"
                      className="btn btn--quiet"
                      onClick={() => p.onDeleteModel(m.id)}
                      aria-label={`Remove ${SPEECH_MODEL_LABELS[m.id] ?? m.id}`}
                      disabled={installBusy}
                    >
                      Remove
                    </button>
                  ) : m.installable ? (
                    installing ? (
                      <button type="button" className="btn btn--primary" aria-busy="true" disabled>
                        Installing…
                      </button>
                    ) : (
                      <button
                        type="button"
                        className="btn btn--primary"
                        onClick={() => p.onInstallModel(m.id)}
                        aria-label={`Download ${SPEECH_MODEL_LABELS[m.id] ?? m.id}, about ${megabytes(m.size_bytes)} megabytes`}
                        disabled={installBusy}
                      >
                        Download ~{megabytes(m.size_bytes)} MB
                      </button>
                    )
                  ) : (
                    <span className="meta">not published in this build</span>
                  )}
                </li>
              );
            })}
          </ul>
        )}

        <h4>Playback output</h4>
        {p.canRouteOutput ? (
          <div data-playback-route="picker">
            <label htmlFor="playback-device">
              Device to play audio on
              <select
                id="playback-device"
                value={p.playbackDevice ?? ""}
                onChange={(e) => p.onPickPlaybackDevice(e.target.value || null)}
              >
                <option value="">System default</option>
                {p.playbackOutputs.map((d) => (
                  <option key={d.deviceId} value={d.deviceId}>
                    {d.label}
                  </option>
                ))}
              </select>
            </label>
            <ProseNote
              summary={
                p.playbackOutputs.length === 0
                  ? "No output names revealed yet: playback follows the system sound settings until it does."
                  : "The output choice is stored for this profile, with a system-default fallback for any single clip."
              }
            >
              {p.playbackOutputs.length === 0
                ? "There is nothing to list yet: the system has not revealed any output names. Playback follows the system sound settings until it does."
                : "The choice is stored for this profile: model audio and your own recordings play on it. If the device disappears, that one clip plays on the system default instead of failing."}
            </ProseNote>
          </div>
        ) : (
          <details className="prose-note">
            <summary>This runtime follows the system sound settings for playback.</summary>
            <p data-playback-route="system">
              <small>
                This runtime cannot direct playback to a chosen device, so there is no picker here —
                the system sound settings decide where audio plays.
              </small>
            </p>
          </details>
        )}
      </div>

      <div className="card" id="settings-runtimes" data-settings-anchor="settings-runtimes">
        <h3>Speech runtimes</h3>
        <ProseNote summary="The engines this build ships and can load — honest status, not a choice.">
          The engines this build ships and can load — honest status, not a choice. Pronunciation
          feedback and dictation recognition also need a recognition runtime: where it is absent,
          those checks abstain, and choosing or downloading a model does not change that.
        </ProseNote>
      </div>

      {/* LAN-TOGGLE-PIN-001: the zero-install remote-access fallback
          (docs/22): bind the running serve process to the home network
          behind an expiring pairing PIN. Serve mode only — the desktop
          shell runs no HTTP server to configure. */}
      {inLtsServeMode() && <LanAccessCard />}

      <div className="card" id="settings-build" data-settings-anchor="settings-build">
        <h3>About this build</h3>
        {p.buildIdentity ? (
          <>
            <p className="meta" data-build-commit={p.buildIdentity.commit}>
              Version <strong>{p.buildIdentity.version}</strong>, commit{" "}
              <strong>{p.buildIdentity.commit}</strong>
              {p.buildIdentity.dirty ? " (built from a modified working tree)" : ""}.
            </p>
            {/* The version and commit stay visible — they are the data a report
                needs; only the instruction around them folds. */}
            <ProseNote summary="When you report a platform problem, quote both lines above.">
              Please quote both lines when you report a platform problem — a report that names only
              "the latest version" cannot be matched to a build.
            </ProseNote>
          </>
        ) : (
          <p className="meta">Loading build information…</p>
        )}
        {/* SERVE-BANNER-001: the serve bridge's capability lines moved here
            from the banner above every screen (market meta rule: meta never
            occupies the learner's first screen). Serve mode only — the
            desktop shell has no serveNotice, so desktop renders nothing. */}
        {p.serveNotice && p.serveNotice.length > 0 ? (
          <div data-testid="serve-notice" role="status">
            {p.serveNotice.map((line) => (
              <p key={line} className="meta">
                {line}
              </p>
            ))}
          </div>
        ) : null}
      </div>
    </section>
  );
}

/**
 * LAN-TOGGLE-PIN-001: the 'Allow devices on my home network' card, shown
 * only in serve mode (`window.__LTS_SERVE`). Unlike every other card
 * here, its state lives on the serve process, not in the App container:
 * the card talks to the bridge's own `/lan/*` and `/pair` endpoints
 * (serve.rs), never through an engine command — there is no HTTP server
 * in the desktop shell to configure. The honest label is part of the
 * contract: plain http on the LAN is unencrypted, and the browser blocks
 * the microphone there; Tailscale (docs/22) stays the private path.
 */
interface LanStatusPayload {
  enabled: boolean;
  pin: string | null;
  pin_expires_in_secs: number | null;
  addresses: string[];
  paired_devices: number;
  traffic_note: string;
}

/**
 * FEEL-LOADING-001: the pair request's answer, styled and made live. An
 * unstyled bare paragraph next to a form reads as nothing happened; success
 * rides the notice treatment and failure the alert, both in a polite live
 * region so assistive tech announces the outcome without stealing focus.
 * Extracted as a presentational component so the contract is testable.
 */
export function PairResult(p: { ok: boolean; text: string }) {
  return (
    <p
      className={p.ok ? "notice" : "alert"}
      role={p.ok ? "status" : "alert"}
      aria-live="polite"
      data-testid="lan-pair-message"
    >
      {p.text}
    </p>
  );
}

export function LanAccessCard() {
  const [status, setStatus] = useState<LanStatusPayload | null>(null);
  const [lanError, setLanError] = useState<string | null>(null);
  const [pairPin, setPairPin] = useState("");
  const [pairResult, setPairResult] = useState<{ ok: boolean; text: string } | null>(null);
  // FEEL-LOADING-001: a Pair click today fires again and again — the second
  // request spends nothing but confuses the learner (and a spent PIN makes
  // the first answer look like a failure). One request in flight, button
  // disabled while it runs.
  const [pairing, setPairing] = useState(false);

  useEffect(() => {
    let alive = true;
    fetch("/lan/status", { credentials: "same-origin" })
      .then((res) => (res.ok ? (res.json() as Promise<LanStatusPayload>) : null))
      .then((payload) => {
        if (!alive) return;
        if (payload) setStatus(payload);
        else setLanError("The local-network access endpoint did not answer.");
      })
      .catch(() => alive && setLanError("Could not reach the local-network access endpoint."));
    return () => {
      alive = false;
    };
  }, []);

  async function onToggle(enabled: boolean) {
    setLanError(null);
    try {
      setStatus((await postServeJson("/lan/enable", { enabled })) as LanStatusPayload);
    } catch (e) {
      setLanError(e instanceof Error ? errorMessage(e) : "Could not change local-network access.");
    }
  }

  async function onRotate() {
    setLanError(null);
    try {
      const rotated = (await postServeJson("/lan/rotate", {})) as { pin: string };
      setStatus((s) => (s ? { ...s, pin: rotated.pin } : s));
    } catch (e) {
      setLanError(e instanceof Error ? errorMessage(e) : "Could not refresh the PIN.");
    }
  }

  async function onPair() {
    if (pairing) return;
    setPairResult(null);
    setPairing(true);
    try {
      const result = (await postServeJson("/pair", { pin: pairPin })) as { paired: boolean };
      setPairResult(
        result.paired
          ? { ok: true, text: "Paired — this device reconnects without a PIN." }
          : { ok: false, text: "Pairing failed." },
      );
      setPairPin("");
    } catch (e) {
      setPairResult({
        ok: false,
        text: e instanceof Error ? errorMessage(e) : "That PIN did not work.",
      });
    } finally {
      setPairing(false);
    }
  }

  return (
    <div
      className="card"
      data-testid="lan-access-card"
      id="settings-lan"
      data-settings-anchor="settings-lan"
    >
      <h3>Local network access</h3>
      <p>
        <label htmlFor="lan-enabled">
          <input
            id="lan-enabled"
            type="checkbox"
            checked={status?.enabled === true}
            onChange={(e) => onToggle(e.target.checked)}
          />{" "}
          Allow devices on my home network
        </label>
      </p>
      {status && (
        <p className="notice" data-testid="lan-traffic-note">
          {status.traffic_note}
        </p>
      )}
      {/* FEEL-LOADING-001: `class="error"` matched no rule in styles.css —
          the failure was literally invisible. The alert treatment, once. */}
      {lanError && <ErrorAlert message={lanError} />}
      {status?.enabled && (
        <>
          <p>
            Open one of these addresses from a device on the same network:{" "}
            {status.addresses.length > 0 ? (
              status.addresses.map((a) => <code key={a}>{a}</code>)
            ) : (
              <em>no local address was found on this computer</em>
            )}
          </p>
          <p>
            Pairing PIN: <code data-testid="lan-pin">{status.pin ?? "(request a new PIN)"}</code>
            {status.pin_expires_in_secs != null && (
              <span> — valid for {status.pin_expires_in_secs} more seconds</span>
            )}{" "}
            <button type="button" id="lan-rotate" onClick={onRotate}>
              New PIN
            </button>
          </p>
          <p className="meta">
            Paired devices: {status.paired_devices}. A PIN is tried once by one device, then it is
            spent; guessing is rate-limited (docs/22).
          </p>
        </>
      )}
      <fieldset>
        <legend>Pair this device with a PIN</legend>
        <p>
          <label htmlFor="lan-pair-pin">
            PIN from the main computer:{" "}
            <input
              id="lan-pair-pin"
              inputMode="numeric"
              pattern="[0-9]*"
              maxLength={6}
              value={pairPin}
              onChange={(e) => setPairPin(e.target.value)}
            />
          </label>{" "}
          <button
            type="button"
            id="lan-pair"
            onClick={onPair}
            disabled={pairing}
            aria-busy={pairing || undefined}
          >
            Pair
          </button>
        </p>
        {pairResult && <PairResult ok={pairResult.ok} text={pairResult.text} />}
      </fieldset>
    </div>
  );
}
