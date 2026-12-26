# REVIEW-DIAG-UX-MIC-SKIP-STALL-001 — two-axis verdicts

Reviewer lane for DIAG-UX-MIC-SKIP-STALL-001 (mic-step "Skip for now"
repro-or-close; lane board t_4cf91425, base `a35a50a1`, ceremony `3f824308`,
code `bd9b446e` (test-only), evidence `34b91f4f`; CLOSED 2026-12-23 as NOT
REPRODUCIBLE WITH EVIDENCE). Board card t_3ef17b08. Reviewed 2026-12-26 at
HEAD `01a437e0`+ (main had advanced past the lane; the reviewed artifacts
themselves were measured at their own commits and in detached worktrees
`~/.hermes/cache/scratch/rev-mic-skip/wt-tip` @ `bd9b446e` and `wt-base` @
`a35a50a1`). Reviewer fixed nothing.

## VERDICT

**AXIS A (SPEC): PASS. AXIS B (STANDARDS): PASS.**
Blocking defects: **0**. FIX cards filed: **0**. Observations: **3** (OBS rows
below; none blocks, none needs code).

The lane's negative verdict — the sweep report was a blind probe, not a dead
button — survives a full independent re-derivation from the raw committed
bytes, and the one shipped artifact (the regression journey) is non-vacuous
under a reviewer-written held/release control that is stronger than the lane's
own (the reviewer's release arm decides on an any-heading-change expression,
not a recorded title).

## AXIS A — SPEC

### A1. Sweep re-derivation from raw bytes, DIFFERENT method (PASS)

The lane produced `sweep-artifact-matrix.json` (one generated pass). It is
**not** an input here. The reviewer's method was direct pointer-based
extraction from the raw JSON with a python walk, plus git provenance of the
driver script — results:

- `sweep/c1920/c1920-steps.json` — record `"step":"12-mic-skip"`:
  `actions = [{kind:click,txt:"Skip for now",ok:true,at:[748,361],
  hit:"Skip for now",disabled:false}, {ok:false,why:"no visible match"},
  {ok:false,why:"no visible match"}]`; same record `hasH1 = ["Hi Alex"]`,
  `text` contains the Home surface ("Hi Alex", Today/Practice/My Words/
  Progress/Settings tabs), `scrollHeight 2209`, and the `controls` list
  **contains no "Skip for now" button** — the button was gone from the DOM at
  the post-state snapshot of that very step. Click 1 ADVANCED. (The follow-up
  record `13-after-mic-skip` reads the same Home heading.)
- `sweep/c1920/mic-skip-attempts.json` — 6 records, key-sets exactly
  `{attempt, advanced}` and `{attempt, viaEnter}`, attempts 1-3, every value
  `null`. `sweep/c1366/mic-skip-attempts.json` — 1 record, key-set exactly
  `{attempt, h0, h1, changed}`, `h0:"Microphone (optional)" → h1:"Hi Alex"`,
  `changed:true`. **Schema-level proof of two different driver revisions**:
  the committed driver's mic phase pushes only
  `{attempt, h0, h1, changed}` (`ux_walk.mjs:453`) and
  `{attempt, viaEnter, changed}` (`:458`) — the c1920 shape (no `changed`, no
  `h0/h1`) cannot be emitted by the committed code. The committed driver's own
  step header reads `PHASE C — the microphone step: does Skip actually leave?
  (any h1 change)` (`ux_walk.mjs:444`), and `waitH1` — the live function the
  old revision's outcome test used — returns `null` on timeout
  (`ux_walk.mjs:284-291`). The `advanced:null` readings are therefore probe
  artifacts of the superseded allowlist revision, not observations of a stall.
- `sweep/chrome1920/chrome1920-steps.json` — 28 records; key-union contains
  **no per-action results key at all**. Heading walk measured record by
  record: `Choose a language pack` frozen at steps 04→10 (its Continue never
  advanced — the pack-picker dead end shipped by FIX-UX-INSTALL-SELECT-
  DEADEND-001), `Microphone (optional)` from `11-mic-skip` through
  `25-after-escape`, then history traversal → `Welcome back`. The single
  `Skip for now` actuation of the packs step is what moved 10→11 (packs →
  mic); nothing in this pass can witness any mic-step click outcome. The only
  junk-named pass never produced a mic-step Skip observation.
- The c1920 pass's profile name is Alex (`hasH1 ["Hi Alex"]`), so the
  summary's junk-name attribution points at the wrong pass — confirmed
  byte-wise (the junk pass is chrome1920, which has no per-action data).

Honest boundary (OBS-2): the superseded driver revision was never committed
(`git log --follow ux_walk.mjs` → single commit `39d64595`), so its literal
expected-name list is not byte-inspectable. The conclusion is nevertheless
forced: the same step record proves the advance happened, and `waitH1`'s
committed null-on-timeout semantics is the mechanism by which a blind
allowlist reports `null` while the app moves. The alternative explanation (a
real stall) contradicts the record itself.

### A2. Handler arm re-enumeration at the shipped tree (PASS)

