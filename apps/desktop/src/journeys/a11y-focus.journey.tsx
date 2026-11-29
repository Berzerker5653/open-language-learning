/**
 * A11Y-RUN-L1-REMEDIATION-001 (F-01) — every in-app navigation moves focus
 * into the new content.
 *
 * The owner's Orca pass (state/evidence/ACC-001/OWNER-PASS-2026-10-19.md)
 * found the screen reader silent on wizard steps, lesson pages, and
 * activity cards: only route changes moved focus, because the focus effect
 * in App.tsx returned early for every wizard step and knew nothing of the
 * lesson/card state. This is the mounted-interaction proof the task's
 * acceptance demands — real clicks, real focus assertions, not a static
 * render.
 */
import { afterEach, describe, expect, it } from "vitest";
import { LearnerEngine, RU, mountApp, type Mounted } from "./harness";

/** The focused element when — and only when — it is a heading inside the
 * main content area. */
function focusedHeading(): HTMLElement | null {
  const el = document.activeElement as HTMLElement | null;
  if (!el || el === document.body) return null;
  return el.matches("#main h1, #main h2") ? el : null;
}

describe("focus lands on the heading of every new screen (F-01)", () => {
  let app: Mounted;

  afterEach(async () => {
    await app?.unmount();
  });

  it("announces lesson arrival and activity cards with focus on their heading", async () => {
    const engine = new LearnerEngine({
      profiles: [{ id: "katya", display_name: "Katya", active: RU }],
      installed: [RU],
    });
    app = await mountApp(engine);
    await app.settle();

    // Entering the app is a navigation: the Today heading owns focus, not
    // the resume button that was just clicked.
    await app.click(app.button(app.section("Profiles"), "Katya"));
    await app.settle();
    expect(focusedHeading()?.textContent).toContain("Hi Katya");

    // Starting the session at the frontier lands on the lesson page: a
    // fresh h1 inside #main has focus. (The path and pill controls do not.)
    await app.click(app.button(app.section("Practice"), "Start"));
    await app.settle();
    const lessonHeading = focusedHeading();
    expect(lessonHeading, "no heading in #main had focus on lesson arrival").toBeTruthy();
    expect(lessonHeading?.tagName).toBe("H1");

    // Start practicing: the activity card's question heading is now the
    // focused landmark — the runner h2, and not the Start button clicked.
    await app.click(app.button(app.section("Lesson"), "Start practicing"));
    await app.settle();
    const firstCard = focusedHeading();
    expect(firstCard, "no heading in #main had focus on card arrival").toBeTruthy();
    expect(firstCard?.textContent?.trim()).toBe("What did you hear?");

    // Grading must NOT steal focus: the verdict arrives in a status
    // region (F-05) while focus stays parked on the card heading, so the
    // answer controls stay reachable.
    await app.click(
      app.button(app.section("Choices"), "Please sign the last page and check the annotations."),
    );
    await app.settle();
    expect(app.text('[aria-label="Practice"] [aria-live="polite"]')).toBe("Correct");
    expect(document.activeElement).toBe(firstCard);

    // The session's auto-advance is a navigation too: when the bridge
    // ends and the writing runner opens without a click, its question h2
    // takes focus — a screen reader announces the new card.
    await app.click(app.button(app.section("Practice"), "Continue to next activity"));
    await new Promise((r) => setTimeout(r, 1500));
    await app.settle();
    const cardHeading = focusedHeading();
    expect(
      cardHeading,
      "no heading in #main had focus when the next card auto-opened",
    ).toBeTruthy();
    expect(cardHeading?.textContent?.trim()).toBe("Fill in the blank");

    // Typed grading keeps the same contract: the verdict lands in the
    // status region while focus stays on the card heading.
    const answer = document.querySelector<HTMLInputElement>("#practice-answer");
    if (!answer) throw new Error("the writing stage rendered no typed input");
    await app.type(answer, "Подпишите");
    await app.click(app.button(app.section("Practice"), "Check"));
    await app.settle();
    expect(app.text('[aria-label="Practice"] [aria-live="polite"]')).toBe("Correct");
    expect(document.activeElement).toBe(cardHeading);

    // Leaving the session is another navigation: focus returns to the
    // Today heading, not the button just pressed.
    await app.click(document.querySelector("[data-session-stop]")!);
    await app.settle();
    expect(focusedHeading()?.textContent).toContain("Hi Katya");
  });

  it("announces onboarding step changes with focus on the step heading", async () => {
    const engine = new LearnerEngine({ profiles: [], installed: [] });
    app = await mountApp(engine);
    await app.settle();

    // The wizard's first step arrives focused — the old effect bailed out
    // for every step except "done" and nothing else ever focused a heading.
    expect(focusedHeading()?.textContent).toContain("Your data stays on this device");

    // Creating the profile moves the wizard to the pack step: a new step,
    // same route, still a navigation that must be announced.
    const name = document.querySelector<HTMLInputElement>("#profile-name");
    if (!name) throw new Error("the welcome step rendered no name field");
    await app.type(name, "Sam");
    await app.click(app.button(app.section("Onboarding"), "Create local profile"));
    await app.settle();
    expect(focusedHeading()?.textContent).toContain("Choose a language pack");
  });
});
