/**
 * U02 — changing the learning language refreshes the whole learner context.
 *
 * The review walked it as: install Russian, press Learn this, return to
 * Today, and start an old task — the header said Russian while the queue,
 * the goal and the open card were still Japanese, and the old card died
 * with "unknown practice target". The fix treats the switch as one
 * coordinated transition: drop every pack-scoped display, then re-run the
 * profile-entry reads under a generation guard. This journey opens a real
 * Russian task, switches to the other installed pack mid-task, and shows
 * the old task is gone, Today answers from the new pack, and the capability
 * probe re-runs exactly once per pack change — then switches back. Along the
 * way it pins U04: dictation targets come from the active pack's pool, so
 * the Russian leg compares against Cyrillic and no kana default survives.
 */
import { afterEach, describe, expect, it } from "vitest";
import { JA, RU, LearnerEngine, mountApp, type Mounted } from "./harness";

describe("a language change refreshes the learner context (U02)", () => {
  let app: Mounted;

  afterEach(async () => {
    await app?.unmount();
  });

  const count = (cmd: string) => app.engine.appCalls().filter((c) => c.cmd === cmd).length;

  it("opens a Russian task, switches to Japanese mid-task, switches back", async () => {
    const engine = new LearnerEngine({
      profiles: [{ id: "sam", display_name: "Sam", active: RU }],
      installed: [RU, JA],
    });
    app = await mountApp(engine);
    await app.click(app.button(app.section("Profiles"), "Sam"));

    // Today answers from the Russian pack; TODAY-SLIM-001's single frontier
    // affordance opens the session so a live old-pack card exists before
    // the switch.
    const home = app.section("Practice");
    // UI-HYGIENE-001: the learner-facing Today carries human words, never raw ids.
    expect(home.textContent).not.toMatch(/\bru\.(sent|lex|activity)\./);
    const beginBtn = app.button(home, "Start");
    if (!beginBtn) throw new Error("Russian Today offers no start affordance");
    await app.click(beginBtn);
    await app.settle();
    expect(engine.lastArgsFor("practice_task")?.contentId).toMatch(/^ru\./);

    // U04 leg: the dictation pool speaks the ACTIVE language. Under Russian
    // the comparison target is a Cyrillic sentence, not a kana default.
    await app.click(app.button(app.section("Routes"), "Practice"));
    await app.click(app.button(app.section("Practice modes"), "Speaking"));
    const ruDict = app.section("Dictation practice").querySelector("input") as HTMLInputElement;
    expect(ruDict.value).toContain("Посмотрите");

    // Settings → Language packs → Learn this (the other installed pack).
    await app.click(app.button(app.section("Routes"), "Settings"));
    const packs = app.section("Language packs");
    await app.click(app.button(packs, "Learn this"));

    // One coordinated transition: the native switch lands, then the
    // profile-entry reads re-run, so the plan, goal and probe all answer
    // for the NEW pack — and the open Russian card is gone, not submittable.
    expect(engine.lastArgsFor("switch_pack")).toEqual({ profileId: "sam", packId: JA });
    expect(count("home_state")).toBe(2);
    const today = app.section("Practice");
    expect(today.textContent).toContain("What to practice now");
    expect(app.text('[aria-label="Practice"] h1')).toBe("Hi Sam");
    // TODAY-SLIM-001 re-pin: "はじめまして" rode the retired plan rows'
    // pack surfaces. The surviving pack identity on Today is the single
    // frontier affordance pricing the NEW pack's plan (the JA fixture
    // schedules 2 activities, the RU one 5), and the session it opens
    // asks the engine for a JA task. Actual language-content identity is
    // pinned by the U04 dictation leg below.
    expect(today.textContent).toContain("Start · 2 activities");
    await app.click(app.button(today, "Start ·"));
    await app.settle();
    expect(engine.lastArgsFor("practice_task")?.contentId).toMatch(/^ja\./);
    await app.click(document.querySelector("[data-session-stop]")!);
    await app.settle();
    expect(today.textContent).not.toMatch(/\bru\.(sent|lex|activity)\./);

    // U04: no stale other-language target survives the switch. Re-entering
    // Speaking refetches, and the answer is the Japanese pool's sentence.
    await app.click(app.button(app.section("Routes"), "Practice"));
    await app.click(app.button(app.section("Practice modes"), "Speaking"));
    const jaDict = app.section("Dictation practice").querySelector("input") as HTMLInputElement;
    expect(jaDict.value).toBe("おばあさん");
    expect(jaDict.value).not.toContain("Посмотрите");
    expect(engine.appCalls().some((c) => c.cmd === "practice_submit")).toBe(false);

    // Capability probing is once per pack change, not per render: entry
    // answered once for Russian, the switch answered once for Japanese.
    expect(count("kanji_available")).toBe(2);
    expect(engine.lastArgsFor("kanji_available")).toEqual({ profileId: "sam" });

    // And back again without a restart: Russian answers Today once more.
    await app.click(app.button(app.section("Routes"), "Settings"));
    await app.click(app.button(app.section("Language packs"), "Learn this"));
    expect(engine.lastArgsFor("switch_pack")).toEqual({ profileId: "sam", packId: RU });
    expect(app.section("Practice").textContent).not.toMatch(/\bru\.(sent|lex|activity)\./);
    // Back leg of the identity re-pin: the RU plan rides the frontier pill
    // again — 5 activities, not the JA plan's 2.
    expect(app.section("Practice").textContent).toContain("Start · 5 activities");
    expect(count("kanji_available")).toBe(3);
    expect(count("home_state")).toBe(3);
  });

  it("a running session does not survive the language switch (sweep finding 15)", async () => {
    const engine = new LearnerEngine({
      profiles: [{ id: "dana", display_name: "Dana", active: JA }],
      installed: [JA, RU],
    });
    app = await mountApp(engine);
    await app.click(app.button(app.section("Profiles"), "Dana"));

    // A session over the Japanese plan is running: its queue items belong
    // to this pack, and answering them writes evidence for this pack.
    await app.click(app.button(app.section("Practice"), "Start ·"));
    await app.settle();
    expect(document.querySelector('[aria-label="Lesson"]')).toBeTruthy();

    // Mid-session, the learner switches to the other installed pack.
    await app.click(app.button(app.section("Routes"), "Settings"));
    await app.click(app.button(app.section("Language packs"), "Learn this"));
    expect(engine.lastArgsFor("switch_pack")).toEqual({ profileId: "dana", packId: RU });
    await app.settle();

    // The session belonged to the old pack: no in-progress panel, no
    // summary, and nothing to resume — the switchLearning comment's own
    // promise that "an old card can never submit against the new pack".
    expect(document.querySelector('[aria-label="Today\'s session"]')).toBeNull();
    expect(document.querySelector('[aria-label="Session summary"]')).toBeNull();
    expect(
      [...document.querySelectorAll("button")].some((b) =>
        (b.textContent ?? "").includes("Resume session"),
      ),
    ).toBe(false);
    // And no evidence was written for the abandoned Japanese items.
    expect(engine.appCalls().some((c) => c.cmd === "practice_submit")).toBe(false);
  });

  it("an in-flight budget change cannot strand the new pack on the old plan (sweep finding 22)", async () => {
    const engine = new LearnerEngine({
      profiles: [{ id: "dana", display_name: "Dana", active: JA }],
      installed: [JA, RU],
      delayOnce: ["practice_plan"],
    });
    app = await mountApp(engine);
    await app.click(app.button(app.section("Profiles"), "Dana"));

    // The budget change is dispatched, and its answer is deliberately
    // late (40 ms): the learner switches packs before it lands.
    await app.click(app.button(app.section("Practice"), "10 min"));
    await app.click(app.button(app.section("Routes"), "Settings"));
    await app.click(app.button(app.section("Language packs"), "Learn this"));
    await app.settle();
    expect(engine.lastArgsFor("switch_pack")).toEqual({ profileId: "dana", packId: RU });

    // Let the late plan answer arrive. The generation guard must drop
    // it: the plan on screen stays the one rebuilt for RU — the old
    // JA plan (kana surfaces) may never reappear over the new pack.
    await new Promise((r) => setTimeout(r, 150));
    await app.settle();
    // TODAY-SLIM-001: the plan rows are retired; the path carries the pack.
    // The guard stands: the old JA plan (kana surfaces) may never reappear
    // over the new pack — nothing in the path may be kana.
    const nodes = [...document.querySelectorAll(".path-node")].map((n) => n.textContent ?? "");
    expect(nodes.length).toBeGreaterThan(0);
    expect(nodes.join("\n")).not.toMatch(/[\u3040-\u30ff]/);
  });
});
