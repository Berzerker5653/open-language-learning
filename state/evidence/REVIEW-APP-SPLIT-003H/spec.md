# REVIEW-APP-SPLIT-003H — SPEC axis

Question: does `2cbb3dad` do exactly what the card asked — a budgeted PURE-MOVE
extraction of the onboarding/profile/speech-model wiring slice out of App.tsx, zero
behavior change — with nothing out of scope and nothing missing?

**Verdict: PASS.**

## Contract

The board card (t_dca346d6) body is the contract (its `state/notes/APP-SPLIT-003H.md`
mention is only the resume-recipe location, not a required artifact — the 003-series
records results in the `state/notes/APP-SPLIT-001.md` slice table, which this lane
updated at ledger close). Card + ROADMAP acceptance: pick-by-measurement largest
still-pure-move cluster; move the wizard/profile lifecycle + speech-model management
handlers to `apps/desktop/src/app/onboarding-wiring.ts` as a pure move with App.tsx
keeping every hook; tsc + vitest green in the same commit; evidence gates.log with
before/after LOC.

## Evidence gathered (reviewer-run, not lane-self-reported)

1. **Diff scope.** `git show --stat 2cbb3dad`: exactly 3 files —
   `apps/desktop/src/App.tsx` (-243 net), new `apps/desktop/src/app/onboarding-wiring.ts`
   (539 lines), `apps/desktop/src/loading-feel.test.tsx` (+pin re-anchor). Nothing else.
2. **All App.tsx deletions belong to the slice.** Diff hunk ranges in App.tsx: the import
   region (base ~175), the single contiguous moved-function span (base 1066–1452, all 15
   declarations sit inside it), and one insertion hunk (base 2532 → the deps bundle).
   No deletions anywhere else in the 3659-line file.
3. **Byte-identity, independently re-verified.** Reviewer script extracted all 15 bodies
   from `40ff63fc:apps/desktop/src/App.tsx` and from `2cbb3dad:...onboarding-wiring.ts`,
   normalized ONLY: signature strip, `const {...} = deps` destructure strip, uniform
   dedent, and the documented call renames `runX(deps, …) → x(…)`.
   Result: **15/15 IDENTICAL** (installSpeechModel 18, deleteSpeechModel 12,
   refreshSpeech 30, selectSpeechModel 13, createProfile 20, install→runInstallOnboardingPack 28,
   locatePackOnboarding 18, refreshModelCatalog 15, selectPackSpeechModel 20,
   loadSpeechComponents 25, installSpeechComponents 14, finishOnboarding 37,
   toggleProfileHidden 7, resumeProfile 43, speechLabel 1). The lane's "14/14 +
   speechLabel separately" claim holds — verified independently.
4. **App.tsx keeps every hook.** Base vs new App.tsx counts: useState 56=56,
   useEffect 15=15, useMemo 3=3, useCallback 0=0, useRef 3=3. New module contains zero
   hook calls (its single grep hit is the word `useState` inside a comment).
5. **Call-site behavior preserved.** App keeps hoisted `function` wrappers with the same
   names/arity delegating to `runX(onboardingWiringDeps, …)`; all JSX and settings-wiring
   call sites are textually untouched (verified in diff hunks).
6. **TDZ discipline (003C pitfall).** `const onboardingWiringDeps` is declared at
   App.tsx:2251, after every referenced binding is in scope. The only non-JSX references
   to slice wrappers in App.tsx are (a) `chooseMicrophone()` — itself a JSX handler —
   calling `loadSpeechComponents()` (call-time, safe), and (b) `refreshSpeech` passed by
   reference into the settings-wiring deps bundle (~2747) — reference capture, invoked
   from event handlers. No useEffect body reads this slice. Boot-effect surface
   (runSmokeHandshake/refreshInstalled) belongs to other modules.
7. **Test changes are seam re-anchoring, not pin weakening.** `loading-feel.test.tsx`
   pins two FEEL-LOADING-001 source-text invariants (speech-install installing flag
   around the IPC call; selectSpeechModel save-tick confirm). Both now assert (i) the App
   wrapper delegates to `runX(onboardingWiringDeps, …)` — a new invariant the move
   creates — and (ii) the original assertions verbatim against the moved body in
   onboarding-wiring.ts. Same strength or stricter; precedent: the identical seam
   re-pin pattern shipped in 003G (`mineWiring` pin at the top of the same file).
8. **LOC claims true.** `wc -l` at commits: App.tsx 3902 (base 40ff63fc) → 3659
   (2cbb3dad); onboarding-wiring.ts 539. Matches gates.log and commit message.
9. **speechLabel scoping.** Was App-local with only slice-internal callers (2 mentions
   base App → 0 in new App, 2 in module); kept module-internal (unexported). tsc green.

## Out-of-scope additions: none. Omissions: none.

The deps-interface + imports + header comment in the new module are the extraction
mechanism, not additions. No drive-by fixes, no renames beyond the documented `run*`
wrapper plumbing.
