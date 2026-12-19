/**
 * G4-EXPLAIN-001 behavior pins (red-first per behavior; all against a fake
 * inv — the suite performs zero real network calls, and the Rust side pins
 * the provider round trip against a local mock HTTP server).
 *
 * EXPLAIN-PACK-001 adds the pack-authored-first layer: the same whitelist
 * contract, plus the offline pack path and the deterministic composition
 * pinned below (`composePackExplain`).
 */
import { describe, expect, it } from "vitest";
import {
  EXPLAIN_ALLOWED_COMMANDS,
  composePackExplain,
  explainDirection,
  runExplainConsentAccept,
  runExplainConsentDecline,
  runExplainPress,
  type ExplainDeps,
  type ExplainSettingsView,
  type PackExplainContent,
  type PackExplainContext,
} from "./explain-wiring";

function fakeInv(
  overrides: Partial<Record<string, (args?: Record<string, unknown>) => Promise<unknown>>> = {},
  settings: Partial<ExplainSettingsView> = {},
  pack: { content?: PackExplainContent | null; reject?: boolean } = {},
) {
  const calls: { cmd: string; args?: Record<string, unknown> }[] = [];
  const base: Record<string, (args?: Record<string, unknown>) => Promise<unknown>> = {
    explain_settings: () =>
      Promise.resolve({
        ai_enabled: true,
        ai_base_url: "http://127.0.0.1:4321/v1",
        ai_model: "tester",
        consent_granted: true,
        ...settings,
      }),
    set_explain_consent: () => Promise.resolve({ ok: true }),
    explain_card: () => Promise.resolve("“привет” means hello."),
    // EXPLAIN-PACK-001: the offline pack resolver. A test that does not ask
    // for it never reaches it (the pack path is gated on graded pack
    // context); when reached without a configured answer it refuses, which
    // is itself the honest fall-through.
    explain_pack_content: () =>
      pack.reject
        ? Promise.reject(new Error("no active language pack"))
        : Promise.resolve(pack.content ?? null),
  };
  const inv = (cmd: string, args?: Record<string, unknown>) => {
    calls.push({ cmd, args });
    const fn = overrides[cmd] ?? base[cmd];
    if (!fn) return Promise.reject(new Error(`unwhitelisted command ${cmd}`));
    return fn(args);
  };
  return { inv, calls };
}

function deps(inv: ExplainDeps["inv"], patch: Partial<ExplainDeps> = {}): ExplainDeps {
  return { inv, profileId: "p-1", cardText: "привет", l1: "en", l2: "ru", ...patch };
}

