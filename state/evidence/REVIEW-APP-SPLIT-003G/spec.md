# REVIEW-APP-SPLIT-003G — SPEC axis

Reviewed: code commit `15f925c2` (refactor(desktop): move Mine / error-review wiring out of App.tsx), ledger commit `9abb07ed`. Contract: card body + APP-SPLIT-001.md 003G row (module `app/mine-wiring.ts`, App.tsx 4021 -> 3896).

## Verdict: PASS

## Evidence

### Pure-move verified mechanically (not eyeballed)
All 15 moved handler bodies were extracted from the parent App.tsx and from `app/mine-wiring.ts` and diffed after normalizing only the seam (deps destructure lines, `deps.` prefixes, sibling-call renames `refreshMine()` -> `runRefreshMine(deps)`, signature re-wrapping, one prettier line-wrap in `runAddMine`'s setMineNotice). Result: **zero semantic differences** in any of the 15 bodies. Every diff line was a seam adaptation.

The SESSION-CHROME-001 preview probe (`startMinePreviewProbe`) is likewise body-identical; its null-guard branch returns `() => {}` where the old inline effect returned `undefined` — React-equivalent (both mean "no cleanup work").

### Completeness (no omission)
All 15 named handlers + the probe effect body moved: refreshMine, openWords, addMine, mineFromStory, playMineContext, toggleContentConfirm, removeMine, gradeMine, acceptErrorOffer, refreshErrorReviews, startErrorReview, gradeErrorReview, startMineReview, startNewMineReview, reviewMineNow. App.tsx keeps every hook and all state; each old name survives as a one-line hoisted wrapper delegating to `run*(mineWiringDeps, ...)` (verified at App.tsx@15f925c2 lines 2409-2481). No Mine/error-review handler body remains inline.

### Timing / TDZ safety (the 003C pitfall)
`mineWiringDeps` is a per-render const at App.tsx@15f925c2 line 2483. The only render-body call sites of moved wrappers (`void refreshMine()` in switchLearning/resumeProfile/openReading at ~981/1420/2255) are inside async functions invoked from effects/handlers — post-render. `playSentenceClip` (the bundle's only App-internal function reference) is a hoisted declaration at line 2282. Wrappers read the bundle only at call time. No TDZ exposure; capture semantics identical to the old closures (each render's wrapper closes over that render's bundle).

### Test re-pins are exactly where pins asserted the old location
Independent sweep of the whole test tree (all moved identifiers + engine command strings `mine_*`, `error_review_*`, `content_confirm*`, `srs_interval_preview`, setter names) across `src/**/*.test.*`: only `mywords-feel.test.tsx` and `loading-feel.test.tsx` pinned App.tsx text for this surface — exactly the two files re-pinned. Re-pins assert BOTH sides of the seam (wrapper delegates + body invariant at new location); no assertion weakened. Re-ran both files at HEAD: 33/33 green.

### "Named exports preserved via re-export shim"
Not applicable to this slice: the moved code was App()-local closures, not module-level exports, so there was nothing to shim. The `export { ... } from "./app/primitives"` shim in App.tsx is from an earlier slice and is untouched. No test imports moved names from App.tsx.

### Out-of-scope additions
None. The only non-move content is rationale comments (CONTENT-CONFIRM-001, SESSION-CHROME-001, K-14/K-61 notes) that traveled with the code — in-scope for a move.

### LOC claim
Measured: parent App.tsx 4021 lines, at-commit 3896 (matches card and ledger). mine-wiring.ts 437 lines.

## Defects
None on this axis.

## Observations (non-defects)
- S-O1: `MineWiringDeps.setRoute: (v: "words") => void` is deliberately narrower than the real setter — least-knowledge interface, fine.
- S-O2: probe null-branch cleanup `() => {}` vs old `undefined` — React-equivalent, noted for the record.
