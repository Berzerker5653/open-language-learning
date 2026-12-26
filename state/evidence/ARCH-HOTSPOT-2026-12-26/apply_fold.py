#!/usr/bin/env python3
"""ARCH-HOTSPOT-2026-12-26 — apply-time driver for the MyWordsPanel stub fold.

Mechanical edit per the transform set T1-T5 declared UP FRONT in
state/notes/ARCH-HOTSPOT-2026-12-26.md. Every edit is an exact-string
replacement asserted to occur the expected number of times BEFORE any write;
the driver refuses to touch the tree otherwise. Run from the repo root:

    python3 state/evidence/ARCH-HOTSPOT-2026-12-26/apply_fold.py
"""
from pathlib import Path

SRC = Path("apps/desktop/src")
fails = []


def edit(rel, old, new, count=1):
    p = SRC / rel
    text = p.read_text()
    n = text.count(old)
    if n != count:
        fails.append(f"{rel}: expected {count} occurrence(s), found {n}: {old[:60]!r}")
        return
    p.write_text(text.replace(old, new))


# ---- T1: mine-fixture.ts gains the shared builder (12 default lines moved
# verbatim from the core, dedented to fixture depth; ...over last; the cast
# relocated from the undo call site).
edit(
    "mine-fixture.ts",
    'import type { MineDraft, MineItem } from "./words";',
    'import type { MineDraft, MineItem, MyWordsPanelProps } from "./words";',
)
edit(
    "mine-fixture.ts",
    "export const emptyMineDraft: MineDraft = { surface: \"\", reading: \"\", gloss: \"\", source: \"\" };",
    "export const emptyMineDraft: MineDraft = { surface: \"\", reading: \"\", gloss: \"\", source: \"\" };\n"
    "\n"
    "/// The panel's default test props: the null review/error/notice trio, the\n"
    "/// empty draft and the eight no-op handlers. Each mywords test file used to\n"
    "/// hand-build this stub (ARCH-HOTSPOT-2026-12-26: 12 normalized-identical\n"
    "/// lines in 4 declaring files); each test keeps only the items array and the\n"
    "/// pins under test, which ride in via `over` and WIN — the spread order\n"
    "/// mirrors every base wrapper's. The cast is the base undo panel's own escape\n"
    "/// hatch: `over` is an untyped bag and `items` is required, so the completed\n"
    "/// props object is asserted once here instead of once per call site. The\n"
    "/// `items: []` anchor makes that cast legal (TS 2352 refuses a literal missing\n"
    "/// a required property); every call site overrides items in its own spread,\n"
    "/// so the empty default is never observable in any test.\n"
    "export const minePanelStubProps = (over: Record<string, unknown> = {}): MyWordsPanelProps => ({\n"
    "  items: [] as MyWordsPanelProps[\"items\"],\n"
    "  review: null,\n"
    "  error: null,\n"
    "  notice: null,\n"
    "  draft: emptyMineDraft,\n"
    "  onDraftChange: () => undefined,\n"
    "  onAdd: () => undefined,\n"
    "  onRemove: () => undefined,\n"
    "  onGrade: () => undefined,\n"
    "  onReviewNow: () => undefined,\n"
    "  onStartNewReview: () => undefined,\n"
    "  onStartReview: () => undefined,\n"
    "  onReveal: () => undefined,\n"
    "  ...over,\n"
    "} as MyWordsPanelProps);",
)

# ---- T2: undo — core collapses into the shared spread; alias + cast + unused
# imports go.
edit(
    "mywords-undo.test.tsx",
    "import { MyWordsPanel, type MyWordsPanelProps } from \"./words\";\nimport { DAY, emptyMineDraft, mineItemFixture } from \"./mine-fixture\";",
    "import { MyWordsPanel } from \"./words\";\nimport { DAY, mineItemFixture, minePanelStubProps } from \"./mine-fixture\";",
)
edit(
    "mywords-undo.test.tsx",
    "const item = mineItemFixture;\nconst draft = emptyMineDraft;",
    "const item = mineItemFixture;",
)
edit(
    "mywords-undo.test.tsx",
    "    {...({\n      items: [\n"
    "        item({ id: \"a\", due_at: new Date(Date.now() + 3 * DAY).toISOString() }),\n"
    "        item({ id: \"b\", due_at: new Date(Date.now() + DAY).toISOString() }),\n"
    "        item({ id: \"c\", due_at: null }),\n"
    "      ],\n"
    "      review: null,\n      error: null,\n      notice: null,\n      draft,\n"
    "      onDraftChange: () => undefined,\n      onAdd: () => undefined,\n      onRemove: () => undefined,\n"
    "      onGrade: () => undefined,\n      onReviewNow: () => undefined,\n      onStartNewReview: () => undefined,\n"
    "      onStartReview: () => undefined,\n      onReveal: () => undefined,\n      ...over,\n"
    "    } as MyWordsPanelProps)}",
    "    {...minePanelStubProps({\n      items: [\n"
    "        item({ id: \"a\", due_at: new Date(Date.now() + 3 * DAY).toISOString() }),\n"
    "        item({ id: \"b\", due_at: new Date(Date.now() + DAY).toISOString() }),\n"
    "        item({ id: \"c\", due_at: null }),\n"
    "      ],\n      ...over,\n    })}",
)

