/**
 * Language-pack management (the "Language packs" section of Settings,
 * K-77): the language being learned (a pack) is separate from the app's
 * own display language, which stays fixed. Installed packs work fully
 * offline; the community catalog points at versioned GitHub releases and
 * always labels packs as community content. All speech UI — model picker
 * and runtime availability — lives in the single Settings → Speech card;
 * nothing here duplicates it.
 */
import { PackText } from "@openlang/ui";
import { progressLine, type EngineProgress } from "./progress";

import { grammarLabelsEnabled, type DisplaySettingsView } from "./stress";
import { ErrorAlert } from "./feedback";

export interface InstalledPack {
  pack_id: string;
  version: string;
  display_name: string;
  locale: string;
  trust_state: string;
  /** `capabilities.rtl` from the pack manifest (ADR-0029). */
  rtl: boolean;
  /** The script ids the pack's own manifest declares (`scripts:`), read off
   * the installed pack by the host. Feature gates — e.g. whether the in-app
   * keyboard setting exists (SETTINGS-PACK-CAPABILITY-001) — read these,
   * never `locale`. An absent manifest yields the empty list. */
  scripts: string[];
  /** IN-APP-IME-001 phase 2: the input-method ids the pack's manifest
   * declares TRUE under `capabilities.input_methods` (sorted). The
   * tri-state contract mirrors the Rust reader: `input_methods_declared`
   * false means the manifest carried no map — the pack declared nothing
   * and current behavior stands; true means the map is the explicit
   * allowlist and only the named ids are on. Interpretation of ids stays
   * in the renderer. */
  input_methods: string[];
  input_methods_declared: boolean;
  /** SETTINGS-SCOPE-001: the settings-capability ids the pack's own manifest
   * declares under `settings_capabilities:` (e.g. `romanization-display`).
   * Settings sections gate on the union across INSTALLED packs — a language
   * that is not installed contributes no controls, and no gate on this path
   * ever reads `locale`. An absent manifest yields the empty list. */
  settings_capabilities: string[];
}

export interface CatalogEntry {
  pack_id: string;
  version: string;
  display_name: string;
  locale: string;
  author: string;
  license: string;
  review_status: string;
  min_sdk_version: string;
  size_bytes: number;
  installed_version: string | null;
}

/// D4 (ADR-0019): the constrained-alignment runtime this build carries, as the
/// engine reports it. `source` is `"bundled"` (release sidecar payload) or
/// `"bench"` (development vendor tree); `reason` is the abstention token the
/// panel turns into copy, never a linguistic judgement.
export interface AlignerStatus {
  available: boolean;
  source: string | null;
  runtime_version: string | null;
  requires_cpu: string | null;
  reason: string | null;
}

export interface SpeechModel {
  id: string;
  version: string;
  license_code: string;
  installed: boolean;
  installable: boolean;
  size_bytes: number;
}

/// K-43: the pack's own content claims, read from its installed files.
/// Display-only; `trust_state` passes through from the install gate and
/// is never promoted by these numbers.
export interface PackClaims {
  pack_id: string;
  version: string;
  trust_state: string;
  counts: {
    units: number;
    goals: number;
    assessments: number;
    lexicon: number;
    sentences: number;
    grammar: number;
    orthography: number;
    kanji: number;
    phonological_contrasts: number;
    stories: number;
  };
  postures: { kind: string; posture: string; count: number }[];
  provenance: {
    id: string;
    title: string;
    url: string;
    license: string;
    access: string;
    /// URL of the licence text for the SPDX `license` (e.g. the EDRDG
    /// licence page), and the source's own preferred attribution line —
    /// the panel falls back to `title` and never synthesises one. The
    /// backend sends "" when a field is absent; "" renders as nothing.
    license_text_url?: string;
    attribution_text?: string;
    /// Verbatim notes on how the data was obtained — the pinned
    /// release/commit of the consumed bytes lives here; rendered as-is,
    /// never parsed or reformatted.
    access_notes?: string;
    retrieved?: string;
    /// sha256 of the consumed file: audit-trail evidence, kept in a
    /// data attribute, not learner-facing prose.
    content_hash?: string;
    attribution_required?: boolean;
    redistribution_allowed?: boolean;
    use_notes?: string;
  }[];
}
/// INSTALL-UX-001: what a finished catalog install can prove. Every field
/// is measured by the engine this run — the digest is the one that was
/// verified against the fetched bytes, and `capabilities` are the keys the
/// installed pack's own manifest declares true (never an invented list).
export interface InstallReceipt {
  pack_id: string;
  version: string;
  source_url: string;
  source_host: string;
  sha256: string;
  size_bytes: number;
  capabilities: string[];
}

