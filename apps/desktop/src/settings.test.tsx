// SETTINGS-001 + K-77 UI contract: the mic control mirrors the stored
// setting, Delete is a two-step confirmation (never fires from the first
// control), and Export reports the written path. K-77: the Speech card is
// the ONLY place for speech models — exactly one picker. K-90 deleted the
// TTS payloads: the card lists recognition models only, and no copy claims
// a capability this build lacks.
import { describe, expect, it } from "vitest";
import { renderToStaticMarkup } from "react-dom/server";
import { Settings, type SettingsProps } from "./settings";
import { settingsTestBase as base } from "./settings-test-fixture";
import { installedPacksDeclareSetting } from "./language";
import { packDeclaresInAppKanaKeyboard } from "./ime";

function render(over: Partial<SettingsProps> = {}): string {
  return renderToStaticMarkup(<Settings {...base} {...over} />);
}

describe("settings", () => {
  it("the microphone control reflects the stored value", () => {
    expect(render({ microphoneEnabled: true })).toMatch(/id="mic-enabled"[^>]*checked=""/);
    expect(render({ microphoneEnabled: false })).not.toMatch(/id="mic-enabled"[^>]*checked/);
    expect(render()).toContain("never blocks progress");
  });

  // ADR-0015 / docs/13: a platform runtime report is only evidence if it names
  // the version and commit of the build a human actually ran.
  it("states the exact build identity a runtime report has to quote", () => {
    const html = render();
    expect(html).toContain("About this build");
    expect(html).toContain("<strong>0.4.0-alpha.1</strong>");
    expect(html).toContain('data-build-commit="172d2a2"');
    // A dirty tree matches no published tag, so the copy has to say so.
    expect(
      render({ buildIdentity: { version: "0.4.0-alpha.1", commit: "172d2a2", dirty: true } }),
    ).toContain("modified working tree");
    // A failed read states no version rather than inventing one.
    expect(render({ buildIdentity: null })).toContain("Loading build information");
  });

  it("the microphone picker reflects the stored device and admits when names are unavailable", () => {
    // K-64: the picker shows the stored device as selected, offers "System
    // default" as a real choice, and never invents device names.
    const withDevice = render({
      microphoneDevice: "mic-headset",
      microphoneDevices: [{ deviceId: "mic-headset", label: "Headset Microphone" }],
    });
    const options = withDevice.match(/<option[^>]*>/g) ?? [];
    expect(options.some((t) => t.includes("selected") && t.includes('value="mic-headset"'))).toBe(
      true,
    );
    expect(withDevice).toContain("Headset Microphone");
    const onDefault = render({
      microphoneDevice: null,
      microphoneDevices: [{ deviceId: "mic-headset", label: "Headset Microphone" }],
    });
    const defaultOptions = onDefault.match(/<option[^>]*>/g) ?? [];
    expect(defaultOptions.some((t) => t.includes("selected") && t.includes('value=""'))).toBe(true);
    // No grant yet: honest copy instead of an empty picker.
    expect(render({ microphoneDevices: [] })).toContain("allow microphone access once");
    expect(render({ microphoneDevices: [{ deviceId: "a", label: "A" }] })).toContain(
      "instead of switching silently",
    );
    // K-64: the picker always offers a way to ask again — a webview that never
    // answered the first device query must not leave the setting stuck.
    expect(render()).toContain('id="mic-detect"');
  });

  it("the romaji control reflects the stored mode", () => {
    // React SSR emits `checked=""` before `value=` on checked radios.
    expect(render({ romajiMode: "off" })).toMatch(/checked="" value="off"/);
    expect(render({ romajiMode: "auto" })).toMatch(/checked="" value="auto"/);
    expect(render({ romajiMode: "always" })).toMatch(/checked="" value="always"/);
    expect(render({ romajiMode: "off" })).not.toMatch(/checked="" value="auto"/);
    // Issue #2: the in-app kana keyboard is a per-profile choice too.
    expect(render({ kanaKeyboard: "romaji-kana" })).toMatch(/checked="" value="romaji-kana"/);
    expect(render({ kanaKeyboard: "off" })).not.toMatch(/checked="" value="romaji-kana"/);
    // The scaffold policy's promise: never gates progression.
    expect(render()).toContain("never blocks progression");
  });

  // SETTINGS-PACK-CAPABILITY-001: the toggle's very existence is the active
  // pack's own declaration, read from its manifest `scripts:` — never a
  // language-code or locale check. The script lists below are the manifests'
  // own values: languages/ja-JP/manifest.yaml and languages/ru-RU/manifest.yaml.
  it("shows the kana keyboard card iff the active pack declares a script the keyboard can type", () => {
    const jaManifestScripts = [
      "ja.orth.hiragana",
      "ja.orth.katakana",
      "ja.orth.kanji",
      "ja.orth.latin",
    ];
    const ruManifestScripts = ["ru.orth.cyrillic"];

    // Kana pack: the card and its controls are there.
    const kana = render({
      packDeclaresKanaKeyboard: packDeclaresInAppKanaKeyboard(jaManifestScripts),
    });
    expect(kana).toContain("Kana keyboard (in-app)");
    expect(kana).toMatch(/name="kana-keyboard"/);

    // Non-kana pack: the control is absent entirely — not disabled, not hidden
    // behind a picker; there is nothing to interact with.
    const cyrillic = render({
      packDeclaresKanaKeyboard: packDeclaresInAppKanaKeyboard(ruManifestScripts),
    });
    expect(cyrillic).not.toContain("Kana keyboard (in-app)");
    expect(cyrillic).not.toMatch(/name="kana-keyboard"/);

    // A pack declaring no scripts grants nothing either.
    expect(render({ packDeclaresKanaKeyboard: packDeclaresInAppKanaKeyboard([]) })).not.toContain(
      "Kana keyboard (in-app)",
    );

    // Gating one card removes only that card; the rest of Settings is intact.
    expect(cyrillic).toContain("Profile data");
  });

  // SETTINGS-SCOPE-001 (red-first, owner phone dogfood complaint 06): the
  // romaji card rendered for a learner with zero Japanese packs. Section
  // visibility must be derived from installed-pack declarations — the two
  // props below arrive from `installedPacksDeclareSetting(installed, ...)`
  // and the serve capability report, never from a constant in this page.
  it("the romaji card exists only while an installed pack grants romanization-display", () => {
    // RU-only shape: the ru manifest grants nothing -> no card at all,
    // not a disabled or hidden one.
    const ruOnly = render({
      packDeclaresRomanizationDisplay: installedPacksDeclareSetting(
        [{ settings_capabilities: [] }],
        "romanization-display",
      ),
    });
    expect(ruOnly).not.toContain("Romaji (romanisation) display");
    expect(ruOnly).not.toMatch(/name="romaji-mode"/);
    // Settings stays alive: only the ungranted card is gone.
    expect(ruOnly).toContain("Microphone");
    expect(ruOnly).toContain("Profile data");

    // The ja-demo fixture's own declaration grants it -> the card appears.
    const jaInstalled = render({
      packDeclaresRomanizationDisplay: installedPacksDeclareSetting(
        [{ settings_capabilities: ["romanization-display"] }],
        "romanization-display",
      ),
    });
    expect(jaInstalled).toContain("Romaji (romanisation) display");
    expect(jaInstalled).toMatch(/name="romaji-mode"/);
  });

  it("detect-microphones is gray with the bridge's reason when names are unavailable", () => {
    const grayed = render({
      micDetectUnavailableReason:
        "Detect microphones is unavailable here: this context is not a secure context, so the browser reveals no microphone names. Recording from the system default still works.",
    });
    expect(grayed).toMatch(/id="mic-detect"[^>]*disabled=""/);
    expect(grayed).toContain("not a secure context");
    // No reason (desktop, or a secure context): the live button as before.
    expect(render()).toMatch(/id="mic-detect"/);
    expect(render()).not.toMatch(/id="mic-detect"[^>]*disabled=""/);
  });

  it("delete requires a second explicit confirmation before it can fire", () => {
    const disarmed = render({ deleteArmed: false });
    // Only the arming control exists; no confirm control to fire on.
    expect(disarmed).toContain("Delete profile data");
    expect(disarmed).not.toContain("Yes, delete");
    const armed = render({ deleteArmed: true });
    expect(armed).toContain("Yes, delete this profile and all its local data");
    expect(armed).toContain("Cancel");
  });

  it("offers leaving the profile without deleting anything, with a confirmation step", () => {
    // O-06 2026-10-10 (P1): switching must read as non-destructive and be
    // one accidental click away from nothing.
    const disarmed = render({ switchArmed: false });
    expect(disarmed).toContain("Switch profile…");
    expect(disarmed).not.toContain("Yes, switch profile");
    expect(disarmed).toContain("Switching deletes nothing");
    const armed = render({ switchArmed: true });
    expect(armed).toContain('aria-label="Switch profile confirmation"');
    expect(armed).toContain("Yes, switch profile");
  });

  it("export reports where the file went", () => {
    expect(render()).not.toContain("Export written to");
    const html = render({
      exportPath: "/home/x/.local/share/openlang/exports/prof-abc-2026-10-08T120000Z.json",
    });
    expect(html).toContain("Export written to:");
    expect(html).toContain("prof-abc-2026-10-08T120000Z.json");
    // Recordings stay out; the UI says so.
    expect(html).toContain("Recording metadata is not included");
  });

  it("makes no capability claim this build lacks", () => {
    const html = render({
      microphoneEnabled: true,
      speechModel: "org.openlanguage.speech.whisper-ggml-tiny",
    });
    // The runtime limit is stated, not glossed over — and Settings states it
    // as a limit on a dedicated status card, not as a build-wide claim
    // tangled into the model picker.
    expect(html).toContain("need a recognition runtime");
    expect(html).toContain("honest status, not a choice");
    expect(html).toContain("does not change that");
    // No "install a model in Settings to get feedback" promise.
    expect(html).not.toMatch(/install a speech model in Settings/i);
    expect(html).not.toMatch(/to get feedback/i);
    expect(html).not.toMatch(/fluent/i);
  });

  it("K-77: exactly one speech-model picker — the duplicate is gone", () => {
    const html = render();
    expect((html.match(/id="speech-model"/g) ?? []).length).toBe(1);
    // The old Languages → Speech picker was a fieldset of radios sharing
    // the name "speech-model"; a second picker is the duplication K-77
    // removes, and old copy pointing at that page must not survive.
    expect(html).not.toMatch(/name="speech-model"/);
    expect(html).not.toMatch(/<legend>Speech model<\/legend>/);
    expect(html).not.toMatch(/Languages\s*→\s*Speech/);
  });

  it("labels an unpublished model honestly instead of offering a button (D5)", () => {
    const html = render({
      speechModels: [
        {
          id: "org.openlanguage.speech.whisper-ggml-small",
          version: "1.0.0",
          license_code: "MIT",
          installed: false,
          installable: false,
          size_bytes: 592997257,
        },
      ],
    });
    expect(html).toContain("not published in this build");
    expect(html).not.toContain("Download");
  });

  it("the single Speech card states runtime availability honestly (D4/ADR-0019)", () => {
    // Before the status is read the card admits it, rather than promising
    // a runtime this build may not carry.
    expect(render()).toContain("status could not be read");
    const bundled = render({
      aligner: {
        available: true,
        source: "bundled",
        runtime_version: "1.9.4",
        requires_cpu: "x86-64-v3 (SSE4.2, F16C, FMA, BMI2, AVX, AVX2; no AVX-512)",
        reason: null,
      },
    });
    expect(bundled).toContain("whisper.cpp 1.9.4, bundled in this build");
    // The blanket absence claim must not survive a build that ships the
    // payload: it would tell the owner a runtime is missing when it is there.
    expect(bundled).not.toContain("this build does not include whisper.cpp");
    const cpu = render({
      aligner: {
        available: false,
        source: null,
        runtime_version: null,
        requires_cpu: "x86-64-v3 (SSE4.2, F16C, FMA, BMI2, AVX, AVX2; no AVX-512)",
        reason: "aligner-cpu-unsupported",
      },
    });
    expect(cpu).toContain("below the instruction set it was compiled for");
    expect(cpu).toContain("x86-64-v3");
    // A CPU-floor abstention is not an absence: the payload exists here.
    expect(cpu).not.toContain("does not include whisper.cpp");
    expect(cpu).toContain('data-aligner="no"');
  });

  it("I03: readiness is stated before the controls, with the alternative named", () => {
    // The finding was that a learner reached a control that could not work
    // before learning why. Readiness has to be readable above the picker.
    const html = render({
      microphoneEnabled: false,
      speechModel: "org.openlanguage.speech.whisper-ggml-tiny",
      speechModels: [
        {
          id: "org.openlanguage.speech.whisper-ggml-tiny",
          version: "1",
          license_code: "MIT",
          installed: false,
          installable: true,
          size_bytes: 86000000,
        },
      ],
    });
    expect(html.indexOf('data-testid="settings-speech-readiness"')).toBeLessThan(
      html.indexOf('id="speech-model"'),
    );
    expect(html).toContain(
      "Microphone: off — speaking activities abstain and nothing is recorded.",
    );
    expect(html).toContain(
      "is selected but not on this device yet — download it below, or speaking checks abstain.",
    );
    // UX-WIREID-SPEECH-MODEL-PROSE-001: the model is named by its mapped human
    // label, never the raw wire id. The id legitimately remains in the picker's
    // option value attributes (plumbing), so the absence check is scoped to the
    // status-line sentence form, not the whole document.
    expect(html).toContain(
      "Whisper Tiny — smallest, lightest is selected but not on this device yet",
    );
    expect(html).not.toContain(
      "org.openlanguage.speech.whisper-ggml-tiny is selected but not on this device yet",
    );
  });

  it("I03: a ready device is reported as ready", () => {
    const html = render({
      microphoneEnabled: true,
      speechModel: "org.openlanguage.speech.whisper-ggml-tiny",
      speechModels: [
        {
          id: "org.openlanguage.speech.whisper-ggml-tiny",
          version: "1",
          license_code: "MIT",
          installed: true,
          installable: true,
          size_bytes: 86000000,
        },
      ],
    });
    expect(html).toContain("Microphone: allowed.");
    // UX-WIREID-SPEECH-MODEL-PROSE-001: re-pinned from the superseded
    // raw-wire-id sentence to the mapped label + scoped raw-id-sentence
    // absence (the id stays in option value attributes - plumbing).
    expect(html).toContain("Whisper Tiny — smallest, lightest is already on this device.");
    expect(html).not.toContain(
      "org.openlanguage.speech.whisper-ggml-tiny is already on this device.",
    );
  });

  // FIX-UX-SPEECH-PICKER-OPTION-ID-001 (DEFECT-1 of the review of the lane above):
  // the GLOBAL Active speech model picker rendered the raw wire id AS the model's
  // name in its option TEXT while every sibling renders the mapped label. Option
  // TEXT is learner-visible prose; the id legitimately stays in the value
  // attributes (plumbing — settings-speech-catalog.test.tsx pins those), so every
  // assertion is scoped to the #speech-model select.
  it("names the active speech model in the picker by its mapped label, never the raw wire id", () => {
    const html = render();
    const raw = "org.openlanguage.speech.whisper-ggml-tiny";
    const picker = html.match(/<select id="speech-model"[^>]*>([\s\S]*?)<\/select>/);
    expect(picker, "the global #speech-model picker must be rendered").not.toBeNull();
    const body = picker![1] ?? "";
    const texts = [...body.matchAll(/<option\b[^>]*>([\s\S]*?)<\/option>/g)].map((t) => t[1] ?? "");
    const values = [...body.matchAll(/<option\b[^>]*value="([^"]+)"/g)].map((v) => v[1] ?? "");
    // Decision (notes contract): mapped label first, then the version/license
    // tokens riding after it in the download-row sibling's reading order, then
    // the installed suffix, unchanged.
    expect(texts).toContain("Whisper Tiny — smallest, lightest — v1.0.0, MIT (not downloaded)");
    expect(texts.some((t) => t.includes(raw))).toBe(false);
    // Plumbing unchanged: the id stays selectable through the value attribute.
    expect(values).toContain(raw);
  });

  it("the model list carries sizes, licenses, and the detected recommendation", () => {
    const html = render({
      speechModels: [
        {
          id: "org.openlanguage.speech.whisper-ggml-tiny",
          version: "1.0.0",
          license_code: "MIT",
          installed: false,
          installable: true,
          size_bytes: 77691713,
        },
        {
          id: "org.openlanguage.speech.whisper-ggml-base",
          version: "1.0.0",
          license_code: "MIT",
          installed: false,
          installable: true,
          size_bytes: 147951465,
        },
        {
          id: "org.openlanguage.speech.whisper-ggml-small",
          version: "1.0.0",
          license_code: "MIT",
          installed: true,
          installable: true,
          size_bytes: 592997257,
        },
      ],
      deviceTier: {
        cores: 8,
        total_ram_mb: 16000,
        tier: "typical",
        recommended_model: "org.openlanguage.speech.whisper-ggml-base",
      },
    });
    // Friendly labels with size and license; an installed model offers Remove.
    expect(html).toContain("Whisper Base");
    expect(html).toContain("Download ~141.1 MB");
    expect(html).toContain("Remove");
    // F-04 (run L1): the accessible name must carry WHICH model the
    // button acts on — a focused "Remove"/"Download" alone says nothing.
    expect(html).toContain('aria-label="Remove Whisper Small — largest download and memory"');
    expect(html).toContain(
      'aria-label="Download Whisper Base — larger download and memory, about 141.1 megabytes"',
    );
    // Honest framing: size does not change pronunciation accuracy; the
    // recommendation comes from the detected device tier (K-46), never a
    // static constant — and it lands on exactly one row.
    expect(html).toContain("the model sizes give the same result");
    expect(html).toContain("recommended for this device");
    expect(html).toContain("detected as the typical tier (8 cores, 16000 MB RAM)");
    expect((html.match(/recommended for this device/g) ?? []).length).toBe(1);
  });

  it("describes the speech models honestly: runtime-gated, never a false capability claim", () => {
    const html = render();
    // What the models actually feed, and the runtime they still need.
    expect(html).toContain("pronunciation alignment and");
    expect(html).toContain("dictation recognition");
    expect(html).toContain("need a recognition runtime");
    expect(html).toContain("Speech runtime:");
    // The old copy ("Choose a local speech model for pronunciation
    // feedback") implied selecting a model makes feedback work; that
    // claim may not return while the runtime is absent.
    expect(html).not.toMatch(/speech model for pronunciation feedback, or turn it off/i);
  });

  it("offers an output picker only when the runtime can actually route, and never an empty one", () => {
    // The base render (canRouteOutput=false) must not show a dead control.
    const blocked = render();
    expect(blocked).toContain('data-playback-route="system"');
    expect(blocked).toContain("cannot direct playback to a chosen device");
    expect(blocked).not.toContain('id="playback-device"');
    // A capable runtime with named outputs: the stored device is the
    // selected row, and System default stays reachable.
    const routed = render({
      canRouteOutput: true,
      playbackOutputs: [{ deviceId: "out-1", label: "Focusrite Line" }],
      playbackDevice: "out-1",
    });
    expect(routed).toContain('data-playback-route="picker"');
    expect(routed).toContain("Focusrite Line");
    expect(routed).toContain("System default");
    expect(routed).toMatch(/<option value="out-1"[^>]*selected|selected[^>]*value="out-1"/);
    // Capable but unnamed outputs: a sentence, not a dropdown of blanks.
    const empty = render({ canRouteOutput: true, playbackOutputs: [] });
    expect(empty).toContain("has not revealed any output names");
  });
  /// R05/R06 (DATA-002 reopen): the export copy names the saved words the
  /// bundle carries, and a restore is preview-first — the learner sees what
  /// the backup holds before anything is written, an unsupported backup gets
  /// no restore control, and the result states what the store holds after.
  it("names saved words in the export and shows a backup before restoring it", () => {
    expect(render()).toContain("saved words, and review schedule");

    // Nothing checked yet: no counts, no restore control.
    const idle = render({ restorePath: "/home/hunter/backup.json" });
    expect(idle).not.toContain("settings-restore-preview");
    expect(idle).not.toContain("Restore as a new profile");

    const backup = {
      format_version: 2,
      supported: true,
      source_profile_name: "Hunter",
      exported_at: "2026-10-14T09:00:00Z",
      events: 12,
      corrections: 1,
      goals: 3,
      mastery: 4,
      saved_words: 7,
      scheduled_items: 9,
      pack_installs: 2,
      selected_packs: 1,
      recordings: 0,
      warnings: [],
    };
    // Static markup splits interpolated text with comments; flatten it so the
    // sentence can be asserted as the learner reads it.
    const flat = (html: string) => html.replace(/<!--.*?-->/g, "");
    const checked = flat(
      render({ restorePath: "/home/hunter/backup.json", restorePreview: backup }),
    );
    expect(checked).toContain("Hunter");
    expect(checked).toContain("7 saved words");
    expect(checked).toContain("12 recorded attempts");
    expect(checked).toContain("9 scheduled reviews");
    expect(checked).toContain("2 language packs");
    expect(checked).toContain("Restore as a new profile");
    expect(checked).not.toContain("settings-restore-result");

    // A backup this build cannot read is explained, never offered.
    const future = flat(
      render({
        restorePath: "/home/hunter/future.json",
        restorePreview: {
          ...backup,
          supported: false,
          format_version: 999,
          warnings: [
            "this backup uses data format version 999, which this version of the app cannot read",
          ],
        },
      }),
    );
    expect(future).not.toContain("Restore as a new profile");
    expect(future).toContain("format version 999");
    expect(future).toContain("settings-restore-warnings");

    // After a restore the panel reports the restored state.
    const done = flat(
      render({
        restoreOutcome: {
          profile_id: "prof-restored",
          display_name: "Hunter",
          events: 12,
          goals: 3,
          saved_words: 7,
          scheduled_items: 9,
          warnings: [],
        },
      }),
    );
    expect(done).toContain("Restored as Hunter");
    expect(done).toContain("On this device now: 7 saved words, 12 recorded attempts");
    expect(done).toContain("always creates a new profile");
  });
  it("keeps count grammar honest at exactly one item", () => {
    // Sweep finding 24 (2026-10-26): the restore copy hard-wrote plural
    // nouns, so a single pack read "1 language packs" to the learner.
    // Both the preview and the result sentence must agree with the count.
    const flat = (html: string) => html.replace(/<!--.*?-->/g, "");
    const checked = flat(
      render({
        restorePath: "/home/hunter/one.json",
        restorePreview: {
          format_version: 2,
          supported: true,
          source_profile_name: "Solo",
          exported_at: "2026-10-26T09:00:00Z",
          events: 1,
          corrections: 0,
          goals: 1,
          mastery: 0,
          saved_words: 1,
          scheduled_items: 1,
          pack_installs: 1,
          selected_packs: 1,
          recordings: 0,
          warnings: [],
        },
      }),
    );
    expect(checked).not.toContain("1 language packs");
    expect(checked).not.toContain("1 saved words");
    expect(checked).not.toContain("1 recorded attempts");
    expect(checked).not.toContain("1 scheduled reviews");
    expect(checked).toContain("1 language pack");
    const done = flat(
      render({
        restoreOutcome: {
          profile_id: "prof-one",
          display_name: "Solo",
          events: 1,
          goals: 1,
          saved_words: 1,
          scheduled_items: 1,
          warnings: [],
        },
      }),
    );
    expect(done).toContain(
      "On this device now: 1 saved word, 1 recorded attempt, 1 goal, and 1 scheduled review.",
    );
  });

  // SETTINGS-TEXT-COLLAPSE-001: every Settings prose block collapses to a
  // faithful one-line summary behind a native <details>/<summary> disclosure
  // (screen-reader semantics come from the elements themselves), and the full
  // prose — mirrored in docs/18 "Settings prose" — stays in the DOM inside the
  // expander. Collapsing hides length; it never cuts information.
  it("collapses each prose block into a native details/summary expander with the full text inside", () => {
    const html = render();
    // One native disclosure per prose block, and every disclosure carries a
    // summary — no JS toggle, no ARIA re-invention.
    const disclosures = html.match(/<details class="prose-note">/g) ?? [];
    // G4-EXPLAIN-001 adds the AI-explanations privacy block as a 13th block.
    expect(disclosures.length).toBe(13);
    expect((html.match(/<summary>/g) ?? []).length).toBe(disclosures.length);
    // Collapsed by default: the expander starts closed, the learner opts in.
    expect(html).not.toMatch(/<details[^>]*\sopen/);
    // Every disclosure's summary is a single line of text — a lead-in, not a
    // paragraph: one sentence, no second sentence to hide the fold behind.
    const summaries = [...html.matchAll(/<summary>([\s\S]*?)<\/summary>/g)].map((m) =>
      (m[1] ?? "").trim(),
    );
    for (const s of summaries) {
      expect(s.length).toBeLessThan(140);
      expect(s.endsWith(".")).toBe(true);
      expect(`${s}. `).not.toMatch(/\.\s+\S.*\./s);
    }
    // Faithful summaries render as the summary of their own block.
    expect(html).toContain(
      "<summary>The setting is enforced: while it is off, the app never asks the system for microphone access.</summary>",
    );
    expect(html).toContain(
      "<summary>Switching deletes nothing: each profile keeps its own data and waits for you in the picker.</summary>",
    );
    // The full text of every block is still in the DOM inside the expander,
    // with the journey-test hooks preserved on the full-text nodes.
    expect(html).toContain("Speaking activities abstain; reading, writing, listening");
    expect(html).toContain("each profile keeps its own progress, saved words, and settings");
    expect(html).toContain('data-testid="settings-switch-note"');
    expect(html).toContain('data-testid="settings-delete-note"');
    expect(html).toContain('data-playback-route="system"');
    // The conditional restore note collapses too, hooks and all.
    const done = render({
      restoreOutcome: {
        profile_id: "prof-x",
        display_name: "Hunter",
        events: 1,
        goals: 1,
        saved_words: 1,
        scheduled_items: 1,
        warnings: [],
      },
    });
    // +1 from the AI-explanations block (G4-EXPLAIN-001).
    expect((done.match(/<details class="prose-note">/g) ?? []).length).toBe(14);
    expect(done).toContain('data-testid="settings-restore-note"');
    // The build identity itself never folds — only the instruction around it.
    expect(done.indexOf('data-build-commit="172d2a2"')).toBeLessThan(
      done.indexOf("<summary>When you report a platform problem"),
    );
  });
});

