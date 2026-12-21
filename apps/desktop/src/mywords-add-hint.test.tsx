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
 *
 * The second describe block extends the Enter contract (UX-MYWORDS-ENTER-SUBMIT-001):
 * with a valid word, Enter runs the same save path as the button — exactly once.
 */
import { afterEach, describe, expect, it } from "vitest";
import { act } from "react";
import { createRoot, type Root } from "react-dom/client";
import { useState } from "react";
import { MyWordsPanel, type MineDraft } from "./words";
import { DAY, emptyMineDraft, mineItemFixture } from "./mine-fixture";

(globalThis as Record<string, unknown>).IS_REACT_ACT_ENVIRONMENT = true;

const item = mineItemFixture;
const emptyDraft = emptyMineDraft;

// The shape App wires: the draft is the panel's prop, so typing must round
// through a stateful host for the submit to enable — the same dance the real
// app performs. `kana` opts the host into the in-app keyboard (App passes the
// resolved pack-capability flag as kanaInput).
let addCalls = 0;
function Host({ initial, kana }: { initial: MineDraft; kana?: boolean }) {
  const [draft, setDraft] = useState(initial);
  return (
    <MyWordsPanel
      {...{
        items: [item({ id: "a", due_at: new Date(Date.now() + 3 * DAY).toISOString() })],
        review: null,
        error: null,
        notice: null,
        draft,
        kanaInput: kana === true,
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

/**
 * UX-MYWORDS-ENTER-SUBMIT-001 — with a valid word, Enter IS the keyboard
 * twin of the "Add to my words" button (adversarial-UX 2026-12-21: the valid
 * press was a dead key — nothing saved and nothing reacted).
 *
 * The contract this pins:
 * 1. Enter in the required field with a non-blank value runs p.onAdd — the
 *    same path the button calls — exactly once.
 * 2. Enter from a sibling field does the same (the position the blank-field
 *    hint already answers from).
 * 3. An Enter that only confirms an OS-IME composition (isComposing) never
 *    saves (the hard constraint: IME-TOGGLE-UX-001 / FIX-UX-ADDFORM-IMEPIN-001
 *    — half-typed words stay in the field).
 * 4. An Enter the in-app kana layer consumed to commit a pending syllable
 *    (preventDefault) never saves; the buffer-empty Enter after it does
 *    (journeys/kana-kbd is the live-app twin of this pin).
 * 5. A held Enter (e.repeat) is one save and no complaint — the auto-repeats
 *    after a save must not flash the blank-field hint under the fresh word.
 */
describe("add form: Enter with a valid word saves like the button", () => {
  let root: Root | null = null;
  let host: HTMLElement | null = null;

  const mountForm = (initial: MineDraft, kana?: boolean) => {
    host = document.createElement("div");
    document.body.appendChild(host);
    root = createRoot(host);
    act(() => {
      root!.render(<Host initial={initial} kana={kana} />);
    });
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

  const press = (el: HTMLElement, init: KeyboardEventInit) => {
    act(() => {
      el.dispatchEvent(new KeyboardEvent("keydown", { bubbles: true, cancelable: true, ...init }));
    });
  };
  const surfaceOf = (h: HTMLElement) => h.querySelector<HTMLInputElement>("#mine-surface")!;
  const hintShown = (h: HTMLElement) =>
    [...h.querySelectorAll('[role="status"]')]
      .map((el) => (el.textContent ?? "").trim())
      .filter((t) => /enter a word/i.test(t));

  it("saves exactly once when Enter lands in the required field with a word", () => {
    const h = mountForm({ ...emptyDraft, surface: "kafe" });
    press(surfaceOf(h), { key: "Enter" });
    expect(addCalls, "the save path the button runs").toBe(1);
    expect(hintShown(h), "a valid press never complains").toHaveLength(0);
  });

  it("saves from a sibling field too, and exactly once", () => {
    // Enter anywhere in the form is the button's twin — the same position the
    // blank-field hint already answers from. Exactly once: no second save
    // rides along with the now-enabled button.
    const h = mountForm({ ...emptyDraft, surface: "kafe" });
    press(h.querySelector<HTMLInputElement>("#mine-source")!, { key: "Enter" });
    expect(addCalls).toBe(1);
  });

  it("does not save on an Enter that only confirms an OS-IME composition", () => {
    // The hard constraint, other side of the S-D1 pin: an Enter that commits
    // a system composition must never be read as a submit attempt.
    const h = mountForm({ ...emptyDraft, surface: "kafe" });
    press(surfaceOf(h), { key: "Enter", isComposing: true });
    expect(addCalls, "a composition-commit Enter is not a submit attempt").toBe(0);
  });

  it("keeps an in-app kana commit inside the field; the next Enter saves", () => {
    // useKanaIME consumes Enter to commit the pending syllable (preventDefault)
    // — that Enter never submits; the buffer-empty Enter that follows does.
    const h = mountForm(emptyDraft, true);
    const el = surfaceOf(h);
    for (const ch of "ki") press(el, { key: ch });
    press(el, { key: "Enter" });
    expect(addCalls, "the kana-commit Enter stays inside the field").toBe(0);
    expect(el.value, "the syllable landed in the field, not in the engine").not.toBe("ki");
    press(el, { key: "Enter" });
    expect(addCalls, "the Enter after the committed word saves once").toBe(1);
  });

  it("submits once under a held Enter and never insults the fresh word", () => {
    // The wiring clears the draft after a save (mine-wiring runAddMine), so a
    // held Enter's auto-repeats would otherwise land on the blank branch and
    // flash "Enter a word or phrase first" under the word that just arrived.
    // The repeat guard makes a held Enter exactly one save and no complaint.
    const h = mountForm({ ...emptyDraft, surface: "kafe" });
    press(surfaceOf(h), { key: "Enter" });
    press(surfaceOf(h), { key: "Enter", repeat: true });
    expect(addCalls, "a held Enter is one save, not a stream of them").toBe(1);
    expect(hintShown(h), "the fresh word never gets the missing-field hint").toHaveLength(0);
  });
});
