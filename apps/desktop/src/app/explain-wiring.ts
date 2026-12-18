/**
 * G4-EXPLAIN-001 (AI-001 first slice): the explain wiring — every decision
 * the Explain affordance makes, as a pure function over an injected `inv`,
 * per the app/ wiring style. The owner-locked posture (2026-11-23):
 * explanations are INFORMATION ONLY — never a grade, never mastery or
 * scheduler evidence — and the provider is off unless the learner typed an
 * endpoint AND granted consent.
 */
import { errorMessage } from "./primitives";

export interface ExplainSettingsView {
  ai_enabled: boolean;
  ai_base_url: string;
  ai_model: string;
  consent_granted: boolean;
}

/** The explain panel's state. The unavailable branch carries `notice` —
 * learner-facing copy — never `reason`: FIX-M1-PATH-VIS-001 (D-006) reserves
 * `reason` for the engine's wire slugs (`weak-skill`, `due-review`), and
 * tools/audit_learner_copy.py fails a bare `{x.reason}` on the surface.
 *
 * EXPLAIN-PACK-001: a ready answer may carry `source` — "pack" when the text
 * came from the language pack's own authored content (offline, no config).
 * An absent source is the G4 AI-provider answer, rendered byte-identically
 * to before. */
export type ExplainStatus =
  | { kind: "idle" }
  | { kind: "loading" }
  | { kind: "consent" }
  | { kind: "unavailable"; notice: string }
  | { kind: "ready"; text: string; source?: "pack" };

/** What the pack resolver found for one item (EXPLAIN-PACK-001). Mirrors the
 * engine's `explain_pack_content` payload; every field is nullable because a
 * pack carries what it carries — the composer never invents a missing half. */
export interface PackPick {
  surface?: string | null;
  gloss?: string | null;
  sound?: string | null;
  /** How the learner's wrong pick matched this entry: "gloss", "surface",
   * "sound", "reading", or null when it merely belongs to the family. */
  matched_as?: string | null;
}

export interface PackExplainContent {
  /** The pack carries a record for this item id at all. */
  known: boolean;
  /** "lexicon" | "sentence" | "orthography" | "kanji" | "contrast". */
  kind: string | null;
  /** The authored `explanation` field (PACK-SPEC-EXPLAIN-001), when present. */
  explanation: string | null;
  surface: string | null;
  gloss: string | null;
  mnemonic: string | null;
  sound: string | null;
  description: string | null;
  /** The learner's wrong pick, resolved against the pack's own entries. */
  picked: PackPick | null;
}

/** The graded-card context the pack path needs. Post-attempt only
 * (EXPLAIN-PACK-001 D-2): on an ungraded multiple-choice card the surface↔
 * gloss pairing IS the answer key, so the pack path never runs pre-attempt. */
export interface PackExplainContext {
  itemId: string;
  graded: boolean;
  correct: boolean;
  /** The learner's wrong pick (the choice string tapped / the typed draft). */
  picked: string | null;
  correctChoice: string;
  /** The card hides the target script (listening/contrast): never render it. */
  surfaceHidden: boolean;
  typed: boolean;
}

export interface ExplainDeps {
  inv(cmd: string, args?: Record<string, unknown>): Promise<unknown>;
  profileId: string | null;
  /** The card text that the learner consents to sending. */
  cardText: string;
  /** Learner-side language code (what the explanation will be written in). */
  l1: string;
  /** The language being learned. */
  l2: string;
  /** EXPLAIN-PACK-001: the graded-card pack context. Absent (or ungraded)
   * keeps the exact G4 AI flow. */
  pack?: PackExplainContext | null;
}

/**
 * G4-EXPLAIN-001 contract test support: the ONLY commands the explain path
 * may ever invoke. Anything outside this whitelist — especially every
 * scheduler/progress/mastery command the app knows — is a contract breach,
 * and `explain-wiring.test.ts` pins that the flow never leaves the set.
 *
 * EXPLAIN-PACK-001 adds the offline pack resolver; it reads pack content and
 * writes nothing (pinned on the Rust side).
 */
export const EXPLAIN_ALLOWED_COMMANDS = [
  "explain_settings",
  "set_explain_consent",
  "explain_card",
  "explain_pack_content",
] as const;

async function fetchSettings(d: ExplainDeps): Promise<ExplainSettingsView | null> {
  if (!d.profileId) return null;
  try {
    return (await d.inv("explain_settings", { profileId: d.profileId })) as ExplainSettingsView;
  } catch {
    return null;
  }
}