/// How the last catalog install attempt ended, when it did not succeed.
/// `message` is the engine's own failure reason, not a styled-over it.
export interface InstallOutcome {
  kind: "cancelled" | "failed";
  pack_id: string;
  message: string;
}

export interface LanguagePanelProps {
  installed: InstalledPack[];
  activeIds: string[];
  catalog: CatalogEntry[];
  catalogStatus: string;
  error: string | null;
  onSwitch(packId: string): void;
  onInstallCatalog(packId: string): void;
  onImport(dataB64: string): void;
  /// K-41: stress-mark visibility (display setting; null until loaded).
  display: DisplaySettingsView | null;
  onSelectStressMode(mode: "auto" | "on" | "off"): void;
  /// GRAMMAR-LABELS-001: global show/hide for the compact interlinear
  /// grammar labels in graded reading (display setting; on by default).
  onToggleGrammarLabels(on: boolean): void;
  /// K-43: per-pack content claims (null until loaded).
  claims: PackClaims[] | null;
  /// K-62: the stage a long install reported, or null when nothing is running.
  progress?: EngineProgress | null;
  /// The engine can act on a cancel during fetch, verify and unpacking: the
  /// unpack is consulted once per archive entry and the pack store is only
  /// touched after the whole archive has passed its checks, so the cancel
  /// control appears exactly while the engine can honor it.
  onCancelInstall?(): void;
  /// The last install attempt that did not succeed, or null.
  outcome?: InstallOutcome | null;
  /// The receipt from the most recent successful catalog install, or null.
  receipt?: InstallReceipt | null;
}

const CANCELLABLE_STAGES = ["fetch", "verify", "install"];

/// UX-WIREID-PACK-BANNERS-001: a pack's human display name, resolved from the
/// installed packs first and the catalog second; null when neither list knows
/// the id. The raw wire id (an inverted-domain string like
/// `org.openlanguage.ru-ru.reference`) is a machine identifier — it must never
/// stand in for the pack's name in learner-facing prose or the a11y tree,
/// because a learner has no idea what it means. Callers fall back to plain
/// copy on null.
export function packDisplayName(
  packId: string,
  installed: { pack_id: string; display_name: string }[],
  catalog: { pack_id: string; display_name: string }[],
): string | null {
  return (
    installed.find((i) => i.pack_id === packId)?.display_name ??
    catalog.find((c) => c.pack_id === packId)?.display_name ??
    null
  );
}

/// Plain-language names for the manifest `capabilities` keys
/// (`schemas/language-pack-manifest.schema.json`). An unknown key still
/// renders verbatim — the receipt must not silently drop what a pack declares.
const CAPABILITY_LABELS: Record<string, string> = {
  listening: "listening",
  speaking: "speaking",
  reading: "reading",
  writing: "writing",
  pronunciation_assessment: "pronunciation feedback",
  prosody_assessment: "prosody feedback",
  handwriting: "handwriting",
  rtl: "right-to-left text",
};

