# FIX-TEST-TREEWALK-DEDUPE-001

Measured FIX card for the tree-walk residual banked by ARCH-HOTSPOT-2026-12-23,
-12-24 and -12-25 (each closed at its one-fold ceiling and re-banked this pair
with a fresh measurement). Board card `t_5a53126c`, lane `lts`, worker profile
`default`. Base `f56d4795`.

## Contract (worker-executed at base f56d4795)

MEASURE FIRST (mandatory): re-measure the pair at the worker base - both
copies, exact line spans, sha256 of each body under the declared
indentation-normalization. A pair that has drifted beyond indentation closes as
measured non-fold with the measurement banked; a falsified premise is a
deliverable. If the measurement holds, fold.

## Measurement (banked in gates.log S1 BEFORE any edit)

- `apps/desktop/src/onboarding.test.tsx:62-80` — 625 chars, raw sha256
  `e7a550dec0e2d91f8d821f171b815eeb0deebac59ff87dcc7cef6d81096ed6e2`
- `apps/desktop/src/home.test.tsx:353-371` — 661 chars, raw sha256
  `d876c65454d29368412cb7b35cb237f47d2b1c1219e16639406c100967537090`
- Declared normalization: every non-blank line of the home copy (nested inside
  `describe`) starts with exactly 2 extra spaces; per-line dedent-by-2 with the
  indent asserted per line (no min-common-collapse) reproduces the onboarding
  copy byte-for-byte. Normalized sha256 of both copies:
  `e7a550dec0e2d91f8d821f171b815eeb0deebac59ff87dcc7cef6d81096ed6e2`
  — IDENTICAL. Premise HOLDS at this base (line spans and char counts match
  the 2026-12-25 bank exactly).
- Declaration census (`git grep -E 'function (childNodes|collectButtons)\b'`):
  exactly 2 declaring files tree-wide — the two test files above. Only these
  two files mention either name.

## Declared transform set (exhausts the fold diff)

The compared span is exactly the two function declarations plus the blank line
between them (`function childNodes` through the closing `}` of
`collectButtons`); prose comments above each copy are declaration-site context
outside the span. Transforms, and only these:

1. the home copy's span is dedented by exactly 2 spaces per non-blank line
   (per-line asserted, verified at base as part of the premise);
2. each of the two declaration lines gains the `export ` prefix in the shared
   module.

Nothing else: no parameterization, no renames, no body edits, no comment
rewording inside the span.

## The fold (design)

New module `apps/desktop/src/test-tree-walk.ts` — reads as a test helper, sits
beside the `onboarding-fixture.ts` / `path-node-fixture.ts` test-only siblings
at `apps/desktop/src/`. Exported surface is exactly the two functions
`childNodes` and `collectButtons`, bodies moved VERBATIM (onboarding copy at
indent 0 is the canonical spelling; home copy = same bytes + 2-space nest).
The module carries a doc header (outside the compared span) disclosing the
fold and the test-only constraint.

Test-side changes, per file, and nothing more:

- the react import narrows from
  `{ isValidElement as isElement, type ReactElement, type ReactNode }` to
  `{ type ReactElement }` (post-fold, `isElement` and `ReactNode` have zero
  remaining uses in either test file — measured; leaving them would be
  unused-import lint debt);
- one import added: `{ childNodes, collectButtons } from "./test-tree-walk"`;
- the local helper pair block is deleted.

Zero test-assertion edits: every `it()`/`expect` and both `buttonLabeled`
call sites are untouched; they consume the imported helpers with identical
spelling.

## Test-only guarantee

- Import census tree-wide: only `onboarding.test.tsx` and `home.test.tsx`
  import `./test-tree-walk` (proven post-edit, banked in gates.log).
- Neither test file is imported by anything (measured NO-IMPORTERS at base),
  so the module cannot join any vite bundle graph — including the
  capture-harness entries `src/mobile-screens.tsx` / `src/history-screens.tsx`
  (which import `journeys/harness`, not this module). Belt-and-suspenders:
  both harness `vite build`s are re-run post-fold and their bundles are grepped
  for a module-unique token (must be absent).

## Acceptance checklist

- [ ] base re-measure banked (gates.log S1) before any edit
- [ ] card-first ceremony committed (ROADMAP + task-state + notes + KANBAN row)
      before the first code commit
- [ ] zero test-assertion edits; only import lines + block deletions in the
      two test files
- [ ] `verify_treewalk_fold.py <base>` exit 0, output banked as proof-run.txt;
      one-token body mutation reddens it — probe run in a scratch worktree,
      live tree never mutated
- [ ] FE battery claim-for-claim vs base: tsc 0; FULL vitest file/test counts
      IDENTICAL to base; eslint --max-warnings 0 on touched files; prettier
      --check clean on touched files
- [ ] capture-harness builds green + bundle token absence banked
- [ ] validate_handoff green; evidence dir committed; board card completed with
      shas
