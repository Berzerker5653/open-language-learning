# DIAG-UX-MIC-SKIP-STALL-001 — repro contract

## Question

The 2026-12-22 `lts-ux-sweep` reported that the onboarding mic step's
**"Skip for now" did nothing** once — 3 clicks + 2 Enters, no error shown —
allegedly on a profile created with a junk name, while clean-named passes
advanced on the first click. This card either reproduces it with evidence or
closes it as not-reproducible with evidence. No speculative fix.

## What counts as a REPRO here

A repro is one of:

1. a scripted run (vitest journey on the fake engine, or a real headful/CDP
   run) that reaches the mic step, activates the real `Skip for now` button,
   and leaves the app on the mic step after the click, with the DOM/console/engine
   log showing why; **or**
2. the same shape witnessed in the app with a screenshot pair plus the engine
   log line proving the `complete_onboarding` round-trip.

A measurement that merely fails to *notice* the advance is not a repro — the
checking probe must be an "any heading change" probe plus the button's own
presence, never a fixed expected-title list.

## What counts as NOT REPRODUCIBLE here

An attempt matrix (screen sizes, profile-name shapes, pack states, click and
Enter counts) with the DOM heading recorded before and after every actuation,
plus a code-path enumeration of the Skip handler showing what its failure arms
actually do, plus a regression journey that pins the advance so a future
regression is caught.

## Sweep artifacts re-read at this base (before any new run)

The sweep's own committed artifacts (`state/evidence/UX-ADVERSARIAL-2026-12-22/sweep/`)
contradict the summary line. Measured from `c1920-steps.json`,
`c1366-steps.json`, `chrome1920-steps.json` and the two `mic-skip-attempts.json` files:

- **c1920 pass** (`c1920-steps.json`, step `12-mic-skip`): click 1
  `ok:true, hit:"Skip for now"`, clicks 2 and 3 `ok:false, why:"no visible
  match"` — the button is gone because the step already left — and the same
  step record's `hasH1` is `["Hi Alex"]` with Home's text and
  `scrollHeight` 2209. So **click 1 advanced it**. The `advanced: null` ×3 /
  `viaEnter: null` ×3 in `c1920/mic-skip-attempts.json` came from an earlier
  revision of the walk that decided the outcome with
  `waitH1(expectedNames)` (`ux_walk.mjs:284`, returns `null` on timeout): an
  expected-title list that did not contain the real post-skip heading. The
  committed driver's later revision says so in its own comment — step
  `12-mic-skip` now reads "does Skip actually leave? **(any h1 change)**".
  Also: this pass's name was **Alex**, not a junk name ("Hi Alex").
- **c1366 pass**: `mic-skip-attempts.json` = attempt 1,
  `h0:"Microphone (optional)" → h1:"Hi Alex"`, `changed:true`. Advanced first
  click with the corrected probe.
- **chrome1920 pass** — the only junk-name pass (`03-name-junk-long`,
  `04-after-create-junk`) — never reached a mic-step Skip click. Its headings
  run `Choose a language pack` at steps 04→10 (its `Continue` never advanced —
  that is the pack-picker dead end already shipped by
  FIX-UX-INSTALL-SELECT-DEADEND-001), then `Microphone (optional)` from
  `11-mic-skip` all the way to `19-activity-open` and `25-after-escape`, before
  a history traversal lands it on `Welcome back`. I.e. its one
  "Skip for now" click was consumed by the **packs** step (`skipPackChoice`),
  and every later step clicked tab labels that do not exist on the mic screen.
  That driver records no per-action results at all, so no mic-step Skip was ever
  witnessed failing there — only a walk stranded at the mic step.

## Code path actually behind the button (measured at this base)

`onboarding.tsx:665` `onClick={p.onSkipMic}` → `App.tsx:2100`
`onSkipMic={() => void finishOnboarding(false)}` →
`app/onboarding-slice.ts:428 finishOnboarding`. Arms:

- `complete_onboarding` **rejects** → `setOnboardError(...)` + early `return`;
  the banner renders on every step including the mic step
  (`onboarding.tsx:276` `{p.error && <ErrorAlert …/>}`), so this arm is visible.
- any of the seven fill-in reads rejects → swallowed with `console.error` and
  `setStep("done")` still runs, so this arm advances.
- `inv && profileId` false → the block is skipped and `setStep("done")` still
  runs, so this arm advances.
- the only arm that keeps the learner on the mic step with **no message** is a
  call in that chain that **never settles** (`setStep("done")` sits after every
  await). Every call in the chain is a local store read or write —
  `complete_onboarding` is `finish_onboarding` in `catalog.rs:293`, a
  `Store::open` + `set_active_pack`/`set_setting` on `$DATA_DIR/profiles.db`,
  with `PACK_NOT_INSTALLED` as its only error arm; no network, no permission
  prompt, no timer. So the remaining input that would reproduce the report is
  the engine's command thread being blocked (e.g. the SQLite store held by
  another writer) while the learner sits on the mic step — and because the
  button has **no busy/disabled affordance while its call is in flight**, a
  merely *slow* answer (not a hung one) is also indistinguishable from a dead
  button for as long as it takes. That is a design observation, not a fix this
  card ships.

## Attempt matrix actually run (banked in evidence/)

1. vitest journey on the fake engine, real DOM, real buttons:
   junk-named profile (long, spaces, `<b>`, quotes, emoji), installed pack +
   Continue → mic step → Skip ×1 → must land on Home; and the shape the junk
   pass was actually in — packs step Skipped, `packId: null` → mic step →
   Skip ×1 → must land on Home. Extra clicks recorded as attempts.
2. Mechanism probe (scratch, not committed): same walk with `complete_onboarding`
   held open (`holdUntil`), to show what the learner sees when the answer never
   comes — this is the "what would reproduce it" datum, not a product test.

## Ruled out (so far)

- A dead handler or missing wire-up (the button's `onClick` reaches the slice).
- An invisible error: the error banner is above the step switch and renders on
  the mic step; the rejection arm's copy is set.
- A pack-not-installed rejection producing silence: that arm shows the banner.
- The sweep's "junk name" attribution: the pass that reported the stall used the
  name Alex; the junk-named pass never clicked a mic-step Skip.

## MEASURED OUTCOME (2026-12-23, run 1 — card closed not-reproducible)

Nothing reproduced. The two sweep facts above held up under re-measurement, and
the Skip path advanced on the first click in every shape driven here:

- vitest journey, happy-dom, real buttons, fake engine —
  `apps/desktop/src/journeys/mic-skip-advance.journey.tsx` (2 tests, code
  `bd9b446e`): junk profile name (long, nested quotes, `<b>`, guillemets,
  backslash, pipe, two emoji) → installed pack + Continue → mic step → Skip ×1
  → Home (`complete_onboarding {profileId:"profile-1", packId:JA,
  micEnabled:false}`); and the packs-step-Skipped shape → Skip ×1 → Home
  (`packId: null`). Both assert an ANY-heading change, the button's own absence,
  and a null `[role="alert"]`.
- mechanism probe (temporary, deleted before the code commit) with
  `holdUntil: ["complete_onboarding"]`: heading stayed "Microphone (optional)",
  no alert, Skip button still present — the one silent arm, demonstrated — and
  the same held click produced `Hi Probe` on release, which is the non-vacuity
  control for the journey's assertions.
- Gates: base 90 files / 793 tests 0 failed → after 91 files / 795 tests 0
  failed (+1 file, +2 tests), tsc 0, eslint --max-warnings 0 0, prettier 0,
  audit_learner_copy 0 findings. No Rust, no pack data, no SIM entry.

Deliberately NOT shipped: a busy/disabled affordance on Skip, a timeout, or a
retry message. None of them answers a witnessed failure; all of them need new
learner copy, which this card authored none of. If the owner's next report names
a store-lock or cold-disk context, that is the change to make, and this card's
`close-note.md` names the repro path.