// LAN-TOGGLE-PIN-001: the local-network access card exists only in serve
// mode, carries the honest unencrypted-LAN label, and offers both the
// operator toggle and the device-side PIN entry.
describe("local network access card (LAN-TOGGLE-PIN-001)", () => {
  function withServeMode<T>(on: boolean, body: () => T): T {
    // The settings tests run in the node environment: install the minimal
    // window surface `inLtsServeMode` reads (same shape as ipc.test.ts).
    const g = globalThis as unknown as {
      window?: (Window & { __LTS_SERVE?: boolean }) | undefined;
    };
    const original = g.window;
    if (original === undefined) g.window = {} as Window & { __LTS_SERVE?: boolean };
    const w = g.window as Window & { __LTS_SERVE?: boolean };
    const had = w.__LTS_SERVE;
    w.__LTS_SERVE = on ? true : had;
    try {
      return body();
    } finally {
      w.__LTS_SERVE = had;
      if (original === undefined) delete g.window;
    }
  }

  it("is absent outside serve mode — the desktop shell runs no HTTP server", () => {
    const html = withServeMode(false, () => render());
    expect(html).not.toContain("Allow devices on my home network");
    expect(html).not.toContain("Local network access");
  });

  it("appears in serve mode with the honest label and a pairing entry", () => {
    const html = withServeMode(true, () => render());
    expect(html).toContain("Local network access");
    expect(html).toContain("Allow devices on my home network");
    expect(html).toContain('id="lan-enabled"');
    expect(html).toContain('id="lan-pair"');
    expect(html).toContain('id="lan-pair-pin"');
    expect(html).toContain("Pair this device with a PIN");
    // The card's status read is async; the static render shows the
    // skeleton plus a real error path, never an invented "off" state.
    expect(html).toContain("lan-access-card");
  });
});

// SERVE-BANNER-001: the serve-mode capability lines that used to sit as a
// five-line notice block above every screen (including the Today fold-0)
// belong in the About this build card, where the build identity already
// lives. Market rule: meta never occupies the learner's first screen.
describe("serve-mode capability notes live in About (SERVE-BANNER-001)", () => {
  const NOTES = [
    "Browser mode: install progress streams live, the same stages the desktop shows.",
    "needs a secure context (https or localhost); over a plain tailnet http URL the browser blocks mic capture, so scoring features are labeled unavailable",
    "Privacy settings: unchanged — serve mode never rewrites stored mic/privacy settings, it only labels what the browser can do",
  ];
  it("renders every capability note inside the About this build card", () => {
    const html = render({ serveNotice: NOTES });
    expect(html).toContain('data-testid="serve-notice"');
    const card = html.slice(html.indexOf('id="settings-build"'));
    for (const line of NOTES) expect(card).toContain(line);
  });
  it("renders no serve-notice block when there is nothing to say", () => {
    expect(render()).not.toContain('data-testid="serve-notice"');
    expect(render({ serveNotice: null })).not.toContain('data-testid="serve-notice"');
    expect(render({ serveNotice: [] })).not.toContain('data-testid="serve-notice"');
  });
});