# ---- T3: feel — panelProps body becomes one shared call; call-site cast and
# alias go.
edit(
    "mywords-feel.test.tsx",
    "import { MyWordsPanel, relativeDueLabel, type MyWordsPanelProps } from \"./words\";\nimport { DAY, emptyMineDraft, mineItemFixture } from \"./mine-fixture\";",
    "import { MyWordsPanel, relativeDueLabel } from \"./words\";\nimport { DAY, mineItemFixture, minePanelStubProps } from \"./mine-fixture\";",
)
edit(
    "mywords-feel.test.tsx",
    "  <MyWordsPanel {...(panelProps(over) as MyWordsPanelProps)} />",
    "  <MyWordsPanel {...panelProps(over)} />",
)
edit(
    "mywords-feel.test.tsx",
    "const item = mineItemFixture;\nconst draft = emptyMineDraft;",
    "const item = mineItemFixture;",
)
edit(
    "mywords-feel.test.tsx",
    "  return {\n    items: [\n"
    "      item({ id: \"a\", due_at: new Date(Date.now() + 3 * DAY).toISOString() }),\n"
    "      item({ id: \"b\", due_at: new Date(Date.now() + DAY).toISOString() }),\n"
    "      item({ id: \"c\", due_at: null }),\n"
    "    ],\n"
    "    review: null,\n    error: null,\n    notice: null,\n    draft,\n"
    "    onDraftChange: () => undefined,\n    onAdd: () => undefined,\n    onRemove: () => undefined,\n"
    "    onGrade: () => undefined,\n    onReviewNow: () => undefined,\n    onStartNewReview: () => undefined,\n"
    "    onStartReview: () => undefined,\n    onReveal: () => undefined,\n    ...over,\n  };",
    "  return minePanelStubProps({\n    items: [\n"
    "      item({ id: \"a\", due_at: new Date(Date.now() + 3 * DAY).toISOString() }),\n"
    "      item({ id: \"b\", due_at: new Date(Date.now() + DAY).toISOString() }),\n"
    "      item({ id: \"c\", due_at: null }),\n"
    "    ],\n    ...over,\n  });",
)

# ---- T4: add-compact — same collapse, single item, no cast existed.
edit(
    "mywords-add-compact.test.tsx",
    "import { DAY, emptyMineDraft, mineItemFixture } from \"./mine-fixture\";",
    "import { DAY, mineItemFixture, minePanelStubProps } from \"./mine-fixture\";",
)
edit(
    "mywords-add-compact.test.tsx",
    "const item = mineItemFixture;\nconst draft = emptyMineDraft;",
    "const item = mineItemFixture;",
)
edit(
    "mywords-add-compact.test.tsx",
    "    {...{\n"
    "      items: [item({ id: \"a\", due_at: new Date(Date.now() + 3 * DAY).toISOString() })],\n"
    "      review: null,\n      error: null,\n      notice: null,\n      draft,\n"
    "      onDraftChange: () => undefined,\n      onAdd: () => undefined,\n      onRemove: () => undefined,\n"
    "      onGrade: () => undefined,\n      onReviewNow: () => undefined,\n      onStartNewReview: () => undefined,\n"
    "      onStartReview: () => undefined,\n      onReveal: () => undefined,\n      ...over,\n    }}",
    "    {...minePanelStubProps({\n"
    "      items: [item({ id: \"a\", due_at: new Date(Date.now() + 3 * DAY).toISOString() })],\n"
    "      ...over,\n    })}",
)

# ---- T5: add-hint — the null trio and the six no-op handlers collapse; the
# stateful onDraftChange/onAdd and local draft stay verbatim as overrides.
edit(
    "mywords-add-hint.test.tsx",
    "import { DAY, emptyMineDraft, mineItemFixture } from \"./mine-fixture\";",
    "import { DAY, emptyMineDraft, mineItemFixture, minePanelStubProps } from \"./mine-fixture\";",
)
edit(
    "mywords-add-hint.test.tsx",
    "      {...{\n"
    "        items: [item({ id: \"a\", due_at: new Date(Date.now() + 3 * DAY).toISOString() })],\n"
    "        review: null,\n        error: null,\n        notice: null,\n        draft,\n        kanaInput: kana === true,\n"
    "        onDraftChange: (field: keyof MineDraft, value: string) =>\n          setDraft((d) => ({ ...d, [field]: value })),\n"
    "        onAdd: () => {\n          addCalls += 1;\n          setDraft(emptyDraft);\n        },\n"
    "        onRemove: () => undefined,\n        onGrade: () => undefined,\n        onReviewNow: () => undefined,\n"
    "        onStartNewReview: () => undefined,\n        onStartReview: () => undefined,\n        onReveal: () => undefined,\n"
    "      }}",
    "      {...minePanelStubProps({\n"
    "        items: [item({ id: \"a\", due_at: new Date(Date.now() + 3 * DAY).toISOString() })],\n"
    "        draft,\n        kanaInput: kana === true,\n"
    "        onDraftChange: (field: keyof MineDraft, value: string) =>\n          setDraft((d) => ({ ...d, [field]: value })),\n"
    "        onAdd: () => {\n          addCalls += 1;\n          setDraft(emptyDraft);\n        },\n"
    "      })}",
)

if fails:
    print("APPLY REFUSED — pre-assertions failed:")
    [print("  " + f) for f in fails]
    raise SystemExit(1)
print("APPLIED: mine-fixture.ts + 4 mywords test files (T1-T5), all pre-assertions exact")