describe("G4-EXPLAIN-001 explain wiring", () => {
  it("core app unchanged with the provider disabled: honest unavailable, zero provider calls", async () => {
    const { inv, calls } = fakeInv(undefined, { ai_enabled: false });
    const status = await runExplainPress(deps(inv));
    expect(status.kind).toBe("unavailable");
    expect(calls.map((c) => c.cmd)).toEqual(["explain_settings"]);
    expect(calls.some((c) => c.cmd === "explain_card")).toBe(false);
  });

  it("an empty base URL is an honest unavailable state with zero provider calls", async () => {
    const { inv, calls } = fakeInv(undefined, { ai_base_url: "  " });
    const status = await runExplainPress(deps(inv));
    expect(status.kind).toBe("unavailable");
    expect(calls.some((c) => c.cmd === "explain_card")).toBe(false);
  });

  it("the first explain consent-gates: nothing is sent before the learner accepts", async () => {
    const { inv, calls } = fakeInv(undefined, { consent_granted: false });
    const status = await runExplainPress(deps(inv));
    expect(status.kind).toBe("consent");
    // The defining invariant of the consent gate: NO provider call happened.
    expect(calls.map((c) => c.cmd)).toEqual(["explain_settings"]);
  });

  it("accepting consent stores it first, then runs exactly one provider request", async () => {
    const { inv, calls } = fakeInv(undefined, { consent_granted: false });
    const status = await runExplainConsentAccept(deps(inv));
    expect(status.kind).toBe("ready");
    if (status.kind === "ready") expect(status.text).toContain("hello");
    expect(calls.map((c) => c.cmd)).toEqual(["set_explain_consent", "explain_card"]);
    expect(calls[0]?.args).toEqual({ profileId: "p-1", granted: true });
    expect(calls[1]?.args).toEqual({ profileId: "p-1", cardText: "привет", l1: "en", l2: "ru" });
  });

  it("declining consent sends nothing and writes nothing", async () => {
    const { calls } = fakeInv(undefined, { consent_granted: false });
    const status = runExplainConsentDecline();
    expect(status.kind).toBe("idle");
    expect(calls).toEqual([]);
  });

  it("a revoked consent is honored on the very next press (settings are re-read)", async () => {
    // Same press path; the settings read now says revoked.
    const { inv, calls } = fakeInv(undefined, { consent_granted: false });
    const status = await runExplainPress(deps(inv));
    expect(status.kind).toBe("consent");
    expect(calls.some((c) => c.cmd === "explain_card")).toBe(false);
  });

  it("a failed provider call is an honest unavailable state, never a verdict", async () => {
    const { inv, calls } = fakeInv({
      explain_card: () => Promise.reject(new Error("the explanation endpoint is unreachable")),
    });
    const status = await runExplainPress(deps(inv));
    expect(status.kind).toBe("unavailable");
    if (status.kind === "unavailable") {
      expect(status.notice).toContain("unreachable");
      expect(status.notice.toLowerCase()).not.toContain("grade");
    }
    expect(calls.map((c) => c.cmd)).toEqual(["explain_settings", "explain_card"]);
  });

  it("an empty explanation text is treated as a failure, not a blank panel", async () => {
    const { inv } = fakeInv({ explain_card: () => Promise.resolve("   ") });
    const status = await runExplainPress(deps(inv));
    expect(status.kind).toBe("unavailable");
  });

  it("CONTRACT: the whole consent→explain flow writes nothing outside the explain whitelist", async () => {
    // The zero-mastery-path pin: every command the explain path ever
    // invokes must be inside EXPLAIN_ALLOWED_COMMANDS. Scheduler, progress,
    // mastery, practice, and error-ledger commands are all outside it, so
    // this pin fails the moment the explain path reaches for one.
    const { inv, calls } = fakeInv(undefined, { consent_granted: false });
    const pressed = await runExplainPress(deps(inv));
    expect(pressed.kind).toBe("consent");
    const accepted = await runExplainConsentAccept(deps(inv));
    expect(accepted.kind).toBe("ready");
    const seen = new Set(calls.map((c) => c.cmd));
    for (const cmd of seen) {
      expect(EXPLAIN_ALLOWED_COMMANDS).toContain(cmd);
    }
    // And the write-shaped commands the app actually owns must be absent.
    for (const forbidden of [
      "practice_submit",
      "save_scheduler_state",
      "record_mastery_snapshot",
      "record_error",
      "add_mined",
      "record_word_lookup",
    ]) {
      expect(calls.map((c) => c.cmd)).not.toContain(forbidden);
    }
  });

  it("the consent notice names the learning direction", () => {
    expect(explainDirection({ l1: "en", l2: "ru" })).toBe("en → ru");
  });
});

// ---------------------------------------------------------------------------
// EXPLAIN-PACK-001: pack-authored content first, AI stays optional fallback.
// The pack path is post-attempt only (an ungraded multiple-choice card would
// otherwise spell its own answer key) and fully offline: no settings read,
// no consent, no network — pinned by the exact command sequences below.
// ---------------------------------------------------------------------------

function packContent(patch: Partial<PackExplainContent> = {}): PackExplainContent {
  return {
    known: true,
    kind: "lexicon",
    explanation: null,
    surface: null,
    gloss: null,
    mnemonic: null,
    sound: null,
    description: null,
    picked: null,
    ...patch,
  };
}

function packCtx(patch: Partial<PackExplainContext> = {}): PackExplainContext {
  return {
    itemId: "ru.lex.food.hleb#recall-meaning",
    graded: true,
    correct: false,
    picked: null,
    correctChoice: "",
    surfaceHidden: false,
    typed: false,
    ...patch,
  };
}

