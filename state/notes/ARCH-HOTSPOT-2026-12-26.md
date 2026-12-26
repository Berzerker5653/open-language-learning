# ARCH-HOTSPOT-2026-12-26 — implementation contract (planner step 4c)

Board `t_ad764afe`, base `075c7388`. Duplication/entanglement scan of the
14-day hot files; option (a) measured fold of ONE family, everything else
banked. Lane-tier FE gates only.

## Pre-choice measurements (banked BEFORE any edit)

- Churn ranking: `state/evidence/ARCH-HOTSPOT-2026-12-26/churn-scan.txt`
  (ledger files top the raw scan; product-code head is App.tsx 20 / lib.rs 19
  — closed ladders, skipped by lane ownership per the standing convention).
- Nullable-invoke guard census re-run FIRST with the committed
  2026-12-21 classifier verbatim: `guard-shapes.txt`, sha256
  `8c68990a8de38a36f2bca730a23730a09632b4394d53b743d6eee71d570df5d1` —
  IDENTICAL to the 12-25 bank (TOTAL 29, 24 bare return / 3 set-state-then-return /
  1 return null / 1 throw, zero drift). LEAVE-IT stands; not re-opened.
- Committed 12-23 `dup_probe.py` re-run verbatim at tip: `dup-probe-tip.txt`.
  Import graph: 0 mutual pairs, 0 SCCs >= 2 (the banked cycle is folded).
  The top near-dup regions (34/29/26/18/14/13/13/10 lines) are the App.tsx
  destructure blocks against the split slice/wiring modules — adjudicated
  APP-SPLIT-003 residuals (003P measured exhaustion), NOT re-litigated.
  The largest NEW family outside the closed ladders: the MyWordsPanel
  base-props stub across four mywords test files.

## Chosen hotspot (measured, `sites.txt`)

`review: null / error: null / notice: null / draft, + onDraftChange..onReveal`
eight no-op handlers — 12-line core declared in exactly FOUR product files
(tree-wide census on `onStartNewReview: () => undefined` = 4 hits):

    mywords-undo.test.tsx:28-39          raw sha 109566163feda41c  (12 lines, 353 chars)
    mywords-add-compact.test.tsx:33-44   raw sha 109566163feda41c  (identical raw to undo)
    mywords-feel.test.tsx:49-60          stripped sha d0c4a6ac6220bbbd (same core, nested indent)
    mywords-add-hint.test.tsx:47-63      shared subset 9 lines (3 nulls + 6 noop handlers);
                                         draft/kanaInput/onDraftChange/onAdd are local overrides

Growth coupling: every MyWordsPanelProps handler addition today forces 4
synchronized fixture edits — the identical premise behind mine-fixture.ts
(12-14) and onboarding-fixture.ts (12-23), the two precedent folds. This is
the layer directly above the 12-14 fold, which the 12-14 header comment
itself anticipated ("the tests alias the local names and spread their own
overrides").

## Transform set — declared UP FRONT (exhaustive)

- T1 `mine-fixture.ts` gains `export const minePanelStubProps = (over:
  Record<string, unknown> = {}): MyWordsPanelProps => ({ ...defaults, ...over } as
  MyWordsPanelProps)`. The 12 default lines (3 nulls, `draft: emptyMineDraft`,
  8 `() => undefined` handlers) move VERBATIM from the core, dedented to the
  fixture depth (2 spaces). `...over` last so call-site keys win, matching
  every base wrapper's spread order. The `as MyWordsPanelProps` cast moves
  from the undo call site to the fixture return (mechanically forced: items
  arrive via the untyped `over` bag, same escape hatch the base undo panel
  used).
- T2 `mywords-undo.test.tsx`: panel() body becomes
  `{...minePanelStubProps({ items: [...3 items verbatim...], ...over })}`.
  The `draft` alias is deleted (now unused); `emptyMineDraft` stays only if
  still referenced (it is not → removed from the import list, `DAY`/
  `mineItemFixture` stay).
- T3 `mywords-feel.test.tsx`: panelProps() body becomes
  `return minePanelStubProps({ items: [...3 items verbatim...], ...over });`.
  Call-site cast `as MyWordsPanelProps` at line 21 is mechanically redundant
  against the declared return type and is dropped (declared transform).
  `draft` alias + `emptyMineDraft` import removed if unused.
- T4 `mywords-add-compact.test.tsx`: panel() body becomes
  `{...minePanelStubProps({ items: [...1 item verbatim...], ...over })}`.
  Same alias/import cleanup rule.
- T5 `mywords-add-hint.test.tsx`: Host inline props become
  `{...minePanelStubProps({ items: [...1 item verbatim...], draft,
  kanaInput: kana === true, onDraftChange: <stateful fn verbatim>, onAdd:
  <counter fn verbatim> })}` — the stateful onDraftChange/onAdd and local
  draft override the defaults in place; `emptyMineDraft` import stays (the
  file uses it for its own Host initial draft alias `emptyDraft`).
- Nothing else moves. No test assertion is touched anywhere (fixture
  construction only). No items array, id, due-date expression, or counter
  logic changes.

## Proof

`state/evidence/ARCH-HOTSPOT-2026-12-26/verify_mine_panel_fold.py <base_sha>`
(exit 0 = proven): per file, EVERY line removed from the base core span is
found in the tip fixture default block modulo per-line strip (T1 equivalence);
fixture default key set superset-censused (9 keys shared by all 4 files);
exactly ONE declaration of `onStartNewReview: () => undefined` tree-wide at
tip (was 4); all four files import minePanelStubProps; per-file items arrays,
ids, due-date expressions and add-hint's stateful handler bodies survive
verbatim in the tip file. Negative control (scratch worktree, live tree never
mutated): tamper one fixture handler value (`() => undefined` → `() => null`)
→ the per-line equivalence check reddens (exit 1).

## Gates (LANE tier FE)

Base re-measure in a detached scratch worktree at `075c7388` (node_modules
symlink farm: repo-root + apps/desktop): tsc --noEmit, full vitest run.
Post-fold at tip: same battery claim-for-claim, vitest counts IDENTICAL, plus
eslint --max-warnings 0 and prettier --check on the five touched files.
validate_handoff --require-explicit-ledger-records at close.

## Ceiling / banks

One fold only. Banked for later passes (measured at tip this run, in
gates.log): ScenarioPanelProps `base` pair (scenario.test.tsx:67 <->
a11y.test.tsx:77, 12 lines, 2 files); settings.test.tsx:336 speechModels
block vs settings-test-fixture.ts:32 (9 lines, 2 files — parity drift to
adjudicate against verify_fixture_parity.py); history-screens.tsx <->
mobile-screens.tsx fake-engine bootstrap (10 lines, 2 files);
empty-state.tsx <-> onboarding.tsx dashed-circle SVG (10 lines, 2 files).