`apps/desktop/src/onboarding.tsx:665` `<button type="button"
className="btn btn--quiet" onClick={p.onSkipMic}>Skip for now</button>` →
`apps/desktop/src/App.tsx:2152` `onSkipMic={() => void
finishOnboarding(false)}` → `apps/desktop/src/app/onboarding-slice.ts:428`
`finishOnboarding`. Arms enumerated from the shipped source, independent of
the lane's prose:

1. `!(inv && profileId)` → block skipped, `setStep("done")` runs → advances.
2. `complete_onboarding` rejects → `setOnboardError(...)` + early `return`.
   The banner `{p.error && <ErrorAlert message={p.error} />}` renders at
   `onboarding.tsx:276`, ABOVE the step switch → visible on the mic step.
3. Any of the seven fill-in reads rejects (`home_state`, `first_run_steps`,
   `unit_path`, `current_offer`, `world_state`, `display_settings`,
   `loadProfilePrefs` — counted 7) → `catch` + `console.error`, falls through
   to `setStep("done")` → advances.
4. A call in the chain that never settles → execution never reaches
   `setStep("done")`: learner stays on the mic step, no banner. **The only
   silent arm.** The Rust side, `apps/desktop/src-tauri/src/catalog.rs:293`
   `finish_onboarding` = `Store::open(profiles.db)` + optional
   `current_version` (single error arm `PACK_NOT_INSTALLED`) +
   `set_active_pack` + `set_setting` — local store work only, no network, no
   prompt, no timer.
- Busy affordance: the shipped button carries **no `disabled` attribute and
  no busy/in-flight state** (no busy state is set anywhere in the
  `finishOnboarding` path) — the lane's design observation ("a merely slow
  answer reads as a dead button") is accurate.

(`onboarding-slice.ts`, `onboarding.tsx` and `catalog.rs` are byte-identical
base→tip; `git diff a35a50a1 bd9b446e` over `apps/` shows only the journey
file. The `App.tsx` line drift 2100→2152 is later-lane drift on main after
the lane closed — the wire itself is unchanged at review HEAD.)

### A3. Non-vacuity, re-run in a SCRATCH worktree (PASS)

Reviewer probe (never committed, never in the live tree):
`wt-tip/apps/desktop/src/journeys/rev-mic-skip-nonvacuity.probe.journey.tsx`,
log `b-nonvacuity-probe-vitest.log` — `1 passed (1)`, exit 0 at the shipped
tree `bd9b446e`. With `holdUntil: ["complete_onboarding"]` and a full
onboarding walk (name → packs-step Skip → mic step):

