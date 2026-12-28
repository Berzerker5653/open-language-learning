/**
 * REVIEWER PROBE (REVIEW-FIX-UX-PRON-EMPTY-STATE-ACCURACY-001, takeover run).
 * Independent re-derivation of the base premise and the tip three-arm contract,
 * written from the shipped behavior contract - NOT copied from the lane's pins.
 * Structural assertions use ASCII substrings only (non-ASCII literals are a
 * transport-corruption class in this pipeline); full measured sentences are
 * banked verbatim to PROBE_OUT for byte-level adjudication.
 *
 * PROBE_EXPECT=base asserts the c717ed4b contract (one pack-blaming sentence in
 * all three arms); PROBE_EXPECT=tip asserts the 2f0aeb9e contract (three
 * distinct truthful arms). Request gating (0/1/0 demo calls) is asserted in BOTH
 * modes - it must not have changed.
 */
import { afterEach, describe, expect, it } from "vitest";
import { appendFileSync } from "node:fs";
import { JA, RU, LearnerEngine, mountApp, type Mounted } from "./harness";

const NL = String.fromCharCode(10);
function logline(s: string): void {
  process.stdout.write(s + NL);
  const out = process.env.PROBE_OUT;
  if (out) appendFileSync(out, s + NL);
}

const LEGACY_SUB = "declares no pronunciation contrasts";
const DEVICE_SUB = "not on this device";

async function afterDelay(app: Mounted, rounds = 16) {
  for (let i = 0; i < rounds; i++) {
    await new Promise((resolve) => setTimeout(resolve, 20));
    await app.settle(2);
  }
}

function modeLabels(app: Mounted): string[] {
  return [...app.section("Practice modes").querySelectorAll("button")]
    .map((b) => (b.textContent ?? "").trim())
    .filter((t) => t.length > 0);
}

function pronLine(): string | null {
  const p = document.querySelector('[aria-label="Pronunciation"]')?.querySelector("p.empty");
  return p ? (p.textContent ?? "").trim() : null;
}

async function openPron(app: Mounted, name: string) {
  await app.click(app.button(app.section("Profiles"), name));
  await app.click(app.button(app.section("Routes"), "Practice"));
  await afterDelay(app);
  const hubEmptyShown = document.querySelector('[data-testid="hub-empty"]') !== null;
  const modes = modeLabels(app).length;
  logline(JSON.stringify({ step: "hub", name, hubEmptyShown, modes }));
  await app.click(app.button(app.section("Practice modes"), "Pronunciation"));
  await afterDelay(app);
}

function measure(label: string, engine: LearnerEngine) {
  const demoCalls = engine.appCalls().filter((c) => c.cmd === "pronunciation_demo").length;
  const sentence = pronLine();
  logline(
    JSON.stringify({
      label,
      expect: process.env.PROBE_EXPECT ?? "unset",
      demoCalls,
      sentence,
      hasLegacy: sentence !== null && sentence.indexOf(LEGACY_SUB) >= 0,
      hasDevice: sentence !== null && sentence.indexOf(DEVICE_SUB) >= 0,
    }),
  );
  return { demoCalls, sentence };
}

describe("reviewer probe: pron empty-state arms (REVIEW-FIX-UX-PRON-EMPTY-STATE-ACCURACY-001)", () => {
  let app: Mounted;
  const EXPECT = process.env.PROBE_EXPECT;

  afterEach(async () => {
    await app?.unmount();
  });

  it("absent arm: active pack missing from installed records", async () => {
    const engine = new LearnerEngine({
      profiles: [{ id: "rvx1", display_name: "Rvx1", active: JA }],
      installed: [RU],
    });
    app = await mountApp(engine);
    await openPron(app, "Rvx1");
    const m = measure("absent", engine);
    expect(m.demoCalls).toBe(0); // gating invariant, both modes
    if (EXPECT === "base") {
      expect(m.sentence !== null && m.sentence.indexOf(LEGACY_SUB) >= 0).toBe(true);
      expect(m.sentence !== null && m.sentence.indexOf(DEVICE_SUB) >= 0).toBe(false);
    }
    if (EXPECT === "tip") {
      expect(m.sentence !== null && m.sentence.indexOf(DEVICE_SUB) >= 0).toBe(true);
      expect(m.sentence !== null && m.sentence.indexOf(LEGACY_SUB) >= 0).toBe(false);
    }
  });

  it("declares-none arm: installed pack whose read answers with no contrast", async () => {
    const engine = new LearnerEngine({
      profiles: [{ id: "rvy2", display_name: "Rvy2", active: RU }],
      installed: [RU],
    });
    app = await mountApp(engine);
    await openPron(app, "Rvy2");
    const m = measure("declares-none", engine);
    expect(m.demoCalls).toBe(1); // the read fires when the device holds the pack, both modes
    if (EXPECT === "base" || EXPECT === "tip") {
      // Preservation: this arm kept the exact sentence across the fix.
      expect(m.sentence !== null && m.sentence.indexOf(LEGACY_SUB) >= 0).toBe(true);
      expect(m.sentence !== null && m.sentence.indexOf(DEVICE_SUB) >= 0).toBe(false);
    }
  });

  it("unknown arm: installed read itself rejected", async () => {
    const engine = new LearnerEngine({
      profiles: [{ id: "rvz3", display_name: "Rvz3", active: JA }],
      installed: [JA],
    });
    const orig = engine.run.bind(engine);
    engine.run = (cmd: string, args: Record<string, unknown> = {}) => {
      if (cmd === "installed_packs") return Promise.reject(new Error("reviewer probe: read died"));
      return orig(cmd, args);
    };
    app = await mountApp(engine);
    await openPron(app, "Rvz3");
    const m = measure("unknown", engine);
    expect(m.demoCalls).toBe(0); // gating invariant, both modes
    if (EXPECT === "base") {
      expect(m.sentence !== null && m.sentence.indexOf(LEGACY_SUB) >= 0).toBe(true);
    }
    if (EXPECT === "tip") {
      // abstention: claims neither the pack's silence nor a device absence
      expect(m.sentence !== null && m.sentence.indexOf(LEGACY_SUB) >= 0).toBe(false);
      expect(m.sentence !== null && m.sentence.indexOf(DEVICE_SUB) >= 0).toBe(false);
    }
  });
});
