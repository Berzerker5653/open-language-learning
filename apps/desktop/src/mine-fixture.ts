// ARCH-HOTSPOT-2026-12-14: the My Words test fixture — the default MineItem
// builder, the empty MineDraft and the DAY millisecond constant — was
// byte-identical in mywords-undo.test.tsx, mywords-feel.test.tsx,
// mywords-add-compact.test.tsx and mywords-add-hint.test.tsx (the 14-day
// duplication scan: MineItem grew `context_sentence_id`/`context_sentence`
// under VOCAB-BUILDER-001 and every copy had to be chased — the churn behind
// mywords-add-hint.test.tsx sitting #2 on the hot-file ranking). One shared
// default now lives here; the tests alias the local names and spread their
// own overrides. Same shape as path-node-fixture.ts (ARCH-HOTSPOT-2026-12-03).
import type { MineDraft, MineItem } from "./words";

/// One day in milliseconds, as the due-date math in the My Words suite spells it.
export const DAY = 86_400_000;

/// The add form before the learner has typed anything — the draft App wires.
export const emptyMineDraft: MineDraft = { surface: "", reading: "", gloss: "", source: "" };

/// A mined word with every field defaulted; call sites pass `id`, `due_at`
/// and whatever state the pin under test needs.
export const mineItemFixture = (
  over: Partial<MineItem> & { id: string; due_at: string | null },
): MineItem => ({
  surface: "дом",
  reading: null,
  gloss: "house; home",
  // A bare token, not the dotted pack-id shape ("ru.lesson.first") the
  // per-file copies carried: the learner-copy audit scans this shared fixture
  // builder (only *.test.* files are skipped) and raw content tokens must
  // never appear in non-skipped sources. No test asserts this string — the
  // one surface that renders it is the review card's "Met in:" notice, and
  // no pin reads its text.
  source_citation: "lesson-first",
  created_at: "2026-11-20T00:00:00Z",
  context_sentence_id: null,
  context_sentence: null,
  ...over,
});