const STATUS_LABELS: Record<string, string> = {
  live: "Community catalog is live.",
  cached: "Showing the last saved community catalog.",
  "no-catalog-url":
    "Community packs are coming soon — this build has no catalog configured yet. Meanwhile you can import a pack file you received from someone below.",
  "offline-no-cache": "Offline, and no catalog has been fetched on this device yet.",
};

export const ROMANIZATION_DISPLAY_SETTING = "romanization-display";

/**
 * SETTINGS-SCOPE-001 (owner design call, general): a gated Settings section
 * renders iff at least one INSTALLED pack declares the capability id on its
 * own manifest (`settings_capabilities:`). This is the whole rule — the union
 * across installed packs, never a per-language constant, never `locale`.
 * A learner with only packs that declare nothing sees no such section;
 * installing a pack that names the capability makes the section appear
 * without any app change.
 */
export function installedPacksDeclareSetting(
  installed: { settings_capabilities: string[] }[],
  capabilityId: string,
): boolean {
  return installed.some((pack) => pack.settings_capabilities.includes(capabilityId));
}

/// Owner 2026-10-07: per-item draft badges are retired; every pack is
/// stated AI-generated, once, at pack level. Derived from the pack's
/// own review-posture tallies so the statement stays truthful if items
/// later carry `validated`/`verified` records — and it never claims a
/// review those records do not show.
export function packPosture(postures: { posture: string; count: number }[]): string {
  const REVIEWED = new Set(["validated", "verified"]);
  let reviewed = 0;
  let total = 0;
  for (const r of postures) {
    total += r.count;
    if (REVIEWED.has(r.posture)) reviewed += r.count;
  }
  if (total === 0 || reviewed === 0) return "AI-generated content · not human-reviewed";
  if (reviewed < total) return "AI-generated content · not fully human-reviewed";
  return "AI-generated content · every item carries a review record";
}

/// Relabel the posture words in the claim tallies: `draft` is now the
/// pack's honest self-description, `review-needed` its queue state.
const POSTURE_LABELS: Record<string, string> = {
  draft: "AI-generated, unreviewed",
  "review-needed": "awaiting review",
};

// K-46: the recommended speech model is detected at runtime from this
// device (PERF-001 tiers in docs/performance/BUDGETS.yaml), never a
// static constant. The shipped pronunciation feature scores the same
// on every whisper size (ADR-0011), so the recommendation is the
// largest model this device can comfortably run — and honest copy
// says why. `recommended_speech_model` (native) measures cores and
// RAM; null means detection failed and nothing is recommended.
export interface DeviceTier {
  cores: number;
  total_ram_mb: number;
  tier: "low" | "typical" | "high";
  recommended_model: string | null;
}

export function megabytes(bytes: number): string {
  return (bytes / (1024 * 1024)).toFixed(1);
}

/** Read a pack archive as base64 for `import_pack`; shared by Settings and
 * the wizard, so both paths hand the command the same bytes. */
export async function readFileB64(file: File): Promise<string> {
  const buf = await file.arrayBuffer();
  let bin = "";
  const bytes = new Uint8Array(buf);
  for (let i = 0; i < bytes.length; i++) bin += String.fromCharCode(bytes[i]!);
  return btoa(bin);
}

