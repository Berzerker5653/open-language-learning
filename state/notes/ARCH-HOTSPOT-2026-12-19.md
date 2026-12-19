# ARCH-HOTSPOT-2026-12-19

Planner 4c hygiene pass (board card t_c063127a). 14-day hot-file scan
(`git log --name-only --since='14 days'` over apps/ packages/ data-server/,
state/ + docs/ churn excluded): top product churn is `apps/desktop/src/App.tsx`
(15 touches) and `apps/desktop/src-tauri/src/lib.rs` (13) — both owned by
active decomposition ladders (the APP-SPLIT-003 slice series and the
SPLIT-RUST-LIBRS-001 slice ladder, slices D–F shipped 2026-12-18), so neither
is pickable by a hygiene card. The explain family (explain.tsx +
explain-wiring.ts/.test.ts) was skipped per the card coordination note
(FIX-CI-REDS-2026-12-19-001 reformat risk); measured clean at HEAD
(`git status` clean, no commits touching it within 1 day) and left alone
regardless.

## Re-measured residual from 2026-12-15 — the notice block (was residual #4)

The 12-15 note filed `{notice && <p role="status" className="notice">…}</p>`
at 4 files as "not worth a standalone sweep now". Re-measured: App.tsx's
sites are already folded — SPLIT-REACT-SURFACES-001-B extracted
`AudioNotice` into `app/route-chrome.tsx` and App.tsx's three capture-route
sites consume it (App.tsx:2230/2256/2274). Three hand-rolled sites remained:
shadowing.tsx (`p.audioMsg`), error-review.tsx (`p.notice`), words.tsx
(`p.notice`). The wiring values behind the latter two are generic learner
status messages (mine-wiring/practice-wiring: "Nothing is due for review
right now.", `"X" is already in My words — kept the original entry.`, …),
not audio-specific — so the audio-named component does not semantically
cover them, and folding everything into it would misname two call sites.

## Fixed this card — one NoticeLine home for the learner status paragraph (severity: low)

`feedback.tsx` gains `NoticeLine` beside `ErrorAlert` (the 12-15 precedent):
the generic `<p role="status" className="notice">{message}</p>` expression;
a falsy message renders nothing, identical observable output to the
`{msg && …}` guards it replaced for `string | null | undefined`.
`route-chrome.tsx`'s `AudioNotice` becomes a named re-export of `NoticeLine`
— one implementation, the audio-semantics name stays stable for App.tsx's
three capture-route call sites, and App.tsx is NOT touched. All three
hand-rolled sites folded: shadowing.tsx -> `<AudioNotice message={p.audioMsg} />`
(audio semantics), error-review.tsx + words.tsx -> `<NoticeLine message={p.notice} />`.

Rendered markup unchanged; zero test files edited; no public API renamed
(ErrorAlert/NoticeLine/AudioNotice are all app-internal; @openlang/ui
promotion stays the follow-up if a second consumer appears).

Gates (LANE tier, FE): tsc --noEmit exit 0; prettier --check clean on all
five touched files; vitest desktop 88 files / 775 tests passed (9.65s),
ui 2 files / 10 tests, shared 1 file / 2 tests. Code sha + battery detail:
state/evidence/ARCH-HOTSPOT-2026-12-19/gates.log.

## Residual findings (planner material; NOT fixed this card)

1. **Severity low — dictation.tsx <-> pronunciation.tsx recording button-row**
   (12-15 residual #5, re-confirmed present): the shared RecordButtonRow JSX
   extraction still needs a props audit (stop-label variants). Next-touch
   material for a card that owns those two screens.
2. **Severity low — journeys suite helper duplication** (12-15 residual #3,
   re-confirmed present): `continueSession` + the speak-formative abstention
   assertion block near-verbatim in journeys/ru-modality.journey.tsx and
   journeys/upperband-sequence.journey.tsx; hoist into journeys/harness.tsx
   when a journey card next touches them (test-code lane, not product code).
3. **Severity info — App.tsx entanglement** (12-15 residual #1, unchanged):
   still the top churn file (15 touches / 14d); the APP-SPLIT-003 slice
   series remains the right decomposition lane, not a hygiene-card refactor.
4. **Observation — the remaining `className="notice"` sites are NOT
   duplicates:** scenario.tsx, practice.tsx, home.tsx, language.tsx,
   free-speaking.tsx, free-writing.tsx and app/history-wiring.tsx render
   notice-styled paragraphs with different roles/children (data-recommended-
   pointer, packAttrs, `<small>`, aria-live, nested buttons) — distinct
   expressions, correctly left alone by this pass.