/**
 * Reviewer probe (REVIEW-FIX-UX-INSTALL-SELECT-DEADEND-001) — independent
 * re-derivation of the picker install/Continue premise with method families
 * DIFFERENT from the lane's interactive-element asserts.
 *
 * Family 1 STATIC: byte-slice the shipped onboarding-slice.ts (indexOf-based
 * extraction, no regex, no rendering) and prove install() never selects at
 * base while both confirm-branches select at tip, and that the reused rule is
 * the very same setSelectedPack setter locatePackOnboarding uses.
 *
 * Family 2 BEHAVIORAL: navigation OUTCOME — after a fresh Install click the
 * wizard either walks on (tip) or stays on the pack step with the note still
 * present (base). The measured observables are the h1 heading and the
 * presence of #packs-continue-note — never a button's disabled property and
 * never a radio's checked property.
 *
 * PROBE_EXPECT=base|tip flips direction; the same file hard-asserts both
 * directions, so a wrong-mode run reddens by design (non-vacuity control).
 * Measurements bank to PROBE_OUT (vitest suppresses console output of
 * passing tests).
 */
import { appendFileSync, readFileSync } from "node:fs";
import { afterEach, describe, expect, it } from "vitest";
import { JA, LearnerEngine, mountApp, type Mounted } from "./harness";

const NL = String.fromCharCode(10);
const MODE = process.env.PROBE_EXPECT ?? "tip";

function logline(s: string): void {
  process.stdout.write(s + NL);
  const out = process.env.PROBE_OUT;
  if (out) appendFileSync(out, s + NL);
}

describe("REVIEWER static probe: install() selection wiring (byte-slice, no render)", () => {
  it("install body vs the import-path rule source (mode " + MODE + ")", () => {
    // cwd for `npx vitest run` in this repo is apps/desktop (as in every lane
    // gate log); the slice lives at src/app under it.
    const src = readFileSync("src/app/onboarding-slice.ts", "utf8");
    const iStart = src.indexOf("async function install(id: string) {");
    const iEnd = src.indexOf("async function locatePackOnboarding(file: File) {");
    const lEnd = src.indexOf("function skipPackChoice() {");
    expect(iStart).toBeGreaterThan(-1);
    expect(iEnd).toBeGreaterThan(iStart);
    expect(lEnd).toBeGreaterThan(iEnd);
    const install = src.slice(iStart, iEnd);
    const locate = src.slice(iEnd, lEnd);
    // Extraction guards: the region really is the picker install path and the
    // import path really carries the repo's own mark-Installed-AND-select rule.
    expect(install.includes("install_pack")).toBe(true);
    expect(locate.includes("import_pack")).toBe(true);
    const selInInstall = install.split("setSelectedPack(").length - 1;
    const selInLocate = locate.split("setSelectedPack(").length - 1;
    logline(
      "MODE=" + MODE +
        " install-body: setSelectedPack=" + selInInstall +
        " locate-body(rule source): setSelectedPack=" + selInLocate,
    );
    expect(selInLocate).toBe(1); // the rule exists in the import path on both trees
    if (MODE === "base") {
      // Premise, mechanism form: the picker install path never selects.
      expect(selInInstall).toBe(0);
    } else {
      // Fix shape: BOTH confirm-branches select via the SAME setter symbol,
      // each placed only after its confirmation, no second mechanism.
      expect(selInInstall).toBe(2);
      const first = install.indexOf("setSelectedPack(");
      const second = install.indexOf("setSelectedPack(", first + 1);
      expect(first).toBeGreaterThan(install.indexOf("if (fresh?.some(")); // dup: after the re-check
      expect(first).toBeLessThan(install.indexOf("setInstallingPack(id);")); // dup: before dispatch
      expect(second).toBeGreaterThan(install.lastIndexOf("await refreshInstalled();")); // fresh: after confirm
      logline(
        "MODE=tip branch placement OK: dup-select=" + first +
          " fresh-select=" + second,
      );
    }
  });
});

describe("REVIEWER behavioral probe: Continue as a navigation outcome (mode " + MODE + ")", () => {
  let app: Mounted;

  afterEach(async () => {
    await app?.unmount();
  });

  async function reachPackStep(scenario: { installed?: string[]; failOnce?: string[] } = {}) {
    app = await mountApp(new LearnerEngine(scenario));
    const wizard = app.section("Onboarding");
    const nameField = document.querySelector<HTMLInputElement>("#profile-name");
    if (!nameField) throw new Error('the wizard rendered no "#profile-name" field');
    await app.type(nameField, "Alex");
    await app.click(app.button(wizard, "Create local profile"));
    expect(app.text('[aria-label="Onboarding"] h1')).toBe("Choose a language pack");
    return wizard;
  }

  it("fresh Install click then Continue — where does the wizard end up?", async () => {
    const wizard = await reachPackStep();
    await app.click(app.button(wizard, "Install"));
    // Precondition on both trees: the row really reached its Installed state
    // and a real install really went to the engine.
    app.button(wizard, "Installed");
    expect(app.engine.argsFor("install_pack")).toEqual({ packId: JA });
    await app.click(app.button(wizard, "Continue"));
    const h1 = app.text('[aria-label="Onboarding"] h1');
    const note = document.querySelector("#packs-continue-note") !== null;
    logline("MODE=" + MODE + " fresh-arm: h1=" + JSON.stringify(h1) + " note-present=" + note);
    if (MODE === "base") {
      // The dead end as the learner met it: installed, still stuck, still told why.
      expect(h1).toBe("Choose a language pack");
      expect(note).toBe(true);
    } else {
      expect(h1).toBe("Microphone (optional)");
      expect(note).toBe(false);
    }
  });

  it("dup-install Install click then Continue — where does the wizard end up?", async () => {
    const wizard = await reachPackStep({ installed: [JA], failOnce: ["installed_packs"] });
    await app.click(app.button(wizard, "Install"));
    app.button(wizard, "Installed");
    // The dup branch must not dispatch a second install on either tree.
    expect(app.engine.appCalls().some((c) => c.cmd === "install_pack")).toBe(false);
    await app.click(app.button(wizard, "Continue"));
    const h1 = app.text('[aria-label="Onboarding"] h1');
    logline("MODE=" + MODE + " dup-arm: h1=" + JSON.stringify(h1));
    if (MODE === "base") {
      expect(h1).toBe("Choose a language pack");
    } else {
      expect(h1).toBe("Microphone (optional)");
    }
  });
});
