/**
 * REVIEWER PROBE (REVIEW-DIAG-UX-MIC-SKIP-STALL-001) — NOT COMMITTED, scratch
 * worktree only. Non-vacuity control for the mic-step Skip journey: the same
 * walk with `complete_onboarding` HELD must show the learner the one silent
 * arm (mic heading unchanged, no banner, button still present), and RELEASED
 * must advance, decided by ANY heading change plus the button's own absence —
 * never a fixed expected title.
 */
import { afterEach, describe, expect, it } from "vitest";
import { LearnerEngine, mountApp, type Mounted } from "./harness";

function skipButtons(): HTMLButtonElement[] {
  return [...document.querySelectorAll("button")].filter((b) =>
    (b.textContent ?? "").includes("Skip for now"),
  );
}
function allHeadings(): string {
  return [...document.querySelectorAll("h1")].map((h) => h.innerText.trim()).join(" | ");
}

describe("reviewer held-call control for the mic Skip arm", () => {
  let app: Mounted;
  afterEach(async () => {
    await app?.unmount();
  });

  it("HELD keeps the mic step silent; RELEASED advances by ANY-heading change", async () => {
    const engine = new LearnerEngine({ holdUntil: ["complete_onboarding"] });
    app = await mountApp(engine);
    const wizard = app.section("Onboarding");
    const nameField = document.querySelector<HTMLInputElement>("#profile-name");
    if (!nameField) throw new Error("the wizard rendered no #profile-name field");
    await app.type(nameField, "Probe");
    await app.click(app.button(wizard, "Create local profile"));
    // The no-pack shape: skip the packs step, then the mic step.
    await app.click(app.button(wizard, "Skip for now"));
    expect(app.text('[aria-label="Onboarding"] h1')).toBe("Microphone (optional)");

    const before = allHeadings();
    expect(before).toContain("Microphone");
    expect(skipButtons()).toHaveLength(1);

    await app.click(app.button(wizard, "Skip for now"));
    await app.settle(4);

    // HELD arm — the learner-visible signature of the only silent arm:
    // heading literally unchanged, no alert, button still clickable.
    expect(allHeadings()).toBe(before);
    expect(document.querySelector('[role="alert"]')).toBeNull();
    expect(skipButtons()).toHaveLength(1);
    // The engine received the call and has NOT answered it (call recorded,
    // step unchanged — the hold is what separates this from a rejection).
    expect(engine.calls.some((c) => c.cmd === "complete_onboarding")).toBe(true);

    // RELEASE — the same click's chain advances. Decided by ANY heading
    // change and the button's own absence, never an expected title.
    engine.releaseHeld("complete_onboarding");
    await app.settle(4);

    expect(allHeadings()).not.toBe(before);
    expect(skipButtons()).toHaveLength(0);
    expect(app.section("Practice")).toBeTruthy();
  });
});
