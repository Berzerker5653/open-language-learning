/**
 * Journey (d) — export, then restore: the learner's plan reads the same.
 *
 * The promise a backup makes is that the plan statement — how many activities,
 * how long, which words, what is next — survives the trip through the file.
 * This journey exports the live profile, reads the backup back through the
 * app's own "check this backup" control, restores it as a separate profile,
 * switches to it, and compares the sentences the learner is shown. Nothing is
 * compared against the fake's internals: the comparison is the text on screen.
 */
import { afterEach, describe, expect, it } from "vitest";
import { JA, LearnerEngine, mountApp, type Mounted } from "./harness";
import { counted } from "../settings";

/** The learner-facing plan statement, exactly as Home renders it.
 * TODAY-SLIM-001: the plan stack is gone — what the learner reads as "their
 * plan" is the start pill's scope, the path, and the next-goal sentence. */
function planStatement(): string[] {
  const pill = [...document.querySelectorAll("button")].find((b) =>
    (b.textContent ?? "").includes("Start"),
  );
  return [
    pill?.textContent?.trim() ?? "(no start affordance)",
    ...[...document.querySelectorAll(".path-node")].map((n) => n.textContent ?? ""),
    document.querySelector(".next-goal")?.textContent ?? "(no next goal)",
  ];
}

describe("export then restore (journey d)", () => {
  let app: Mounted;

  afterEach(async () => {
    await app?.unmount();
  });

  it("restores a backup as a new profile whose plan says the same thing", async () => {
    // A profile with a bit of history, so the backup has something to carry.
    const history = { events: 4, savedWords: 2, goals: 3 };
    app = await mountApp(
      new LearnerEngine({
        profiles: [
          {
            id: "dana",
            display_name: "Dana",
            active: JA,
            events: history.events,
            savedWords: history.savedWords,
            goals: history.goals,
          },
        ],
        installed: [JA],
      }),
    );
    await app.click(app.button(app.section("Profiles"), "Dana"));

    const before = planStatement();
    // TODAY-SLIM-001: no plan summary line — the frontier pill states the
    // scope, and the path nodes plus the next-goal sentence carry the words.
    expect(before[0]).toContain("2 activities");
    expect(before.join("\n")).toContain("Greet someone and say who you are");
    expect(before.join("\n")).toContain("Next up: Greet someone and say who you are");

    // Export from Settings; the app shows where the backup landed.
    await app.click(app.button(app.section("Routes"), "Settings"));
    await app.click(app.button(app.section("Settings"), "Export profile data"));
    expect(app.engine.argsFor("profile_export")).toEqual({ profileId: "dana" });
    const shown = app.text('[data-testid="settings-export-path"]');
    expect(shown).toContain("Export written to: /home/learner/.local/share/openlang/exports/");
    const backupPath = shown.replace("Export written to: ", "").trim();

    // Checking the backup is a separate act from restoring it, and what it
    // reports are the counts that came out of the file.
    const pathField = document.querySelector<HTMLInputElement>(
      '[data-testid="settings-restore-path"]',
    );
    if (!pathField) throw new Error("Settings rendered no restore-path field");
    await app.type(pathField, backupPath);
    await app.click(document.querySelector('[data-testid="settings-restore-check"]')!);
    const preview = document.querySelector('[data-testid="settings-restore-preview"]');
    if (!preview) throw new Error("checking the backup showed no preview");
    expect(preview.textContent).toContain("Dana");
    expect(preview.textContent).toContain("backup format version 2");
    // Each count is spelled once, via the UI's own agreement rule. The
    // harness derives two of them: one scheduled review per saved word,
    // and the one JA pack installed above.
    const counts = [
      counted(history.savedWords, "saved word"),
      counted(history.events, "recorded attempt"),
      counted(history.goals, "goal"),
      counted(history.savedWords, "scheduled review"),
      counted(1, "language pack"),
    ];
    for (const c of counts) expect(preview.textContent).toContain(c);

    // Restore: always a new profile, never a replacement of the one in use.
    await app.click(document.querySelector('[data-testid="settings-restore-confirm"]')!);
    expect(app.engine.lastArgsFor("profile_import")).toEqual({ path: backupPath, mode: "new" });
    expect(
      app.engine.appCalls().filter((c) => c.cmd === "profile_import" && c.args.mode !== "new"),
    ).toEqual([]);
    const restored = counts.slice(0, 4);
    expect(app.text('[data-testid="settings-restore-result"]')).toContain(
      `Restored as Dana. On this device now: ${restored.slice(0, -1).join(", ")}, and ${restored.at(-1)}.`,
    );

    // Switch to what was restored — same name, different profile.
    // UI-HYGIENE-001: the chooser renders cards; both Dans stay visible
    // (each carries recorded state), and the Continue button resumes one.
    await app.click(app.button(app.section("Settings"), "Switch profile…"));
    await app.click(app.button(app.section("Switch profile confirmation"), "Yes, switch profile"));
    const cards = [...document.querySelectorAll('[aria-label="Profiles"] .profile-card')];
    expect(cards.map((c) => c.querySelector(".profile-name")?.textContent)).toEqual([
      "Dana",
      "Dana",
    ]);
    const secondContinue = cards[1]?.querySelector("button.btn--primary");
    if (!secondContinue) throw new Error("the restored Dana offered no Continue button");
    await app.click(secondContinue);

    // The learner lands on a plan that reads exactly as the old one did.
    expect(app.engine.lastArgsFor("home_state")).toEqual({ profileId: "profile-2" });
    expect(planStatement()).toEqual(before);

    // The restored plan is live, not a transcript: TODAY-SLIM-001's single
    // frontier affordance starts the session, whose first activity opens the
    // pack's own encounter for the same content.
    await app.click(app.button(app.section("Practice"), "Start"));
    await app.settle();
    expect(app.section("Lesson").textContent).toContain("はじめまして");
    expect(app.engine.lastArgsFor("lesson_plan")).toEqual({
      profileId: "profile-2",
      contentId: "ja.lex.demo.hajimemashite",
    });
  });
});
