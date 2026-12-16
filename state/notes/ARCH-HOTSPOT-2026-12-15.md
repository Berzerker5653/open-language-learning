# ARCH-HOTSPOT-2026-12-15

Planner 4c hygiene pass (board card t_f896af39). 14-day hot-file scan
(`git log --name-only --since='14 days'`, state//docs//tasks//languages/ churn
excluded): the hot product files are `apps/desktop/src/App.tsx` (6 touches) and
the `app/*-wiring.ts` slice family. A normalized 8-line-window duplication scan
across apps/desktop/src + packages/ui (tests excluded) ranked the cross-file
pairs; findings below.

## Fixed this card — the learner alert block, hand-rolled 22× (severity: medium)

`{error && (<p role="alert" className="alert">{error}</p>)}` was copy-pasted at
22 JSX sites across 11 screens (App.tsx, error-review, free-speaking,
free-writing, language, onboarding, reading, scenario, settings, shadowing,
words). Extracted `ErrorAlert` (apps/desktop/src/feedback.tsx): byte-identical
rendered markup (role/className/optional data-testid), falsy message renders
nothing, so every existing role="alert"/data-testid query is untouched.
20 sites converted; the 2 sites that nest a Retry button inside the <p> stay
inline deliberately (they compose a child, not a message). Net -67 lines.
Code sha: see gates.log. No public API renamed (ErrorAlert is app-internal;
@openlang/ui promotion is the follow-up if a second consumer appears).

## Residual findings (planner material; NOT fixed this card)

1. **Severity medium — App.tsx is still the entanglement hotspot, not a
   duplication one.** 3480 lines / 210 hook calls / one component; intra-file
   duplication is small (only 2 repeated 7-line regions: the kanji-task catch
   block ~1783/1824 and the Pause-session button ~3355/3385). The right
   decomposition is the one already underway — continue the APP-SPLIT-003
   slice series (next plausible slices: placement/kanji drill wiring, progress
   screen wiring). A 45-min card should keep taking slices, never a big-bang
   rewrite.
2. **Severity low — App.tsx ↔ capture-wiring.ts 44-window "duplication" is a
   false positive of the slice pattern itself** (deps-interface field list
   mirrored by the call-site literal and the slice destructure). No fix; any
   "dedupe" of that mirror would just pass an undifferentiated deps bag.
3. **Severity low — journeys suite helper duplication**: `continueSession` +
   the speak-formative abstention assertion block are near-verbatim in
   journeys/ru-modality.journey.tsx and journeys/upperband-sequence.journey.tsx
   (~30 shared 6-line windows); free-speaking/free-writing journeys share ~9.
   Suggested decomposition: hoist `continueSession(app, nextVerb)` and
   `expectFormativeAbstain(...)` into journeys/harness.tsx when a journey card
   next touches these files (test-code lane, not product code).
4. **Severity low — notice block**: `{notice && (<p role="status"
   className="notice">…)}` is the same story at 4 files (App, error-review,
   shadowing, words). If a future card touches any of them, add `NoticeLine`
   beside `ErrorAlert` in feedback.tsx; not worth a standalone sweep now.
5. dictation.tsx ↔ pronunciation.tsx share the recording button-row JSX
   (~9 windows). Extracting a shared RecordButtonRow needs a props audit
   (stop-label variants); deferred as above-touch material.