describe("EXPLAIN-PACK-001 pack-authored explain path", () => {
  it("a graded wrong answer renders pack content with AI off: one resolver call, zero AI calls", async () => {
    const { inv, calls } = fakeInv(
      undefined,
      { ai_enabled: false },
      {
        content: packContent({
          surface: "хлеб",
          gloss: "bread",
          picked: { surface: "молоко", gloss: "milk", matched_as: "gloss" },
        }),
      },
    );
    const status = await runExplainPress(
      deps(inv, { pack: packCtx({ picked: "milk", correctChoice: "bread" }) }),
    );
    expect(status.kind).toBe("ready");
    if (status.kind === "ready") {
      expect(status.source).toBe("pack");
      expect(status.text).toContain("bread");
      expect(status.text).toContain("milk");
    }
    // Fully offline: the resolver is the ONLY command — no settings read,
    // no consent, no provider call.
    expect(calls.map((c) => c.cmd)).toEqual(["explain_pack_content"]);
    expect(calls[0]?.args).toEqual({
      profileId: "p-1",
      itemId: "ru.lex.food.hleb#recall-meaning",
      picked: "milk",
    });
  });

  it("an authored explanation renders verbatim and beats every composed line", async () => {
    const authored =
      "Хлеб means bread — the loaf you spread butter on. It is not молоко (milk): if your pick was a drink, you answered a different word.";
    const { inv, calls } = fakeInv(
      undefined,
      { ai_enabled: false },
      {
        content: packContent({
          explanation: authored,
          surface: "хлеб",
          gloss: "bread",
          picked: { surface: "молоко", gloss: "milk", matched_as: "gloss" },
        }),
      },
    );
    const status = await runExplainPress(
      deps(inv, { pack: packCtx({ picked: "milk", correctChoice: "bread" }) }),
    );
    expect(status.kind).toBe("ready");
    if (status.kind === "ready") expect(status.text).toBe(authored);
    expect(calls.map((c) => c.cmd)).toEqual(["explain_pack_content"]);
  });

  it("pack-authored wins when the AI provider is configured too (no provider call)", async () => {
    const { inv, calls } = fakeInv(
      undefined,
      { ai_enabled: true, consent_granted: true },
      { content: packContent({ surface: "хлеб", gloss: "bread" }) },
    );
    const status = await runExplainPress(
      deps(inv, { pack: packCtx({ correct: true, correctChoice: "хлеб" }) }),
    );
    expect(status.kind).toBe("ready");
    if (status.kind === "ready") expect(status.source).toBe("pack");
    expect(calls.map((c) => c.cmd)).toEqual(["explain_pack_content"]);
  });

  it("an item the pack does not carry falls through to the unchanged G4 AI path", async () => {
    const { inv, calls } = fakeInv(
      undefined,
      { consent_granted: true },
      { content: packContent({ known: false }) },
    );
    const status = await runExplainPress(
      deps(inv, { pack: packCtx({ correct: true, correctChoice: "bread" }) }),
    );
    expect(status.kind).toBe("ready");
    if (status.kind === "ready") expect(status.source).toBeUndefined();
    expect(calls.map((c) => c.cmd)).toEqual([
      "explain_pack_content",
      "explain_settings",
      "explain_card",
    ]);
  });

  it("a failing pack resolver falls through to the AI path, never to a dead panel", async () => {
    const { inv, calls } = fakeInv(undefined, { consent_granted: true }, { reject: true });
    const status = await runExplainPress(
      deps(inv, { pack: packCtx({ correct: true, correctChoice: "bread" }) }),
    );
    expect(status.kind).toBe("ready");
    expect(calls.map((c) => c.cmd)).toEqual([
      "explain_pack_content",
      "explain_settings",
      "explain_card",
    ]);
  });

  it("an ungraded card keeps the exact G4 behavior: the pack path never runs", async () => {
    const { inv, calls } = fakeInv(undefined, { ai_enabled: false }, { content: packContent() });
    const status = await runExplainPress(
      deps(inv, { pack: packCtx({ graded: false, picked: "milk", correctChoice: "bread" }) }),
    );
    expect(status.kind).toBe("unavailable");
    expect(calls.map((c) => c.cmd)).toEqual(["explain_settings"]);
  });

  it("a pack item with no authored content at all falls through to the AI path", async () => {
    const { inv, calls } = fakeInv(
      undefined,
      { ai_enabled: false },
      { content: packContent({ kind: "contrast" }) },
    );
    const status = await runExplainPress(
      deps(inv, { pack: packCtx({ correct: true, correctChoice: "ж" }) }),
    );
    expect(status.kind).toBe("unavailable");
    expect(calls.map((c) => c.cmd)).toEqual(["explain_pack_content", "explain_settings"]);
  });

  it("CONTRACT: the pack path stays inside the explain whitelist and touches no write command", async () => {
    const { inv, calls } = fakeInv(
      undefined,
      { ai_enabled: false },
      { content: packContent({ surface: "хлеб", gloss: "bread" }) },
    );
    await runExplainPress(deps(inv, { pack: packCtx({ correct: true, correctChoice: "хлеб" }) }));
    for (const c of calls) {
      expect(EXPLAIN_ALLOWED_COMMANDS).toContain(c.cmd);
    }
    for (const forbidden of [
      "practice_submit",
      "save_scheduler_state",
      "record_mastery_snapshot",
      "record_error",
      "add_mined",
      "record_word_lookup",
      "explain_settings",
      "explain_card",
    ]) {
      expect(calls.map((c) => c.cmd)).not.toContain(forbidden);
    }
  });
});