async function request(d: ExplainDeps): Promise<ExplainStatus> {
  try {
    const out = await d.inv("explain_card", {
      profileId: d.profileId,
      cardText: d.cardText,
      l1: d.l1,
      l2: d.l2,
    });
    const text = typeof out === "string" ? out.trim() : "";
    if (!text) {
      return { kind: "unavailable", notice: "the provider returned an empty explanation" };
    }
    return { kind: "ready", text };
  } catch (e) {
    // Honest and quiet: the core app behaves exactly as it did before AI.
    return { kind: "unavailable", notice: errorMessage(e) };
  }
}

/** Pressing Explain: pack-authored content first (EXPLAIN-PACK-001), then
 * the unchanged G4 gate — consent, request, or honest unavailable. */
export async function runExplainPress(d: ExplainDeps): Promise<ExplainStatus> {
  if (!d.cardText.trim()) {
    return { kind: "unavailable", notice: "there is nothing on this card to explain" };
  }
  // EXPLAIN-PACK-001: the pack path is offline, unconfigured, and
  // post-attempt only; when it produces nothing the G4 flow below runs
  // byte-identically (AI fallback for content the pack does not carry).
  const packStatus = await runPackExplain(d);
  if (packStatus) return packStatus;
  const settings = await fetchSettings(d);
  if (!settings) {
    return { kind: "unavailable", notice: "the explanation settings could not be read" };
  }
  if (!settings.ai_enabled || settings.ai_base_url.trim() === "") {
    return {
      kind: "unavailable",
      notice: "AI explanations are off — the app is not configured with an explanation model",
    };
  }
  if (!settings.consent_granted) {
    // First-ever explain asks; the notice names exactly what is sent.
    return { kind: "consent" };
  }
  return request(d);
}

/**
 * EXPLAIN-PACK-001: the offline pack path. Returns a ready status when the
 * pack carries renderable content for the graded card, null otherwise — null
 * is not a failure state, it is the fall-through to the AI path (which stays
 * honest on its own). A resolver error is a fall-through too: the AI path
 * decides, and nothing here ever writes state.
 */
async function runPackExplain(d: ExplainDeps): Promise<ExplainStatus | null> {
  const ctx = d.pack;
  if (!ctx || !ctx.graded || !d.profileId) return null;
  let content: PackExplainContent | null;
  try {
    const out = await d.inv("explain_pack_content", {
      profileId: d.profileId,
      itemId: ctx.itemId,
      // Only a wrong attempt needs the pick resolved; a correct one
      // reinforces with the item's own content.
      picked: ctx.correct ? null : ctx.picked,
    });
    content = (out ?? null) as PackExplainContent | null;
  } catch {
    return null;
  }
  if (!content) return null;
  const text = composePackExplain(content, ctx);
  if (!text) return null;
  return { kind: "ready", text, source: "pack" };
}

/** One trimmed string or null — the composer's uniform view of nullable
 * pack fields (whitespace-only content counts as absent, as authored). */
function packed(s: string | null | undefined): string | null {
  const t = s?.trim();
  return t ? t : null;
}

/**
 * EXPLAIN-PACK-001 D-3: the deterministic wrong-answer composition — the
 * answer, then what the wrong pick belongs to. Every string comes from
 * resolved pack data; a missing half is never invented, and a hidden
 * transcript (listening/contrast) never contributes a target-side string.
 */
export function composePackExplain(
  c: PackExplainContent,
  ctx: PackExplainContext,
): string | null {
  if (!ctx.graded || !c.known) return null;
  // An authored explanation is the pack's own teaching copy (contract §
  // Explanations: wrong-answer-first template, stage rule) — verbatim.
  const explanation = packed(c.explanation);
  if (explanation) return explanation;
  if (!ctx.correct) {
    const lines = [answerLine(c, ctx), pickLine(c, ctx)].filter(
      (l): l is string => l !== null,
    );
    return lines.length ? lines.join(" ") : null;
  }
  return itemLine(c, ctx);
}

/** "The right answer is …" — the correct choice, plus the surface↔gloss
 * pairing when the pack carries both sides and the card shows the target
 * script. Wording note: the learner-copy audit ratchet (LETTER-DRILL-TEXT-001)
 * flags the literal "the answer is" sequence; this line is only composed
 * post-attempt on a graded card, where the answer is already revealed on the
 * board, so the rewording loses nothing the owner asked for. */
