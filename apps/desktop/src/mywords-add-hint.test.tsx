// @vitest-environment happy-dom
/**
 * UX-ADDFORM-FEEDBACK-001 — the disabled "Add to my words" submit must not be
 * a silent dead end (adversarial-UX 2026-11-29/30: a first-timer presses it
 * with an empty required field and the app does nothing at all).
 *
 * The contract this pins:
 * 1. A pointer press on the disabled submit's row (where the browser hands the
 *    event to the wrapper, exactly what WebKitGTK does) reveals an inline
 *    `role="status"` hint naming the missing field — no page reload, no toast.
 * 2. The required input gains aria-describedby pointing at the hint while it
 *    is shown.
 * 3. Typing a word clears the hint; the enabled submit then adds normally
 *    (measured through a draft-holding host, the shape App wires).
 * 4. Pressing the row while the surface field already has text never shows
 *    the hint.
 * 5. An Enter that only confirms an IME composition (isComposing) is not a
 *    submit attempt and never shows the hint (S-D1 pin from
 *    REVIEW-UX-ADDFORM-FEEDBACK-001).
 */
import { afterEach, describe, expect, it } from "vitest";
import { act } from "react";
import { createRoot, type Root } from "react-dom/client";
import { useState } from "react";
import { MyWordsPanel, type MineDraft, type MineItem } from "./words";

(globalThis as Record<string, unknown>).IS_REACT_ACT_ENVIRONMENT = true;

const DAY = 86_400_000;
function item(over: Partial<MineItem> & { id: string; due_at: string | null }): MineItem {
  return {
    surface: "дом",
    reading: null,
    gloss: "house; home",
    source_citation: "ru.lesson.first",
    created_at: "2026-11-20T00:00:00Z",
    context_sentence_id: null,
    context_sentence: null,
    ...over,
  };
}

const emptyDraft: MineDraft = { surface: "", reading: "", gloss: "", source: "" };

// The shape App wires: the draft is the panel's prop, so typing must round
// through a stateful host for the submit to enable — the same dance the real
// app performs.
let addCalls = 0;
function Host({ initial }: { initial: MineDraft }) {
  const [draft, setDraft] = useState(initial);
  return (
    <MyWordsPanel
      {...{
        items: [item({ id: "a", due_at: new Date(Date.now() + 3 * DAY).toISOString() })],
        review: null,
        error: null,
        notice: null,
        draft,
        onDraftChange: (field: keyof MineDraft, value: string) =>
          setDraft((d) => ({ ...d, [field]: value })),
        onAdd: () => {
          addCalls += 1;
          setDraft(emptyDraft);
        },
        onRemove: () => undefined,
        onGrade: () => undefined,
        onReviewNow: () => undefined,
        onStartNewReview: () => undefined,
        onStartReview: () => undefined,
        onReveal: () => undefined,
      }}
    />
  );
}

describe("add form: disabled submit is explained, never silent", () => {
  let root: Root | null = null;
  let host: HTMLElement | null = null;

  const mount = (initial: MineDraft) => {
    host = document.createElement("div");
    document.body.appendChild(host);
    root = createRoot(host);
    act(() => {
      root!.render(<Host initial={initial} />);
    });
    // open the disclosure so the form is interactive
    act(() => {
      host!.querySelector<HTMLButtonElement>(".add-word-toggle")!.click();
    });
    return host;
  };
  afterEach(() => {
    act(() => root?.unmount());
    root = null;
    host?.remove();
    host = null;
    addCalls = 0;
  });

  const submitRow = (h: HTMLElement) => {
    const btn = [...h.querySelectorAll("button")].find(
      (b) => (b.textContent ?? "").trim() === "Add to my words",
    )!;
    return btn.parentElement as HTMLElement;
  };
  const hint = (h: HTMLElement) =>
    [...h.querySelectorAll('[role="status"]')]
      .map((el) => (el.textContent ?? "").trim())
      .filter((t) => /enter a word/i.test(t));
  const poke = (h: HTMLElement) => {
    act(() => {
      submitRow(h).dispatchEvent(new Event("pointerdown", { bubbles: true, cancelable: true }));
    });
  };
  const typeSurface = (h: HTMLElement, value: string) => {
    const el = h.querySelector<HTMLInputElement>("#mine-surface")!;
    act(() => {
      Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, "value")!.set!.call(el, value);
      el.dispatchEvent(new Event("input", { bubbles: true }));
    });
  };

  it("explains itself when poked with the required field empty", () => {
    const h = mount(emptyDraft);
    expect(hint(h), "no hint before the press").toHaveLength(0);
    poke(h);
    expect(hint(h), "the press names what is missing").toEqual(["Enter a word or phrase first."]);
    const surface = h.querySelector("#mine-surface")!;
    expect(surface.getAttribute("aria-describedby"), "AT ties the hint to the field").toBe(
      "mine-surface-hint",
    );
  });

  it("explains itself on an Enter keypress with the required field empty", () => {
    // The contract's other half: Enter in a field of a form whose submit is
    // disabled is the keypress twin of the silent press. A first-timer who
    // only ever hits Enter must hear about the missing field too.
    const h = mount({ ...emptyDraft, source: "ru.lesson.first" });
    const source = h.querySelector<HTMLInputElement>("#mine-source")!;
    expect(hint(h)).toHaveLength(0);
    act(() => {
      source.dispatchEvent(
        new KeyboardEvent("keydown", { key: "Enter", bubbles: true, cancelable: true }),
      );
    });
    expect(hint(h), "Enter from a sibling field names the missing field").toEqual([
      "Enter a word or phrase first.",
    ]);
  });

  it("stays quiet when the required field already has text", () => {
    const h = mount({ ...emptyDraft, surface: "кофе" });
    poke(h);
    expect(hint(h)).toHaveLength(0);
  });

  it("treats an IME-confirm Enter as not a submit attempt", () => {
    // S-D1 (REVIEW-UX-ADDFORM-FEEDBACK-001): the guard's other half — an
    // Enter that only confirms an IME composition must not be read as a
    // submit attempt, so the empty-field hint must stay hidden.
    const h = mount({ ...emptyDraft, source: "ru.lesson.first" });
    const surface = h.querySelector<HTMLInputElement>("#mine-surface")!;
    expect(hint(h)).toHaveLength(0);
    act(() => {
      surface.dispatchEvent(
        new KeyboardEvent("keydown", {
          key: "Enter",
          isComposing: true,
          bubbles: true,
          cancelable: true,
        }),
      );
    });
    expect(hint(h), "an IME-confirm Enter is not a submit attempt").toHaveLength(0);
  });

  it("clears once a word is typed and the enabled submit adds", () => {
    const h = mount({ ...emptyDraft, surface: "   " });
    poke(h);
    expect(hint(h)).toHaveLength(1);
    typeSurface(h, "кофе");
    expect(hint(h), "typing clears the complaint").toHaveLength(0);
    const btn = [...h.querySelectorAll("button")].find(
      (b) => (b.textContent ?? "").trim() === "Add to my words",
    ) as HTMLButtonElement;
    expect(btn.disabled).toBe(false);
    act(() => btn.click());
    expect(addCalls).toBe(1);
  });
});
