/**
 * RU-MODALITY-PRACTICE-001 — every declared RU modality is served by its
 * named runner, and speaking stays formative end to end.
 *
 * The learner works the RU style-register unit through the ONE frontier
 * start affordance (TODAY-SLIM-001): the pill opens a session whose first
 * activity carries the authored lesson card, and the runner verbs that used
 * to sit on the retired plan rows now ride the inter-activity bridges
 * ("Next: Write it" — sessionBridgeLabel reads the same
 * RUNNABLE_MODALITIES table). The
 * lesson names the runner behind each of unit 818's five declared stages —
 * the real set from languages/ru-RU/curriculum/units/
 * 818-b2j-style-revision.yaml, every one runnable — listening plays the
 * pack's own reference audio (media/manifest.jsonl, model-output) and
 * answers with the pack's glosses, writing types a cloze, and speaking
 * opens a guided card with no submit, no verdict, and no score. The spoken
 * check answers with the engine's own abstention — this machine has no
 * speech aligner — never a match verdict, and the recording never reaches
 * `practice_submit`: the call log and the plan text prove nothing was
 * scored. The only thing replaced is the engine under the IPC boundary;
 * the harness answers mirror lib.rs.
 */
import { afterEach, describe, expect, it } from "vitest";
import { RUNNER_LABEL } from "../lesson";
import {
  RU,
  LearnerEngine,
  grantMicrophone,
  mountApp,
  trackAudioPlayback,
  wavFacts,
  type Mounted,
} from "./harness";

/** The sentence the speaking stage shows (ru.sent.b2.j3, unit 818). */
const RU_SENTENCE = "Перед отправкой письма сверьте цифры: опечатка меняет смысл.";

/** TODAY-SLIM-001: the per-activity plan rows are retired — the frontier
 * pill is the one start affordance, and the session carries the learner
 * through the plan in order. These are the session's own legs. */
async function continueSession(app: Mounted, nextVerb: string): Promise<HTMLElement> {
  await app.click(app.button(app.section("Practice"), "Continue to next activity"));
  await app.settle();
  const bridge = document.querySelector('[data-testid="session-bridge"]');
  if (!bridge) throw new Error("the session advanced without showing a bridge");
  expect(bridge.textContent).toContain(`Next: ${nextVerb}`);
  // The bridge is a transition, not a gate: the runner opens on its own.
  await new Promise((r) => setTimeout(r, 1500));
  await app.settle();
  expect(document.querySelector('[data-testid="session-bridge"]')).toBeNull();
  expect(document.querySelector('[aria-label="Lesson"]')).toBeNull();
  return app.section("Practice");
}