- **HELD** (after a real click on the real Skip button): all `h1` text
  literally unchanged (`expect(allHeadings()).toBe(before)` — a stronger form
  of "no advance" than the lane's recorded string), `[role="alert"]` null,
  exactly 1 `Skip for now` button still present, and the engine call
  recorded. This independently demonstrates the silent arm: a never-answering
  store call is indistinguishable from a dead button and shows no message —
  the exact reported symptom, from the handler's own code.
- **RELEASED**: `releaseHeld("complete_onboarding")` → heading changed
  (asserted as `allHeadings() !== before` — an **any-heading-change
  expression, no fixed title**), Skip buttons `0`, Practice section present.
  Same assertions move when the app moves → the committed journey's outcome
  arms are not a never-failing test.
- The committed journey itself re-ran green at the shipped tree inside the
  full battery (`b-vitest-tip.log`, 91 files / 795 tests, zero failed).
- Decision method of the committed journey (read at `bd9b446e`): post-state
  assertions only — engine call args, Practice section existence,
  `micSkipButtons().length === 0`, null `[role="alert"]`, and a
  `[aria-label="Practice"] h1` `/^Hi /` prefix regex. There is **no**
  wait-time allowlist of expected titles anywhere, which is the structural
  failure mode the original report came from. See OBS-1 on the prefix arm.

### A4. Scope: test-only claim and the repro-or-close net (PASS)

- `git show --name-only bd9b446e` → exactly
  `apps/desktop/src/journeys/mic-skip-advance.journey.tsx` (+122, no other
  file). Zero product files, zero Rust, zero pack data. ✓
- The shipped net for a repro-or-close card that found nothing to fix: a
  regression pin + evidence, and **no** speculative busy-indicator/timeout/
  retry copy — the close note explicitly defers those to a witnessed failure
  or an owner call, which matches the card's "no speculative fix" contract. ✓

## AXIS B — STANDARDS

- **Commit separation / card-first epochs (PASS).** `3f824308` (16:40:21,
  parent `a35a50a1`) → `bd9b446e` (16:45:21, parent `3f824308`) → `34b91f4f`
  (16:45:38, parent `bd9b446e`). Consecutive parents, monotonic timestamps,
  ceremony before code before evidence.
- **Evidence paths (PASS).** All 9 paths in the lane's task-state `evidence`
  array exist on disk by exact name (checked programmatically; also the
  validator re-checks at close, `b-validator-*.log`).
- **Zero foreign ledger lines (PASS).** Ceremony: `tasks/ROADMAP.yaml` +22/−0
  (one new card entry), `tasks/KANBAN.md` +1/−0 (this card's row),
  `state/task-state.json` +14/−2 — both deletions are this card's own
  ceremony operations (`active_task: null → DIAG-...` and the file-level
  `updated_at` touch), every addition is inside the new card entry, its
  KANBAN row, or the `active_task`/`updated_at` pair. Code commit: touches
  only the journey file, zero ledger files. Evidence commit: touches only
  `state/evidence/DIAG-UX-MIC-SKIP-STALL-001/*` + appends 28 lines to the
  card's own notes file (pure append, no deletions) — zero ledger files.
- **optional_tasks pairing (PASS).** `DIAG-UX-MIC-SKIP-STALL-001` present in
  `execution_scope.optional_tasks` and `required_for_desktop_1_0: false` in
  its ROADMAP entry (validator re-proves at close).
- **validate_handoff --require-explicit-ledger-records (PASS at close).**
  Pre-my-commits baseline and at-close runs banked:
  `b-validator-pre-ceremony.log` (detached worktree at `d4b048b3`) and
  `b-validator-at-close.log` (detached worktree at this card's close commit);
  counts reported in the battery table.
- **Battery claim-for-claim re-run in detached worktrees (PASS).** Full
  un-piped logs in this directory. Node_modules symlink farms verified
  complete before the runs (farm 9/9 root entries = live tree).

| lane claim (gates.log) | reviewer re-run | log |
| --- | --- | --- |
| base vitest 90 files / 793 tests, 0 failed | **90 / 793, exit 0** (independently re-measured at `a35a50a1`) | `b-vitest-base.log` |
| after vitest 91 / 795, 0 failed | **91 / 795, exit 0** at `bd9b446e` | `b-vitest-tip.log` |
| `npx tsc --noEmit` exit 0 | exit 0 | `b-tsc.log` |
| `npx eslint --max-warnings 0 src/journeys/mic-skip-advance.journey.tsx` exit 0 | exit 0 | `b-eslint.log` |
| `npx prettier --check src/journeys/mic-skip-advance.journey.tsx` exit 0 | exit 0 | `b-prettier.log` |
| `python3 tools/audit_learner_copy.py` findings 0 (76 scanned / 94 skipped / 1872 pack) | **findings 0, 76 / 94 / 1872** | `b-audit-learner-copy.log` |
| targeted journey+probe run 2 files / 3 tests | superseded control: lane's probe was deleted pre-commit (nothing to byte-match); reviewer re-proved the same property with its own probe (1 test, exit 0) and the committed journey's 2 tests re-run green targeted at `bd9b446e` (both test names in the log) and ran inside the full 795-test tip suite | `b-nonvacuity-probe-vitest.log`, `b-journey-targeted-tip.log`, `b-vitest-tip.log` |
| no cargo legs / no SIM entry | agreed: pure FE test lane; this review lane likewise touched no harness/config/skills/tooling — no `~/.hermes/sim/lts.md` entry per the SIM rule | — |

## OBS (non-blocking)

- **OBS-1 — the journey's heading arm is a soft prefix, not a literal
  any-change comparison.** The outcome arms are section-swap + button-absence
  (title-independent) PLUS a `/^Hi /` greeting-prefix regex. The sweep's
  failure mode (a wait-time expected-title allowlist) is structurally absent,
  and a stall cannot false-pass; but the close-note's "(never a fixed
  expected title)" slightly over-reads that one arm, and a future greeting-
  copy rename would false-alarm this pin (loud re-pin, no false-pass risk —
  acceptable for a regression pin). No action needed; if the copy ever moves,
  relax the regex toward a heading!=mic-heading comparison.
- **OBS-2 — the superseded walk revision lives only in its output.** Its
  literal expectedNames list cannot be byte-inspected (ux_walk.mjs has a
  single commit). The verdict does not rest on the list's contents, only on
  the schema difference + the committed successor + the same-record advance
  evidence, all of which are byte-verified. Recorded so a future auditor
  doesn't chase a nonexistent old file.
- **OBS-3 — planner prose misattributes the fake-engine lever.** The board
  body and the KANBAN stocked row describe `bd9b446e` as "journey + the
  holdUntil/releaseHeld fake-engine lever"; the lever actually landed earlier
  in `harness.tsx` via `6d952535` (FIX-UX-KANJI-PHANTOM-READY-001) and was
  already present at the lane's base. The lane's own gates.log says
  correctly "the existing holdUntil/releaseHeld lever", so this is planner
  prose, not a lane claim — no ledger fix demanded (planner rows are
  regenerated per pass); recorded so harness ownership is not misattributed.

## Ledger / follow-ups

- No defects → **no FIX cards created**.
- Reviewer fixed nothing; the live tree was never built in (all probes in
  `~/.hermes/cache/scratch/rev-mic-skip/`).
- Standing review-debt discharged for DIAG-UX-MIC-SKIP-STALL-001. Remaining
  queue from the planner row: `ARCH-HOTSPOT-2026-12-24`,
  `ARCH-HOTSPOT-2026-12-25`, `FIX-TEST-TREEWALK-DEDUPE-001`,
  `FIX-UX-PRON-EMPTY-STATE-ACCURACY-001` (one per planner slot).
