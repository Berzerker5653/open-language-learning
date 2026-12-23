/**
 * FIX-UX-KANJI-PHANTOM-READY-001 — the hub advertises the kanji drill only on
 * an explicit yes from the engine, and a pack-scoped read is never aimed at a
 * pack the device does not report.
 *
 * The 2026-12-22 adversarial UX sweep reported a Russian learner being briefly
 * advertised a Kanji drill their pack cannot serve. Measured at base `d95c618f`
 * (census in state/notes/FIX-UX-KANJI-PHANTOM-READY-001.md, raw output in
 * state/evidence/FIX-UX-KANJI-PHANTOM-READY-001/before-census.log) the phantom is
 * worse than a flash: `kanjiAvailable` started `true`, the probe effect re-armed
 * `true` on every profile/pack pass, and its catch mapped a FAILED probe to `true`
 * too - so a capability read that had not answered yet, or that refused, advertised
 * the mode (for the whole session in the refusal case). The repo's posture
 * elsewhere is the opposite (the My Words meter abstains on null, WARM-MOMENTS-001
 * zero-days, TODAY-SLIM-001 zero-signal), so unknown now renders as not-offered.
 *
 * The second sweep premise - the engine's `422 {"error":"pack not installed"}`
 * riding into the learner-facing audio notice - did NOT reproduce at the rendered
 * level (banked in the same before-census.log); what does reproduce is the app
 * asking for a phonology contrast of a pack the installed records do not contain,
 * so that read now waits for the record. Every assertion below rides on rendered
 * interactive/notice ELEMENTS, never `document.body.innerText` (the
 * acceptance-banner trap).
 */
import { afterEach, describe, expect, it } from "vitest";
import { JA, RU, LearnerEngine, mountApp, type Mounted } from "./harness";

/** Every button the hub actually offers, by its learner-visible label. */
function modeLabels(app: Mounted): string[] {
  return [...app.section("Practice modes").querySelectorAll("button")]
    .map((b) => (b.textContent ?? "").replace(/\s+/g, " ").trim())
    .filter((t) => t.length > 0);
}

const ENGINE_TOKENS = ["no active language pack", "pack not installed"];

/** Every learner-visible element's own text, collected from ELEMENTS only. */
function renderedElementTexts(): string[] {
  return [
    ...document.querySelectorAll(
      "button, a, p, li, span, h1, h2, h3, small, label, [role='status']",
    ),
  ].map((el) => (el.textContent ?? "").replace(/\s+/g, " ").trim());
}

/** Cross the harness's 40 ms `delayOnce` answer timer, flushing React each pass.
 *  Extra rounds are cheap and make the negative arms insensitive to suite load. */
async function afterDelay(app: Mounted, rounds = 16) {
  for (let i = 0; i < rounds; i++) {
    await new Promise((resolve) => setTimeout(resolve, 20));
    await app.settle(2);
  }
}

async function enterAndOpenHub(app: Mounted, name: string) {
  await app.click(app.button(app.section("Profiles"), name));
  await app.click(app.button(app.section("Routes"), "Practice"));
}

/** The hub is showing a pack's modes, i.e. the boot batch has resolved and the
 *  profile's active pack is settled - the precondition any pack-scoped read has.
 *  Without this a "the read never happened" assertion could pass on a loading
 *  window instead of on a decision. */
function expectHubSettledOnAPack(app: Mounted) {
  expect(document.querySelector('[data-testid="hub-empty"]')).toBeNull();
  expect(modeLabels(app).length).toBeGreaterThan(0);
}

