# DIAG-UX-MIC-SKIP-STALL-001 — close note: NOT REPRODUCIBLE (with evidence)

## Verdict

The reported defect — the onboarding mic step's "Skip for now" doing nothing
across 3 clicks and 2 Enters, with no error shown — did not reproduce, and the
2026-12-22 sweep's own committed artifacts show it did not happen in the pass
that reported it. No product-code fix is shipped, because there is no witnessed
defect to fix and a speculative guard would be unverifiable. What ships is a
regression journey that pins the advance in both shapes the sweep visited.

## The two facts that dissolve the report

1. **The stall was a blind probe, not a dead button.** In
   `state/evidence/UX-ADVERSARIAL-2026-12-22/sweep/c1920-steps.json`, the step
   that recorded the stall (`12-mic-skip`) itself contains the refutation:
   click 1 `ok:true, hit:"Skip for now"`, clicks 2 and 3
   `ok:false, why:"no visible match"` (the button is gone from the DOM because
   the step already left), and that same step record's heading read is the Home
   heading `["Hi Alex"]`, with Home's text and `scrollHeight` 2209. The
   `advanced: null` ×3 / `viaEnter: null` ×3 in that pass's
   `mic-skip-attempts.json` came from an earlier revision of the walk that
   decided the outcome with `waitH1(expectedNames)` — which returns `null` on
   timeout (`ux_walk.mjs:284`) — against an expected-title list that did not
   contain the real post-skip heading. The committed driver's own comment on
   that step now records the correction: "does Skip actually leave?
   **(any h1 change)**", and the next pass with that probe
   (`c1366/mic-skip-attempts.json`) logged attempt 1
   `"Microphone (optional)" → "Hi Alex"`, `changed: true`.
2. **The junk-name attribution is a different pass's dead end.** The only
   junk-named pass (`chrome1920`) never reached a mic-step Skip at all: its
   headings sit on `Choose a language pack` from step 04 through step 10 because
   its `Continue` would not advance — that is the pack-picker dead end already
   shipped by FIX-UX-INSTALL-SELECT-DEADEND-001 — so its single
   "Skip for now" click was consumed by the **packs** step, and
   `Microphone (optional)` is still the heading at every step from
   `11-mic-skip` to `25-after-escape`. That driver recorded no per-action
   results, so nothing in it can support a claim about a specific click. The
   pass that DID report the stall used the profile name Alex.

Full machine-readable matrix: `sweep-artifact-matrix.json` in this directory
(one generated pass over the three step files and the two attempts files).

## What was actually run here (attempt matrix)

| shape | how driven | result |
| --- | --- | --- |
| junk profile name + installed pack → mic step → Skip ×1 | vitest journey, happy-dom, real buttons, fake engine | advanced on click 1 (Home heading `Hi …`, `complete_onboarding {packId: JA, micEnabled:false}`, no `[role=alert]`, no live Skip button left) |
| junk profile name + packs step Skipped (no active pack) → mic step → Skip ×1 | same journey, second case — the state the stranded pass sat in | advanced on click 1 (`complete_onboarding {packId: null}`) |
| engine call that never answers | temporary probe, `holdUntil: ["complete_onboarding"]` | **stays on the mic step with no message and the button still present** — banked in `mechanism-probe-bank.log` |
| sweep passes c1920 / c1366 / chrome1920 | re-read from committed artifacts | see above; also `c1366` skipped the packs step at step 10 and advanced on one click at step 12 |

## Ruled out, with the handler's arms at this base

`onboarding.tsx:665 onClick={p.onSkipMic}` → `App.tsx:2100
onSkipMic={() => void finishOnboarding(false)}` →
`app/onboarding-slice.ts:428`:

- `complete_onboarding` **rejects** → `setOnboardError(...)` + early return, and
  the banner renders on the mic step (`onboarding.tsx:276`, above the step
  switch). Visible, not silent.
- any of the seven fill-in reads **rejects** → swallowed with `console.error`
  and `setStep("done")` still runs. Advances.
- `inv && profileId` false → the block is skipped and `setStep("done")` still
  runs. Advances.
- a call in the chain that **never settles** → the learner stays on the mic
  step with no message. This is the only silent arm, and it was demonstrated
  above with a held call. Every call in that chain is a local store read or
  write (`catalog.rs:293 finish_onboarding` = `Store::open` +
  `set_active_pack`/`set_setting` on `profiles.db`, `PACK_NOT_INSTALLED` its
  only error arm) — no network, no permission prompt, no timer.

## The exact next input that would make a real stall reproducible

One of:

- **the engine command thread blocked while the learner sits on the mic step** —
  e.g. `profiles.db` held by another writer (an in-app pack import or a
  restore/backup touching the store at the same moment). Then the Skip click has
  no answer to wait on, and because the button carries **no busy/disabled
  affordance while its call is in flight**, the screen is indistinguishable from
  a dead button for as long as the block lasts. Repro path: start a store
  write that holds the connection, click Skip, observe the held-state line
  recorded in `mechanism-probe-bank.log`.
- **a slow answer on slow media** — the sweep's probe waited 2.5 s then 2 s per
  attempt (≈13 s total). Any engine answer slower than that window reads as an
  inert button under that probe even when it eventually lands. Worth knowing if
  the owner's next report comes from a cold disk or an HDD-backed data dir.

Neither was witnessed, so neither is fixed here. If a future report names a
store-lock or cold-disk context, the shipped change is a busy affordance on the
Skip button (disabled + label while `complete_onboarding` is in flight) and, if
a timeout is wanted, an explicit retry message — a product decision about new
learner copy, which this card deliberately authored none of.

## What ships

`apps/desktop/src/journeys/mic-skip-advance.journey.tsx` — 2 tests, both
decided by an ANY-heading change plus the button's own absence (never a fixed
expected title), asserting the engine call, the Home heading, the absence of a
`[role="alert"]` and that no "Skip for now" button survives. Non-vacuity is
proven by the held-call control above: the same assertions do not move when the
engine does not.
