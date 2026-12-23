/**
 * Journey (FIX-UX-INSTALL-SELECT-DEADEND-001) — the Install button alone must
 * unlock Continue.
 *
 * The 2026-12-22 adversarial UX sweep measured the dead end: in the wizard's
 * pack step, a first-timer who clicks Install and watches the row flip to
 * "Installed" still faces a disabled Continue ("Select an installed pack to
 * continue…") until they separately discover the radio. The app's own
 * pack-import path already selects the pack after a successful import, so the
 * picker must follow the same rule — install succeeds, the pack is selected —
 * rather than inventing a second meaning for "Continue".
 *
 * Everything asserted here is a real interactive element (the button's
 * `disabled` property, the radio's `checked` property), never body text — the
 * sweep's own lesson about innerText assertions.
 */
import { afterEach, describe, expect, it } from "vitest";
import { JA, LearnerEngine, mountApp, type Mounted } from "./harness";

describe("installing from the picker selects the pack (FIX-UX-INSTALL-SELECT-DEADEND-001)", () => {
  let app: Mounted;

  afterEach(async () => {
    await app?.unmount();
  });

  // Walk a fresh device to the pack step and return the wizard section plus
  // the Japanese row's radio input (the row the install is clicked on).
  async function reachPackStep() {
    app = await mountApp(new LearnerEngine());
    const wizard = app.section("Onboarding");
    const nameField = document.querySelector<HTMLInputElement>("#profile-name");
    if (!nameField) throw new Error('the wizard rendered no "#profile-name" field');
    await app.type(nameField, "Alex");
    await app.click(app.button(wizard, "Create local profile"));
    expect(app.text('[aria-label="Onboarding"] h1')).toBe("Choose a language pack");
    const jaInput = [...document.querySelectorAll('[name="pack"]')].find((input) =>
      (input.closest("label")?.textContent ?? "").includes("Japanese"),
    ) as HTMLInputElement | undefined;
    if (!jaInput) throw new Error("the Japanese pack was not offered in the wizard");
    return { wizard, jaInput };
  }

  it("unlocks Continue from the Install click alone — no radio discovery", async () => {
    const { wizard, jaInput } = await reachPackStep();

    // The measured pre-state: nothing selected, nothing installed, Continue
    // locked with its explanatory note.
    expect(jaInput.checked).toBe(false);
    expect(app.button(wizard, "Continue").disabled).toBe(true);

    // Click Install, and nothing else — the first-timer never finds the radio.
    await app.click(app.button(wizard, "Install"));
    expect(app.engine.argsFor("install_pack")).toEqual({ packId: JA });

    // The row reached its Installed done-state (the disabled button IS the
    // wait for that state; the label swap is the visible proof).
    const installButton = app.button(wizard, "Installed");
    expect(installButton.disabled).toBe(true);

    // One rule with the import path: a confirmed install marks the row
    // Installed AND selects it, so Continue is live without any second act.
    expect(jaInput.checked).toBe(true);
    expect(app.button(wizard, "Continue").disabled).toBe(false);
    expect(document.querySelector("#packs-continue-note")).toBeNull();

    // And "live" means walkable, not just styled: Continue moves the wizard on.
    await app.click(app.button(wizard, "Continue"));
    expect(app.text('[aria-label="Onboarding"] h1')).toBe("Microphone (optional)");
  });

  it("applies the same rule when the Install click re-checks and finds the pack already on the device", async () => {
    // dup-install's shape: the launch read failed once, so the step says its
    // state is unknown; the Install click re-checks, finds the pack, and must
    // not strand the learner the same way (no install may be dispatched).
    app = await mountApp(new LearnerEngine({ installed: [JA], failOnce: ["installed_packs"] }));
    const wizard = app.section("Onboarding");
    const nameField = document.querySelector<HTMLInputElement>("#profile-name");
    if (!nameField) throw new Error('the wizard rendered no "#profile-name" field');
    await app.type(nameField, "Alex");
    await app.click(app.button(wizard, "Create local profile"));
    expect(app.text('[aria-label="Onboarding"] h1')).toBe("Choose a language pack");
    const jaInput = [...document.querySelectorAll('[name="pack"]')].find((input) =>
      (input.closest("label")?.textContent ?? "").includes("Japanese"),
    ) as HTMLInputElement | undefined;
    if (!jaInput) throw new Error("the Japanese pack was not offered in the wizard");

    await app.click(jaInput.closest(".radio-row")!.querySelector("button")!);
    expect(app.engine.appCalls().some((c) => c.cmd === "install_pack")).toBe(false);
    expect(app.button(wizard, "Installed").disabled).toBe(true);

    // Installed-confirmed is Installed: select it, unlock Continue.
    expect(jaInput.checked).toBe(true);
    expect(app.button(wizard, "Continue").disabled).toBe(false);
  });
});