describe("the kanji drill is offered only on an explicit yes (FIX-UX-KANJI-PHANTOM-READY-001)", () => {
  let app: Mounted;

  afterEach(async () => {
    await app?.unmount();
  });

  it("offers no Kanji card while the capability answer is in flight, and offers it after a yes", async () => {
    const engine = new LearnerEngine({
      profiles: [{ id: "kim", display_name: "Kim", active: JA }],
      installed: [JA],
      // Held, not merely delayed: `delayOnce`'s 40 ms timer was outrun by the
      // full suite under load (measured — the answer landed before the
      // assertion and this arm flaked red on a GREEN tree). A held read makes
      // the in-flight window a fact the machine cannot close on its own.
      holdUntil: ["kanji_available"],
    });
    app = await mountApp(engine);
    await enterAndOpenHub(app, "Kim");

    // Unknown is not a yes: the drill this pack CAN run is simply not on screen
    // yet. Pre-fix this window advertised it optimistically.
    expect(modeLabels(app)).not.toContain("Kanji");

    engine.releaseHeld("kanji_available");
    await afterDelay(app);
    // The yes-answer lands and the card appears - the mode is not hidden by the
    // gate, only never advertised before the engine speaks.
    expect(modeLabels(app)).toContain("Kanji");
  });

  it("never advertises the drill to a pack that has no kanji, in flight or after the answer", async () => {
    const engine = new LearnerEngine({
      profiles: [{ id: "aria", display_name: "Aria", active: RU }],
      installed: [RU],
      holdUntil: ["kanji_available"],
    });
    app = await mountApp(engine);
    await enterAndOpenHub(app, "Aria");

    // The sweep's exact learner: a Russian pack, the probe still running.
    expect(modeLabels(app)).not.toContain("Kanji");

    engine.releaseHeld("kanji_available");
    await afterDelay(app);
    expect(modeLabels(app)).not.toContain("Kanji");
    // Everything the pack can actually run stays offered.
    expect(modeLabels(app)).toContain("Speaking");
    expect(modeLabels(app)).toContain("Placement");
  });

  it("treats a failed capability probe as not-a-yes, and keeps the engine token out of the UI", async () => {
    const engine = new LearnerEngine({
      profiles: [{ id: "ray", display_name: "Ray", active: RU }],
      installed: [RU],
    });
    const orig = engine.run.bind(engine);
    engine.run = (cmd: string, args: Record<string, unknown> = {}) => {
      // The engine's own refusal for this command (measured with curl by the
      // sweep): kanji_available with no active pack answers
      // 422 {"error":"no active language pack"}.
      if (cmd === "kanji_available") return Promise.reject(new Error(ENGINE_TOKENS[0]));
      return orig(cmd, args);
    };
    app = await mountApp(engine);
    await enterAndOpenHub(app, "Ray");
    await afterDelay(app);

    // Pre-fix the catch answered failure with `true`, so this was a PERMANENT
    // phantom rather than a flash.
    expect(modeLabels(app)).not.toContain("Kanji");
    // And the refusal stays engine vocabulary: no rendered element carries it.
    for (const token of ENGINE_TOKENS) {
      expect(renderedElementTexts().filter((t) => t.includes(token))).toEqual([]);
    }
  });

  it("does not aim the phonology contrast read at a pack the installed records do not report", async () => {
    const engine = new LearnerEngine({
      profiles: [{ id: "mia", display_name: "Mia", active: JA }],
      installed: [JA],
    });
    const orig = engine.run.bind(engine);
    engine.run = (cmd: string, args: Record<string, unknown> = {}) => {
      // The device reports no packs on it - the app cannot claim this one is
      // there, so the contrast read must not be aimed at it. (Intercepted with an
      // empty list rather than rejected: a REJECTED installed read aborts the whole
      // boot batch in pack-wiring, which leaves selectedPack unset and so hides
      // the doomed read - measured and recorded in gates.log.)
      if (cmd === "installed_packs") return Promise.resolve([]);
      return orig(cmd, args);
    };
    app = await mountApp(engine);
    await app.click(app.button(app.section("Profiles"), "Mia"));
    await afterDelay(app);
    await app.click(app.button(app.section("Routes"), "Practice"));
    await afterDelay(app);
    expectHubSettledOnAPack(app);
    await app.click(app.button(app.section("Practice modes"), "Pronunciation"));
    await afterDelay(app);

    const demoCalls = engine.appCalls().filter((c) => c.cmd === "pronunciation_demo");
    // Pre-fix this was a doomed request the engine answered 422.
    expect(demoCalls).toEqual([]);
    // And no contrast panel is pretended for a pack the device does not report.
    expect(document.querySelector('[aria-label="Pronunciation practice"]')).toBeNull();
  });

  it("still reads the contrast for a pack the device does report (the guard is not a blackout)", async () => {
    const engine = new LearnerEngine({
      profiles: [{ id: "nia", display_name: "Nia", active: JA }],
      installed: [JA],
    });
    app = await mountApp(engine);
    await app.click(app.button(app.section("Profiles"), "Nia"));
    await afterDelay(app);
    await app.click(app.button(app.section("Routes"), "Practice"));
    await afterDelay(app);
    expectHubSettledOnAPack(app);
    await app.click(app.button(app.section("Practice modes"), "Pronunciation"));
    await afterDelay(app);

    expect(engine.appCalls().filter((c) => c.cmd === "pronunciation_demo").length).toBe(1);
    // The panel carries the pack's own contrast instead of the empty state.
    const panel = app.section("Pronunciation practice");
    expect(panel.textContent).toContain("おばさん");
    expect([...document.querySelectorAll("p.empty")].map((p) => p.textContent ?? "")).not.toEqual(
      expect.arrayContaining([expect.stringContaining("declares no pronunciation contrasts")]),
    );
  });
});
