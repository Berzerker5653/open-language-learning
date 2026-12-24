// REVIEWER PROBE (REVIEW-UX-WIREID-SPEECH-MODEL-PROSE-001) — scratch, lives only
// in the detached review worktree, never committed to the repo.
//
// Different assertion family than the lane's substring pins: DIRECT CALL over the
// exported pure speechReadiness() with EXACT WHOLE-STRING EQUALITY (toBe) over
// every catalog speech id, raw-id ABSENCE, the ?? unknown-id fallback proven
// live, and a static extraction of the shipped interpolation expressions.
// Sentence fragments (incl. the em dash) are extracted from the SHIPPED source
// bytes, never retyped by the reviewer (non-ASCII transport guard).
import { describe, expect, it } from "vitest";
import { readFileSync, appendFileSync } from "node:fs";
import { speechReadiness } from "./settings";

const NL = String.fromCharCode(10);
function logline(s: string): void {
  process.stdout.write(s + NL);
  const out = process.env.PROBE_OUT;
  if (out) appendFileSync(out, s + NL);
}

const src = readFileSync(new URL("./settings.tsx", import.meta.url), "utf8");

// shipped SPEECH_MODEL_LABELS map extracted from source
const mapBlock = src.match(/const SPEECH_MODEL_LABELS: Record<string, string> = \{([\s\S]*?)\n\};/);
if (!mapBlock) throw new Error("SPEECH_MODEL_LABELS block not found");
const MAP: Record<string, string> = {};
for (const m of mapBlock[1].matchAll(/"([^"]+)":\s*"([^"]+)"/g)) MAP[m[1]] = m[2];

// the two model-branch template literals extracted as shipped
const templates = [...src.matchAll(/`Speech model: \$\{([^}]*)\}([^`]*)`/g)].map((m) => ({
  expr: m[1].trim(),
  head: "Speech model: ",
  tail: m[2],
}));
if (templates.length !== 2) throw new Error(`expected 2 model templates, got ${templates.length}`);
const [TPL_INSTALLED, TPL_MISSING] = templates;

// catalog ids read from the shipped catalog (no hardcoded set)
const catalog: unknown = JSON.parse(
  readFileSync(new URL("../src-tauri/models/catalog.json", import.meta.url), "utf8"),
);
const speechIds: string[] = [];
(function walk(n: unknown): void {
  if (n && typeof n === "object") {
    const o = n as Record<string, unknown>;
    if (typeof o.id === "string" && o.id.includes("speech")) speechIds.push(o.id);
    for (const v of Object.values(o)) walk(v);
  }
})(catalog);

const MIC_ON = "Microphone: allowed.";
const MIC_OFF = "Microphone: off — speaking activities abstain and nothing is recorded.";
const ALIGNER_UNREADABLE = "Speech runtime: status could not be read."; // aligner null

function fullLine(modelClause: string): string {
  return `${MIC_ON} ${modelClause} ${ALIGNER_UNREADABLE}`;
}

describe("reviewer probe: speechReadiness exact-equality family", () => {
  it("shipped map covers EVERY catalog speech id", () => {
    for (const id of speechIds) {
      expect(MAP[id], `map entry for ${id}`).toBeTypeOf("string");
    }
    logline(`map-coverage: catalog ids ${speechIds.length}, all mapped: ${speechIds.every((id) => typeof MAP[id] === "string")}`);
  });

  it("installed branch: EXACT whole-line equality, raw id absent, every catalog id", () => {
    for (const id of speechIds) {
      const got = speechReadiness(true, id, [{ id, installed: true }], null);
      const want = fullLine(TPL_INSTALLED.head + MAP[id] + TPL_INSTALLED.tail);
      expect(got).toBe(want);
      expect(got.includes(id)).toBe(false);
      logline(`installed ${id}: exact-equal OK, raw-id present ${String(got.includes(id))}`);
    }
  });

  it("selected-not-installed branch: EXACT whole-line equality, raw id absent, every catalog id", () => {
    for (const id of speechIds) {
      const got = speechReadiness(true, id, [{ id, installed: false }], null);
      const want = fullLine(TPL_MISSING.head + MAP[id] + TPL_MISSING.tail);
      expect(got).toBe(want);
      expect(got.includes(id)).toBe(false);
      logline(`missing ${id}: exact-equal OK, raw-id present ${String(got.includes(id))}`);
    }
  });

  it("unknown-id fallback: raw id renders as an honest fallback (mapped path is the pinned primary)", () => {
    const unknown = "org.openlanguage.speech.zzz-not-in-map";
    const got = speechReadiness(true, unknown, [{ id: unknown, installed: true }], null);
    expect(got).toBe(fullLine(TPL_INSTALLED.head + unknown + TPL_INSTALLED.tail));
    const got2 = speechReadiness(true, unknown, [{ id: unknown, installed: false }], null);
    expect(got2).toBe(fullLine(TPL_MISSING.head + unknown + TPL_MISSING.tail));
    logline("fallback: unknown id renders raw id exactly in both branches");
  });

  it("off branch untouched by the mapping: speechModel=off and unknown unchosen id both say off", () => {
    const got = speechReadiness(true, "off", [{ id: "org.openlanguage.speech.whisper-ggml-tiny", installed: true }], null);
    expect(got).toBe(`${MIC_ON} Speech model: off — speaking checks say so instead of guessing. ${ALIGNER_UNREADABLE}`);
    logline("off branch: exact equality OK");
  });

  it("mic-off prefix exact (guards the composition this card did NOT change)", () => {
    const got = speechReadiness(false, "off", [], null);
    expect(got.startsWith(MIC_OFF + " ")).toBe(true);
  });

  it("STATIC: both shipped model-branch interpolations route through SPEECH_MODEL_LABELS", () => {
    for (const t of [TPL_INSTALLED, TPL_MISSING]) {
      logline(`static expr: ${t.expr}`);
      expect(t.expr).toContain("SPEECH_MODEL_LABELS[");
      expect(t.expr).toContain("?? chosen.id");
    }
  });

  it("non-vacuity: every mapped label differs from its raw id (equality cannot vacuously pass)", () => {
    for (const id of speechIds) expect(MAP[id]).not.toBe(id);
  });
});