describe("RU modalities are served by their named runners (RU-MODALITY-PRACTICE-001)", () => {
  let app: Mounted;

  afterEach(async () => {
    await app?.unmount();
  });

  it("runs encounter, listening, writing, and guided-speaking honestly", async () => {
    grantMicrophone();
    const engine = new LearnerEngine({
      profiles: [{ id: "katya", display_name: "Katya", active: RU, micEnabled: true }],
      installed: [RU],
    });
    app = await mountApp(engine);
    await app.click(app.button(app.section("Profiles"), "Katya"));

    // Home: the plan is startable through the ONE frontier affordance, and
    // its scope names every scheduled activity — the review rows included,
    // so every RU modality the plan schedules has a runner (the inert
    // "no practice runner" row stays a measured ja-JP fact: the summary
    // below says so out loud when the count is ever non-zero).
    expect(app.text('[aria-label="Practice"] h1')).toBe("Hi Katya");
    const pill = app.button(app.section("Practice"), "Start");
    expect(pill.textContent).toContain("5 activities");
    // The verb names of RUNNABLE_MODALITIES are pinned where the learner
    // still reads them: the session's inter-activity bridges, asserted at
    // each continue below ("Next: Write it" / "Next: Say it aloud").

    // The authored lesson names the runner that serves each of unit 818's
    // five declared stages — the pair-level coverage the lesson view reads
    // straight off the engine's `activity_runner` table.
    await app.click(pill);
    await app.settle();
    expect(engine.lastArgsFor("lesson_plan")).toMatchObject({ contentId: "ru.sent.b2.j2" });
    const lesson = app.section("Lesson");
    expect(lesson.querySelector("h1")?.textContent).toBe("Повтор: правка и отправка");
    expect(lesson.textContent).toContain(
      "Посмотрите, пожалуйста, третий абзац и исправьте ошибку.",
    );
    for (const [stage, runner] of [
      ["ru.activity.b2.u818-grammar", "encounter"],
      ["ru.activity.b2.u818-cloze", "cloze"],
      ["ru.activity.b2.u818-write", "typed"],
      ["ru.activity.b2.u818-listen", "comprehension-listening"],
      ["ru.activity.b2.u818-speak", "guided-speaking"],
    ] as [string, string][]) {
      const el = lesson.querySelector(`[data-stage="${stage}"]`);
      if (!el) throw new Error(`the lesson rendered no stage "${stage}"`);
      expect(el.getAttribute("data-runner")).toBe(runner);
      expect(el.textContent).toContain(RUNNER_LABEL[runner] ?? "More practice follows.");
    }
    // The grammar encounter teaches with the pack's own concept rows, not
    // an explanation the app invents.
    expect(lesson.textContent).toContain("Вы-form commands: -ите imperatives");
    expect(lesson.textContent).toContain("Prefixed result nouns:");

    // The listening stage: the comprehension-listening runner offers the
    // pack's glosses as choices, with the transcript hidden, and plays the
    // reference recording the pack's media manifest declares for the item.
    const plays = trackAudioPlayback();
    await app.click(app.button(lesson, "Start practicing"));
    const listening = app.section("Practice");
    expect(listening.querySelector("h2")?.textContent).toBe("What did you hear?");
    expect(listening.textContent).toContain("synthesized voice (model output)");
    await app.click(app.button(listening, "Play"));
    expect(plays()).toBeGreaterThan(0);
    expect(listening.textContent).not.toContain("сверьте цифры");
    await app.click(
      app.button(app.section("Choices"), "Please sign the last page and check the annotations."),
    );
    expect(app.text('[aria-label="Practice"] [aria-live="polite"]')).toBe("Correct");
    const listeningSubmit = engine.lastArgsFor("practice_submit");
    expect(listeningSubmit).toMatchObject({
      contentId: "ru.sent.b2.j2",
      modality: "comprehension-listening",
    });

    // The writing stage: the session advances itself — the bridge names the
    // runner verb that used to sit on the plan row — the typed cloze,
    // target blanked, choices absent.
    const writing = await continueSession(app, "Write it");
    expect(writing.querySelector("h2")?.textContent).toBe("Fill in the blank");
    expect(writing.textContent).toContain("______, пожалуйста, последнюю страницу");
    expect(writing.querySelector('[aria-label="Choices"]')).toBeNull();
    const answer = document.querySelector<HTMLInputElement>("#practice-answer");
    if (!answer) throw new Error("the writing stage rendered no typed input");
    await app.type(answer, "Подпишите");
    await app.click(app.button(writing, "Check"));
    expect(app.text('[aria-label="Practice"] [aria-live="polite"]')).toBe("Correct");
    expect(engine.lastArgsFor("practice_submit")).toMatchObject({
      contentId: "ru.sent.b2.j2",
      modality: "production-writing",
    });

    // The speaking stage: the guided-speaking card, reached the same way.
    const speaking = await continueSession(app, "Say it aloud");

    // The declared sentence, with the pack's own reference audio offered —
    // and no submit, no verdict, no score.
    expect(speaking.querySelector("h2")?.textContent).toBe("Say the sentence aloud");
    expect(speaking.textContent).toContain(RU_SENTENCE);
    expect(app.button(speaking, "Play the sentence")).toBeTruthy();
    expect(speaking.querySelector('[aria-label="Choices"]')).toBeNull();
    const labels = [...speaking.querySelectorAll("button")].map((b) =>
      (b.textContent ?? "").trim(),
    );
    expect(labels).not.toContain("Check");
    expect(speaking.querySelector(".verdict")).toBeNull();
    expect((speaking.querySelector('[aria-live="polite"]')?.textContent ?? "").trim()).toBe("");
    expect(speaking.textContent).not.toContain("Correct");
    expect(speaking.textContent).not.toMatch(/\d+\s*\/\s*\d+|\d+\s*%/);

    // Speak along for real: the shipped capture path records, and the clip
    // goes to dictation_check with the card's own surface as the target.
    await app.click(app.button(speaking, "Record yourself"));
    await app.settle();
    await app.click(app.button(speaking, "Stop"));

    const check = engine.lastArgsFor("dictation_check");
    const attempt = (check?.attempt ?? {}) as Record<string, unknown>;
    expect(attempt.pack_id).toBe(RU);
    expect(attempt.target_text).toBe(RU_SENTENCE);
    // Sweep finding 23 (2026-10-26): this header claims the shipped
    // capture path recorded, so the payload must decode as that
    // recording — a real 48 kHz mono WAV of whole capture frames, not
    // just a non-empty string.
    expect(wavFacts(attempt.wav_b64)).toEqual({ sampleRate: 48000, frames: 1 });

    // The card answers with the abstention, naming the missing capability —
    // this machine has no speech aligner — and never a match verdict.
    const notice = speaking.querySelector('[data-testid="speak-check"]');
    if (!notice) throw new Error("the guided card rendered no spoken-check notice");
    expect(notice.textContent).toContain("abstained");
    expect(notice.textContent).toContain("aligner-unavailable");
    expect(notice.textContent).not.toMatch(/matched|not quite|correct|wrong/i);
    expect(speaking.querySelector(".verdict")).toBeNull();
    expect(speaking.textContent).toContain(
      "Speaking practice is formative: it is not scored, and it never counts toward mastery.",
    );

    // Across the whole speaking stage the app never sent a practice_submit
    // for it. TODAY-SLIM-001: the guided card is formative and owns no
    // advance control — the learner leaves through the session's own exit,
    // and the summary counts what actually ran: the speak activity was
    // opened, never submitted, so it is honestly not a done activity.
    expect(
      engine
        .appCalls()
        .filter((c) => c.cmd === "practice_submit" && c.args.modality === "production-speaking"),
    ).toHaveLength(0);
    const stop = document.querySelector("[data-session-stop]");
    if (!stop) throw new Error("a running session rendered no stop control");
    await app.click(stop);
    await app.settle();
    const summary = app.section("Session summary");
    expect(summary.textContent).toContain("Session stopped after 2 of 5 activities.");
    // Every RU row this build can run — the two review rows included: the
    // summary names none as missing a practice screen.
    expect(summary.textContent).not.toContain("no practice screen");
  });
});
