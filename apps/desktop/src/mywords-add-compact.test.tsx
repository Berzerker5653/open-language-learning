// @vitest-environment happy-dom
/**
 * MYWORDS-ADD-COMPACT-001 (APP-REVIEW-2026-11-29 F6) — the four-input manual
 * add form is compacted behind an "Add a word" disclosure.
 *
 * The contract this pins:
 * 1. Closed by default: the form carries the `hidden` attribute and the
 *    toggle says aria-expanded="false" (so the browser keeps it out of the
 *    tab order and the a11y tree; `hidden`, not conditional rendering, so
 *    the RTL-001 direction pins can still read the inputs' markup).
 * 2. Pressing the toggle opens the form (unhidden, aria-expanded="true") and
 *    lands the cursor in the surface field; pressing again closes it.
 * 3. While the "nothing mined yet" story is on screen there is exactly ONE
 *    "Add a word" control — the empty state's own action — and pressing it
 *    opens the same form. The old dead `#mine-surface` anchor is gone: an
 *    anchor cannot point into a hidden form.
 */
import { afterEach, describe, expect, it } from "vitest";
import { act } from "react";
import { createRoot, type Root } from "react-dom/client";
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
const draft: MineDraft = { surface: "", reading: "", gloss: "", source: "" };

const panel = (over: Record<string, unknown> = {}) => (
  <MyWordsPanel
    {...({
      items: [item({ id: "a", due_at: new Date(Date.now() + 3 * DAY).toISOString() })],
      review: null,
      error: null,
      notice: null,
      draft,
      onDraftChange: () => undefined,
      onAdd: () => undefined,
      onRemove: () => undefined,
      onGrade: () => undefined,
      onReviewNow: () => undefined,
      onStartNewReview: () => undefined,
      onStartReview: () => undefined,
      onReveal: () => undefined,
      ...over,
    })}
  />
);

describe("add form compacted behind an Add a word disclosure", () => {
  let root: Root | null = null;
  let host: HTMLElement | null = null;

  const mount = (over: Record<string, unknown> = {}) => {
    host = document.createElement("div");
    document.body.appendChild(host);
    root = createRoot(host);
    act(() => {
      root!.render(panel(over));
    });
    return host;
  };
  afterEach(() => {
    act(() => root?.unmount());
    root = null;
    host?.remove();
    host = null;
  });

  const toggle = (h: HTMLElement) => h.querySelector<HTMLButtonElement>(".add-word-toggle");
  const form = (h: HTMLElement) => h.querySelector<HTMLElement>("#mine-add-form");
  const addWordButtons = (h: HTMLElement) =>
    [...h.querySelectorAll("button")].filter((b) => b.textContent?.trim() === "Add a word");

  it("ships closed: form hidden, toggle present and aria-expanded=false", () => {
    const h = mount();
    const t = toggle(h);
    expect(t, "the disclosure button is the surface").not.toBeNull();
    expect(t!.getAttribute("aria-expanded")).toBe("false");
    expect(t!.getAttribute("aria-controls")).toBe("mine-add-form");
    const f = form(h);
    expect(f).not.toBeNull();
    expect(f!.hasAttribute("hidden"), "closed form stays out of the browser's tab order").toBe(
      true,
    );
  });

  it("pressing opens the form, focuses the surface field, and a second press closes it", () => {
    const h = mount();
    act(() => {
      toggle(h)!.click();
    });
    expect(toggle(h)!.getAttribute("aria-expanded")).toBe("true");
    expect(form(h)!.hasAttribute("hidden")).toBe(false);
    expect(document.activeElement, "pressing Add a word lands the cursor in the field").toBe(
      h.querySelector("#mine-surface"),
    );
    act(() => {
      toggle(h)!.click();
    });
    expect(toggle(h)!.getAttribute("aria-expanded")).toBe("false");
    expect(form(h)!.hasAttribute("hidden")).toBe(true);
  });

  it("when empty, the story action is the one Add a word control and it opens the form", () => {
    const h = mount({ items: [] });
    expect(toggle(h), "no duplicate toggle while the empty story carries the action").toBeNull();
    const buttons = addWordButtons(h);
    expect(buttons.length, "exactly one Add a word control when empty").toBe(1);
    expect(h.querySelector('a[href="#mine-surface"]'), "dead anchor into a hidden form").toBeNull();
    expect(form(h)!.hasAttribute("hidden")).toBe(true);
    act(() => {
      buttons[0]!.click();
    });
    expect(form(h)!.hasAttribute("hidden")).toBe(false);
  });
});