describe("EXPLAIN-PACK-001 pack composition (deterministic, pack content only)", () => {
  it("wrong answer forward: names the answer, then what the wrong pick belongs to", () => {
    const text = composePackExplain(
      packContent({
        surface: "хлеб",
        gloss: "bread",
        picked: { surface: "молоко", gloss: "milk", matched_as: "gloss" },
      }),
      packCtx({ picked: "milk", correctChoice: "bread" }),
    );
    expect(text).toBe(
      "The right answer is “bread” — the meaning of хлеб. Your pick, “milk”, is the meaning of молоко — a different item.",
    );
  });

  it("wrong answer reverse: the surface answer carries its gloss, the pick carries its meaning", () => {
    const text = composePackExplain(
      packContent({
        surface: "хлеб",
        gloss: "bread",
        picked: { surface: "молоко", gloss: "milk", matched_as: "surface" },
      }),
      packCtx({ picked: "молоко", correctChoice: "хлеб" }),
    );
    expect(text).toBe(
      "The right answer is хлеб — bread. Your pick, молоко, means milk — a different item.",
    );
  });

  it("an unresolved wrong pick is honestly generic, never invented", () => {
    const text = composePackExplain(
      packContent({ surface: "хлеб", gloss: "bread" }),
      packCtx({ picked: "что-то", correctChoice: "bread" }),
    );
    expect(text).toBe(
      "The right answer is “bread” — the meaning of хлеб. Your pick does not match this card.",
    );
  });

  it("a typed wrong answer never echoes the draft back as a pick", () => {
    const text = composePackExplain(
      packContent({ surface: "хлеб", gloss: "bread" }),
      packCtx({ picked: "хлéб", correctChoice: "хлеб", typed: true }),
    );
    expect(text).toBe("The right answer is хлеб — bread. Your answer does not match this card.");
  });

  it("a hidden transcript (listening) never renders any target-side string", () => {
    const text = composePackExplain(
      packContent({
        kind: "sentence",
        surface: "Добро пожаловать!",
        gloss: "Welcome!",
        picked: { surface: "Пока!", gloss: "Bye!", matched_as: "gloss" },
      }),
      packCtx({ picked: "Bye!", correctChoice: "Welcome!", surfaceHidden: true }),
    );
    expect(text).toBe(
      "The right answer is “Welcome!”. Your pick, “Bye!”, is the meaning of a different item.",
    );
    expect(text).not.toContain("Добро");
    expect(text).not.toContain("Пока");
  });

  it("an orthography sound pick is named as a sound, not a meaning", () => {
    const text = composePackExplain(
      packContent({
        kind: "orthography",
        surface: "а",
        sound: "a",
        mnemonic: "Friendly letter: sounds like the a in father.",
        picked: { surface: "о", sound: "o", matched_as: "sound" },
      }),
      packCtx({ picked: "o", correctChoice: "a" }),
    );
    expect(text).toBe("The right answer is a. Your pick, “o”, is a different letter's sound.");
  });

  it("a contrast wrong pick is a different option here, with no invented phonology", () => {
    const text = composePackExplain(
      packContent({
        kind: "contrast",
        description: "voiceless vs voiced",
        picked: { matched_as: null },
      }),
      packCtx({ picked: "ш", correctChoice: "ж" }),
    );
    expect(text).toBe("The right answer is ж. Your pick, ш, is a different option here.");
    expect(text).not.toContain("voiceless");
  });

  it("a correct answer reinforces with the authored explanation or the meaning line", () => {
    expect(
      composePackExplain(
        packContent({ surface: "хлеб", gloss: "bread", explanation: "Хлеб means bread." }),
        packCtx({ correct: true, correctChoice: "bread" }),
      ),
    ).toBe("Хлеб means bread.");
    expect(
      composePackExplain(
        packContent({ surface: "хлеб", gloss: "bread" }),
        packCtx({ correct: true, correctChoice: "bread" }),
      ),
    ).toBe("хлеб means bread.");
  });

  it("a letter's mnemonic is the correct-answer reinforcement at letter stage", () => {
    const text = composePackExplain(
      packContent({
        kind: "orthography",
        surface: "а",
        sound: "a",
        mnemonic: "Friendly letter: sounds like the a in father.",
      }),
      packCtx({ correct: true, correctChoice: "а" }),
    );
    expect(text).toBe("Friendly letter: sounds like the a in father.");
  });

  it("ungraded and unknown items compose nothing (the caller falls through)", () => {
    expect(
      composePackExplain(packContent({ gloss: "bread" }), packCtx({ graded: false })),
    ).toBeNull();
    expect(composePackExplain(packContent({ known: false }), packCtx())).toBeNull();
  });
});
