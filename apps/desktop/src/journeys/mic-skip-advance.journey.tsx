/**
 * Journey (DIAG-UX-MIC-SKIP-STALL-001) — the mic step's "Skip for now" leaves
 * the wizard, in the two shapes the 2026-12-22 sweep actually visited.
 *
 * The sweep reported that this button once "did nothing" across 3 clicks and
 * 2 Enters with no error shown. Re-reading the sweep's own committed artifacts
 * (state/evidence/UX-ADVERSARIAL-2026-12-22/sweep/) showed the claim does not
 * survive them: the pass that recorded the stall (c1920) recorded, in the same
 * step, that click 1 landed (`hit: "Skip for now"`) and that clicks 2 and 3
 * found "no visible match" — the button was gone because the step had already
 * left, and that step's heading read was the Home heading. The junk-named pass
 * (chrome1920) never reached a mic-step Skip at all: its single "Skip for now"
 * was consumed by the pack step, whose Continue was dead (that defect is
 * shipped by FIX-UX-INSTALL-SELECT-DEADEND-001), and it stayed on
 * "Microphone (optional)" for the rest of the walk.
 *
 * The card closed not-reproducible. This journey is what stays as the net, and
 * it decides the outcome from ANY heading change plus the button's own absence
 * — never from a fixed expected title, which is the probe weakness that
 * manufactured the original report.
 *
 * Everything asserted here is a real interactive element or a rendered role,
 * never document.body.innerText.
 */
import { afterEach, describe, expect, it } from "vitest";
import { JA, LearnerEngine, mountApp, type Mounted } from "./harness";

/** The junk-name shape the sweep's input-abuser persona was told to try: long,
 *  nested quotes, markup, guillemets, a backslash, a pipe and emoji. Written as
 *  escapes so the bytes in this file are exactly the bytes the test types. */
const JUNK_NAME =
  'Zeta "quoted" <b>angle</b> \u00ABguillemet\u00BB back\\slash/slash pipe| \u{1F388}\u{1F600} end';

function micSkipButtons(): HTMLButtonElement[] {
  return [...document.querySelectorAll("button")].filter((b) =>
    (b.textContent ?? "").includes("Skip for now"),
  );
}

describe("the mic step leaves on one Skip click (DIAG-UX-MIC-SKIP-STALL-001)", () => {
  let app: Mounted;

  afterEach(async () => {
    await app?.unmount();
  });

  // Walks a fresh device to the microphone step. `skipPacks: true` reproduces
  // the state the stranded sweep pass sat in — the pack step skipped, so the
  // profile finishes setup with no active pack.
  async function reachMicStep(engine: LearnerEngine, skipPacks: boolean) {
    app = await mountApp(engine);
    const wizard = app.section("Onboarding");
    const nameField = document.querySelector<HTMLInputElement>("#profile-name");
    if (!nameField) throw new Error('the wizard rendered no "#profile-name" field');
    await app.type(nameField, JUNK_NAME);
    await app.click(app.button(wizard, "Create local profile"));
    expect(app.engine.argsFor("create_profile")).toEqual({ displayName: JUNK_NAME });
    expect(app.text('[aria-label="Onboarding"] h1')).toBe("Choose a language pack");

    if (skipPacks) {
      await app.click(app.button(wizard, "Skip for now"));
    } else {
      const jaInput = [...document.querySelectorAll('[name="pack"]')].find((input) =>
        (input.closest("label")?.textContent ?? "").includes("Japanese"),
      ) as HTMLInputElement | undefined;
      if (!jaInput) throw new Error("the Japanese pack was not offered in the wizard");
      await app.click(jaInput);
      await app.click(app.button(wizard, "Install"));
      // The row reaching its Installed done-state is the wait for the install
      // to settle; it is also what unlocks Continue.
      expect(app.button(wizard, "Installed").disabled).toBe(true);
      await app.click(app.button(wizard, "Continue"));
    }

    expect(app.text('[aria-label="Onboarding"] h1')).toBe("Microphone (optional)");
    return wizard;
  }

  // The one actuation the sweep claimed was inert: a real click on the real
  // button, decided by ANY heading change and by the button's own absence.
  async function skipMicOnce(wizard: HTMLElement) {
    expect(micSkipButtons()).toHaveLength(1);
    await app.click(app.button(wizard, "Skip for now"));
    await app.settle();
  }

  it("advances with a junk profile name and an installed pack", async () => {
    const wizard = await reachMicStep(new LearnerEngine(), false);

    await skipMicOnce(wizard);

    // Setup finished, and the engine was told what the learner chose.
    expect(app.engine.argsFor("complete_onboarding")).toEqual({
      profileId: "profile-1",
      packId: JA,
      micEnabled: false,
    });
    // Home, not the wizard: the heading changed to the greeting and Practice
    // is the live surface.
    expect(app.text('[aria-label="Practice"] h1')).toMatch(/^Hi /);
    expect(app.section("Practice")).toBeTruthy();
    // Nothing left behind that could eat the next click, and no error shown.
    expect(micSkipButtons()).toHaveLength(0);
    expect(document.querySelector('[role="alert"]')).toBeNull();
  });

  it("advances with a junk profile name and no pack chosen — the shape the stranded sweep pass sat in", async () => {
    const wizard = await reachMicStep(new LearnerEngine(), true);

    await skipMicOnce(wizard);

    expect(app.engine.argsFor("complete_onboarding")).toEqual({
      profileId: "profile-1",
      packId: null,
      micEnabled: false,
    });
    expect(app.text('[aria-label="Practice"] h1')).toMatch(/^Hi /);
    expect(app.section("Practice")).toBeTruthy();
    expect(micSkipButtons()).toHaveLength(0);
    expect(document.querySelector('[role="alert"]')).toBeNull();
  });
});