export function LanguagePanel(p: LanguagePanelProps) {
  const outcome = p.outcome ?? null;
  const receipt = p.receipt ?? null;
  // UX-WIREID-PACK-BANNERS-001: name these one-shot surfaces by the pack's
  // human display name; null (unknown id) falls back to plain copy, never
  // the raw wire id.
  const outcomeName = outcome ? packDisplayName(outcome.pack_id, p.installed, p.catalog) : null;
  const receiptName = receipt ? packDisplayName(receipt.pack_id, p.installed, p.catalog) : null;
  return (
    <section aria-label="Language packs">
      <h1>Language packs</h1>
      <p>
        <small>
          This page changes the language you are <em>learning</em>. The app&apos;s own interface
          language is separate and unchanged. Installed packs work offline.
        </small>
      </p>
      {p.error && <ErrorAlert message={p.error} />}
      {p.progress && (
        // K-62: the learner watches the operation instead of wondering whether
        // the button did anything. Only a stage the engine entered is named,
        // and the percentage only when the engine measured one.
        <p role="status" aria-live="polite" className="notice">
          {progressLine(p.progress)}
        </p>
      )}
      {p.progress &&
        p.progress.operation === "install-pack" &&
        CANCELLABLE_STAGES.includes(p.progress.stage) && (
          // The engine can still stop this install, so the learner may ask it
          // to: a cancel mid-transfer stops at the next byte boundary, and a
          // cancel during unpacking leaves no version installed.
          <button type="button" className="btn btn--quiet" onClick={() => p.onCancelInstall?.()}>
            Cancel install
          </button>
        )}
      {outcome && (
        <div
          role={outcome.kind === "failed" ? "alert" : "status"}
          aria-live="polite"
          className={outcome.kind === "failed" ? "alert" : "notice"}
        >
          <p>
            {outcome.kind === "cancelled"
              ? // Honest about what a retry costs: the bytes already
                // downloaded stay on disk, so installing again continues the
                // transfer instead of starting it over. The pack is named by
                // its human display name (UX-WIREID-PACK-BANNERS-001); an id
                // neither list knows gets plain copy.
                outcomeName
                ? `Install of ${outcomeName} was cancelled. Nothing was installed, and installing again continues the download where it stopped.`
                : "The install was cancelled. Nothing was installed, and installing again continues the download where it stopped."
              : outcomeName
                ? `Installing ${outcomeName} failed: ${outcome.message}`
                : `Installing the pack failed: ${outcome.message}`}
          </p>
          <button
            type="button"
            className="btn btn--primary"
            onClick={() => outcome && p.onInstallCatalog(outcome.pack_id)}
          >
            {outcome.kind === "cancelled" ? "Install again" : "Try again"}
          </button>
        </div>
      )}
      {receipt && (
        // A receipt, not a celebration: what was installed, from where, the
        // digest that was verified, how many bytes arrived, and only what
        // the pack's own manifest says it covers.
        <section aria-label="Install receipt" className="receipt">
          <p role="status">
            {receiptName ? (
              <>
                Installed <strong>{receiptName}</strong> v{receipt.version} — this is what was
                verified.
              </>
            ) : (
              // An id neither list knows gets plain copy (UX-WIREID-PACK-BANNERS-001).
              <>Installed v{receipt.version} — this is what was verified.</>
            )}
          </p>
          <ul className="meta-list">
            <li>downloaded from: {receipt.source_host}</li>
            <li>catalog entry: {receipt.source_url}</li>
            <li>verified SHA-256: {receipt.sha256}</li>
            <li>size downloaded: {megabytes(receipt.size_bytes)} MB</li>
            <li>
              capabilities declared by the pack:{" "}
              {receipt.capabilities.length > 0
                ? receipt.capabilities.map((c) => CAPABILITY_LABELS[c] ?? c).join(", ")
                : "the pack declares no capabilities"}
            </li>
          </ul>
        </section>
      )}

      <h2>Installed packs</h2>
      {p.installed.length === 0 ? (
        <p className="empty">No packs installed yet.</p>
      ) : (
        <ul className="pack-list">
          {p.installed.map((i) => {
            const claims = p.claims?.find((x) => x.pack_id === i.pack_id);
            return (
              <li key={i.pack_id} data-active={p.activeIds.includes(i.pack_id) ? "yes" : "no"}>
                <PackText rtl={i.rtl} locale={i.locale} tag="span">
                  {i.display_name}
                </PackText>{" "}
                ({i.locale}) — v{i.version}, {i.trust_state}
                {p.activeIds.includes(i.pack_id) ? (
                  <span className="badge badge--active">Learning this language</span>
                ) : (
                  <button
                    type="button"
                    className="btn btn--quiet"
                    onClick={() => p.onSwitch(i.pack_id)}
                  >
                    Learn this
                  </button>
                )}
                {claims ? (
                  <p className="meta pack-posture">{packPosture(claims.postures)}</p>
                ) : null}
              </li>
            );
          })}
        </ul>
      )}

      {p.claims?.map((c) => {
        // UX-WIREID-PACK-BANNERS-001: the landmark's a11y name is the human
        // display name; the raw wire id never enters the accessibility tree.
        const claimsName = packDisplayName(c.pack_id, p.installed, p.catalog);
        return (
          <div
            key={c.pack_id}
            className="claims"
            aria-label={
              claimsName ? `Content claims for ${claimsName}` : "Content claims for this pack"
            }
          >
            <h3>What this pack claims ({c.version})</h3>
            {/* SETTINGS-COLLAPSE-001: the counts are this block's scannable
              payload, so they stay on the surface; the posture caveat, the
              review tally, and the sources/licenses prose fold behind the
              Settings page's existing native <details class="prose-note">
              disclosures, default-closed. Folding hides length, never
              information: each block's full prose stays verbatim in the DOM
              inside its expander (docs/18 mirror unaffected). */}
            <ul className="meta-list">
              <li>{c.counts.units} curriculum units</li>
              <li>{c.counts.goals} communicative goals</li>
              <li>{c.counts.assessments} assessment definitions</li>
              <li>{c.counts.lexicon} lexicon entries</li>
              <li>{c.counts.sentences} example sentences</li>
              <li>{c.counts.grammar} grammar concepts</li>
              <li>{c.counts.orthography} writing-system symbols</li>
              {/* COPY-POLISH-001: a known-zero kanji count is noise on packs
                that have no writing system of that kind (RU shows "0 kanji
                entries"). Only a KNOWN zero hides the row — an unknown
                count (null/undefined) still renders, so a failed probe can
                never silently delete a stat. */}
              {c.counts.kanji !== 0 && <li>{c.counts.kanji} kanji entries</li>}
              <li>{c.counts.phonological_contrasts} sound contrasts</li>
              <li>{c.counts.stories} reading stories</li>
            </ul>
            <details className="prose-note">
              <summary>
                The pack states these counts itself — they never change what the app does with the
                pack.
              </summary>
              <p>
                <small>
                  These numbers are read from the pack&apos;s own files — they are the pack&apos;s
                  claims, not our verification.{" "}
                  {`What the app does with the pack stays “${c.trust_state}” regardless of these counts.`}
                </small>
              </p>
            </details>
            {c.postures.length > 0 && (
              <details className="prose-note">
                <summary>How reviewed the pack says its own content is.</summary>
                <ul className="meta-list">
                  {c.postures.map((r) => (
                    <li key={`${r.kind}:${r.posture}`} className="posture-row">
                      {/* COPY-POLISH-001: label + value layout, never run-on
                        "kind: count" prose. */}
                      <span className="posture-label">{r.kind}</span>
                      <span className="posture-value">
                        {`${r.count} ${POSTURE_LABELS[r.posture] ?? r.posture}`}
                      </span>
                    </li>
                  ))}
                </ul>
              </details>
            )}
            <details className="prose-note">
              <summary>Stated sources and licenses, as the pack reports them.</summary>
              {c.provenance.length === 0 ? (
                <p className="empty">
                  This pack declares no sources — its shipped content carries no attribution.
                </p>
              ) : (
                <ul className="meta-list">
                  {c.provenance.map((s) => (
                    <li key={s.id} data-content-hash={s.content_hash || undefined}>
                      {s.attribution_text || s.title}
                      {s.license && !s.license_text_url ? ` — ${s.license}` : ""}
                      {s.license_text_url ? (
                        <>
                          {" — "}
                          <a href={s.license_text_url}>
                            {s.license ? `${s.license} license text` : "license text"}
                          </a>
                        </>
                      ) : s.url ? (
                        <>
                          {" — "}
                          <a href={s.url}>source</a>
                        </>
                      ) : null}
                      {s.access ? ` (${s.access})` : ""}
                      {s.access_notes ? <span className="meta"> · {s.access_notes}</span> : null}
                      {s.retrieved ? <span className="meta"> retrieved {s.retrieved}</span> : null}
                    </li>
                  ))}
                </ul>
              )}
              <p className="meta">
                The complete pack-level notice list ships in{" "}
                <code>third-party/notices/NOTICE.md</code>.
              </p>
            </details>
          </div>
        );
      })}

      <h2>Display settings</h2>
      <div role="group" aria-label="Stress-mark visibility">
        <p>
          <small>
            Some packs mark stressed vowels (e.g. сего́дня). Highlight them in readings and hints.
            {p.display && !p.display.pack_has_stress
              ? " The current pack's data carries no stress marks, so nothing changes until it does."
              : ""}
          </small>
        </p>
        {(["auto", "on", "off"] as const).map((m) => (
          <button
            key={m}
            type="button"
            className="btn btn--quiet"
            aria-pressed={(p.display?.stress_mode ?? "auto") === m}
            onClick={() => p.onSelectStressMode(m)}
          >
            {m === "auto" ? "Automatic" : m === "on" ? "Always highlight" : "Off"}
          </button>
        ))}
      </div>

      {/* GRAMMAR-LABELS-001: one global toggle for the compact grammar
          labels under words in graded reading — on by default, display-only
          like every other control in this section. */}
      <div role="group" aria-label="Grammar labels">
        <p>
          <small>
            Show compact grammar labels (case and number under nouns, aspect and tense under verbs)
            under words in graded reading. Only packs that ship label data show them; words without
            a label stay clean.
          </small>
        </p>
        <button
          type="button"
          className="btn btn--quiet"
          aria-pressed={grammarLabelsEnabled(p.display)}
          onClick={() => p.onToggleGrammarLabels(!grammarLabelsEnabled(p.display))}
        >
          {grammarLabelsEnabled(p.display) ? "Shown" : "Hidden"}
        </button>
      </div>

      <h2>Community catalog</h2>
      <p>{STATUS_LABELS[p.catalogStatus] ?? p.catalogStatus}</p>
      <p>
        <small>
          Community packs are made by their authors, not reviewed by us. They are declarative
          content only — they never run code. Every install is checksum-verified and validated.
        </small>
      </p>
      {p.catalog.length > 0 && (
        <ul className="pack-list">
          {p.catalog.map((c) => (
            <li key={c.pack_id}>
              <strong>{c.display_name}</strong> ({c.locale}) — community content by {c.author}
              <ul className="meta-list">
                <li>version {c.version}</li>
                <li>license: {c.license}</li>
                <li>size: {megabytes(c.size_bytes)} MB</li>
                <li>needs app SDK {c.min_sdk_version}</li>
                <li>
                  review status (author&apos;s claim):{" "}
                  {c.review_status === "reviewed" ? "author claims reviewed" : "unreviewed"}
                </li>
              </ul>
              {c.installed_version === c.version ? (
                <span className="badge">installed (v{c.installed_version})</span>
              ) : (
                <button
                  type="button"
                  className="btn btn--primary"
                  onClick={() => p.onInstallCatalog(c.pack_id)}
                >
                  {c.installed_version ? `Update to v${c.version}` : `Install v${c.version}`}
                </button>
              )}
            </li>
          ))}
        </ul>
      )}

      <h2>Import a pack file</h2>
      <p>
        <small>
          Choose a <code>.lpk</code> pack archive from this device. It goes through the same
          validation as catalog installs.
        </small>
      </p>
      <input
        type="file"
        accept=".lpk"
        aria-label="Import pack file"
        onChange={(e) => {
          const f = e.target.files?.[0];
          if (f) void readFileB64(f).then(p.onImport);
        }}
      />
    </section>
  );
}