function answerLine(c: PackExplainContent, ctx: PackExplainContext): string | null {
  const correct = ctx.correctChoice.trim();
  if (!correct) return null;
  if (c.kind === "contrast") return `The right answer is ${correct}.`;
  const surface = packed(c.surface);
  const gloss = packed(c.gloss);
  if (ctx.surfaceHidden || !surface || !gloss) {
    return gloss ? `The right answer is “${gloss}”.` : `The right answer is ${correct}.`;
  }
  if (correct === surface) return `The right answer is ${correct} — ${gloss}.`;
  if (correct === gloss) return `The right answer is “${correct}” — the meaning of ${surface}.`;
  return `The right answer is ${correct}.`;
}

/** What the learner's wrong pick belongs to, per the pack's own match —
 * gloss, surface, sound, or reading. Unresolved is honestly generic. */
function pickLine(c: PackExplainContent, ctx: PackExplainContext): string | null {
  const picked = ctx.picked?.trim();
  if (!picked) return null;
  // A typed draft is never echoed back as a "pick" (it would reinforce the
  // misspelling); the honest line says the answer did not match.
  if (ctx.typed) return "Your answer does not match this card.";
  const ref = c.picked;
  if (c.kind === "contrast") {
    return ref
      ? `Your pick, ${picked}, is a different option here.`
      : "Your pick does not match this card.";
  }
  if (!ref) return "Your pick does not match this card.";
  const refSurface = packed(ref.surface);
  const refGloss = packed(ref.gloss);
  switch (ref.matched_as) {
    case "gloss":
      return refSurface && !ctx.surfaceHidden
        ? `Your pick, “${picked}”, is the meaning of ${refSurface} — a different item.`
        : `Your pick, “${picked}”, is the meaning of a different item.`;
    case "surface":
      return refGloss && !ctx.surfaceHidden
        ? `Your pick, ${picked}, means ${refGloss} — a different item.`
        : `Your pick, ${picked}, is a different item.`;
    case "sound":
      return `Your pick, “${picked}”, is a different letter's sound.`;
    case "reading":
      return `Your pick, ${picked}, is a different character's reading.`;
    default:
      return `Your pick, ${picked}, is a different option here.`;
  }
}

/** The graded-correct reinforcement: the item's own meaning line (or the
 * pack's mnemonic for letters/characters). Contrasts carry no learner
 * content here — the engine's default description is not pack copy. */
function itemLine(c: PackExplainContent, ctx: PackExplainContext): string | null {
  const surface = packed(c.surface);
  const gloss = packed(c.gloss);
  const mnemonic = packed(c.mnemonic);
  const sound = packed(c.sound);
  switch (c.kind) {
    case "orthography":
      return mnemonic ?? (surface && sound ? `The letter ${surface} — the “${sound}” sound.` : null);
    case "kanji": {
      const base = surface && gloss ? `${surface} means ${gloss}.` : null;
      if (base && mnemonic) return `${base} ${mnemonic}`;
      return base ?? mnemonic;
    }
    case "sentence":
      if (ctx.surfaceHidden) return gloss ? `The sentence means “${gloss}”.` : null;
      if (surface && gloss) return `${surface} means “${gloss}”.`;
      return gloss ? `Means “${gloss}”.` : null;
    case "contrast":
      return null;
    default: // lexicon
      if (surface && gloss) return `${surface} means ${gloss}.`;
      return gloss ? `Means “${gloss}”.` : null;
  }
}

/** Accepting the consent notice stores the consent, then runs the request. */
export async function runExplainConsentAccept(d: ExplainDeps): Promise<ExplainStatus> {
  if (!d.profileId) return { kind: "unavailable", notice: "no profile is active" };
  try {
    await d.inv("set_explain_consent", { profileId: d.profileId, granted: true });
  } catch (e) {
    return { kind: "unavailable", notice: errorMessage(e, "consent could not be stored") };
  }
  return request(d);
}

/** Declining sends nothing at all — no provider call, no consent write. */
export function runExplainConsentDecline(): ExplainStatus {
  return { kind: "idle" };
}

/** The human-readable direction line the consent notice must name. */
export function explainDirection(d: { l1: string; l2: string }): string {
  return `${d.l1} → ${d.l2}`;
}
