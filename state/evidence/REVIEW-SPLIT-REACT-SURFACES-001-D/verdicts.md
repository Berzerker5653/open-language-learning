# REVIEW-SPLIT-REACT-SURFACES-001-D — two-axis (Pocock) review verdicts

Reviewer: hermes-default (agent seat, AI-assisted). Date: 2026-12-23. Board: `lts` t_d2348f32.

Reviewed lane: **SPLIT-REACT-SURFACES-001-D** (board `t_43be8b79`) — the
profile-restore slice extraction from App.tsx/settings-wiring.tsx into
`app/profile-restore-slice.ts`. card-first `1a2f6c03` (2026-12-21 19:58:29) ·
code `c22487a2` (20:01:44) · ledger close `fcd670a7` (20:04) · base `36b1cabe`.

## OUTCOME: APPROVED — SPEC PASS, STANDARDS PASS, 0 blocking defects, 0 FIX cards, 4 OBS

This card discharges the oldest item on the carried review-debt queue
(recorded in the REVIEW-UX-WIREID-PACK-BANNERS-001, REVIEW-UX-RUNON-NEXTGOAL-001
and REVIEW-UX-MYWORDS-METER-DAY0-001 close rows). The reviewer fixed nothing;
the live tree was never mutated; every mutation ran in `--detach` scratch
worktrees (`wt-rev-001d` at `c22487a2` with a faithful `pnpm install
--frozen-lockfile` of the code commit's lockfile; `wt-rev-001d-close` at
`fcd670a7`, whose apps tree is byte-identical to `c22487a2`).

Method disclosure: where the lane proved the move by transform + containment
byte-comparison (`verify_pure_move_d.py`), the reviewer re-derived ownership
by grep/brace-scan blob counts (`reviewer_r1_counts.py`, 27 checks) and
byte-identity by an ORDER-FREE line-multiset + behaviour-token-census probe
(`reviewer_r2_identity.py`, 8 checks + its own non-vacuity control), then
re-ran the lane's runner and both of its negative controls personally.
Environment, commands and self-reported reviewer run errors: `verify.log`
in this directory.

---

## AXIS A — SPEC: PASS

### A1. Ownership re-derived by the reviewer's own counting method (independent of the lane runner)

`reviewer_r1_counts.py` reads the blobs via `git show` at `1a2f6c03` and
`c22487a2` (and proves the apps tree identical at `36b1cabe` and `1a2f6c03`,
so the card-stated base and the lane runner's base measure the same bytes).
27/27 checks pass; every load-bearing claimed delta reproduces:

- App.tsx useState declarations **138 → 135** (declaration-pattern count).
- The owned trio has **ZERO useState left in App.tsx** at the code commit and
  exactly **1 each in the slice**; the slice owns exactly 3 useState total.
- `settingsWiringDeps` bundle literal **36 → 32** entries; set-diff = exactly
  `{restorePath, restoreChecked, setRestoreChecked, setRestoreOutcome}`.
- `SettingsWiringDeps` **22 own → 18 own** (extends `SettingsPrimeDeps` 14,
  untouched) → totals **36 → 32**; same 4-field diff.
- Slice file **86 lines**; removed exports `runRestorePreview`/`runRestoreConfirm`
  have zero references tree-wide at the code commit (evidence/notes
  provenance mentions only).

### A2. The exhaustion half is SPEC — census reproduces, nothing was silently moved

- gates.log Section 2 names the declined surface explicitly (export/delete/
  switch + settingsSwitchArmed) with the per-family rulings.
- The reviewer re-measured the per-runner read-sets from the destructure
  prologue + `deps.X` references at the base: `runProfileExport` **4**,
  `runProfileDelete` **20**, `runProfileSwitch` **23** — exact match to the
  banked census (the lane's zero-dead claim survives: every field of the 36
  sits in some runner's read-set).
- Every one of the 20 `runProfileDelete` deps is owned by App state (a
  useState tuple in App.tsx — including the elided-read declaration
  `const [, setEnvironments]`) or by `useSettingsSlice` returns — the
  "no cohesive family leaves App" ruling re-derives.
- `settingsSwitchArmed`: state lives in App.tsx at tip; `setSettingsSwitchArmed`
  remains an interface member because its only runner (`runProfileSwitch`)
  is still in settings-wiring — exactly what the census says.
- `runSettingsPrimes`/`runProfileExport`/`runProfileDelete`/`runProfileSwitch`
  are all still exported from settings-wiring at the code commit; zero
  `restore` tokens remain in its CODE lines (the only two hits are the module
  docblock recording the move).

### A3. The lane proof runner re-run by the reviewer — and it is non-vacuous

- At the close-commit worktree (apps tree proven byte-identical to `c22487a2`):
  `verify_pure_move_d.py 1a2f6c03` → **ALL CHECKS PASS (22), exit 0**;
  `verify_pure_move_d.py 36b1cabe` (the card-stated base) → **22/22 exit 0**.
  Full outputs banked (`runner-base-*.log`). Reconciles with the banked
  gates.log "22/22 exit 0 at tree AND commit" item-for-item. (Contrast with
  REVIEW-REFACTOR-VALIDATE-TESTS-001, whose lane runner FAILED at the shipped
  tree — not this case.)
- NEGATIVE CONTROL 1 (mutated `mode: "new"` → `"copy"` inside
  `profileRestorePreview`): exit **1**, failing exactly
  `B profileRestorePreview: body byte-identical under T-H/T-1/T-2/T-I`,
  1 FAILED / 22 — name-for-name match to the lane's banked control.
- NEGATIVE CONTROL 2 (mutated owned-state `useState("")` → `useState(" ")`):
  exit **1**, failing exactly `A2 block is byte-identical inside the slice` —
  name-for-name match. Worktree restored byte-identical (0 dirty files).

### A4. Reviewer's own byte-identity probe — different algorithm family

`reviewer_r2_identity.py` proves verbatim-ness WITHOUT the lane's transform+
containment: (a) multiset of all string+number literals per moved body must
match (a behavior change alters a literal); (b) ORDER-FREE stripped-line
multiset identity after only the two declared normalizations (drop the
`const {inv…} = deps;` prologue, delete the `deps.` prefix), the slice's only
extra line being `const inv = detectInvoke();`; (c) the R06 owned-state block
by line multiset; (d) the moved R06 runner comment verbatim above
`profileRestorePreview`; (e) oracle set (journey, settings.tsx,
settings.test.tsx, settings-test-fixture.ts) zero diff `1a2f6c03..c22487a2`.
**8/8 PASS.** Non-vacuity: `REVIEW_TIP=1a2f6c03` (tip=base) → 4 checks FAIL,
exit **1** (`r2-neg-control.log`).

The `detectInvoke()` prologue swap was separately cleared: App's `inv` is
`useMemo(() => detectInvoke(), [])` (App.tsx:909) — the slice's call-time
`detectInvoke()` is the same stateless function, a fresh closure of the same
body (the free-writing/settings-slice T3 precedent), so timing-of-capture
cannot differ in content.

### A5. The journey live-coverage claim — verified by READING the journey

`journeys/export-restore.journey.tsx` (135 lines, unchanged by the lane)
mounts the real App on the fake engine and drives: Export → restore-path
field typed → **click `settings-restore-check`** → preview rendered with name,
format version and all five counts → **click `settings-restore-confirm`** →
`lastArgsFor("profile_import")` exact `{path, mode:"new"}` + a
never-mode-≠-`new` filter → result line → switch → resume → plan-statement
byte-equality → lesson entry. BOTH moved runners are driven LIVE by the
moved wiring (the JSX handler props now call the slice handlers). Claim
TRUE. (Preview-side args are asserted by their rendered effect, not by
direct invoke-args capture — see OBS-3.)

### A6. Out-of-scope additions: NONE

- `git show --stat c22487a2`: exactly 3 files, all `apps/desktop/src/` —
  App.tsx (+21/−24), profile-restore-slice.ts (new, 86), settings-wiring.tsx
  (+4/−44). The new slice hook is the card's sanctioned deliverable, not an
  extra component.
- Lane range `36b1cabe..fcd670a7` touches ONLY those 3 code files + state/
  evidence + state/notes + task-state + ROADMAP. Zero test/journey/fixture
  files, zero pack/engine touches (grep count 0).
- No public API renamed beyond the sanctioned runner rename (internal
  module-to-App surface only, zero external importers); Settings component
  props and the oracle set are zero-diff.

---

## AXIS B — STANDARDS: PASS

- **Card-first ordering**: ledger-open `1a2f6c03` 19:58:29 **predates** code
  `c22487a2` 20:01:44 by 3m15s. Code commit = product code only; ledger in
  separate commits (`1a2f6c03` open, `fcd670a7` close).
- **No foreign ledger lines swallowed**: the only deleted lines in the lane's
  ledger commits are its own ceremony fields (`active_task` flips, own status,
  own notes rewrite) — adjudicated line by line.
- **optional_tasks pairing** by `yaml.safe_load`: paired; no other unpaired
  `required_for_desktop_1_0: false` card in the file.
- **Evidence/read_first paths**: all 5 task-state evidence paths and all 4
  ROADMAP read_first entries exist as files.
- **validate_handoff --require-explicit-ledger-records**: exit 0 at the
  lane's close commit `fcd670a7` (7749 files; the lone STORY-LISTEN-001 WARN
  pre-exists) and at HEAD (14756 files, same WARN).
- **Gate integrity**: zero test files in the lane range; oracle set zero diff;
  no pin deleted or loosened; the lane never touched a gate script.
- **Reviewer battery AT the code commit** (`c22487a2` detached worktree, full
  `pnpm install --frozen-lockfile` with the code commit's own lockfile — no
  symlink farm, so pins are exactly the reviewed tree's): `tsc --noEmit` exit
  **0**; full `npx vitest run` **88 files / 785 tests** passed exit **0** —
  exact match to the lane's banked totals (no base-total excuse needed);
  `eslint --max-warnings 0` on the 3 touched files exit **0**; `prettier
  --check` on the 3 files exit **0**; `audit_learner_copy.py` exit **0**
  (75 source / 1869 pack files). Full un-piped outputs: `verify.log`,
  `rev001d-battery.log`.

## OBSERVATIONS (non-blocking; no FIX card warranted)

- **OBS-1** gates.log §6 trajectory figure does not reproduce: it claims
  "App.tsx 3,071 lines -> 3,071 (net: -3 useStates, -11 App lines, +19
  documented slice site)"; measured `wc -l` 3071 → **3068** (net −3; numstat
  +21/−24), and the parenthetical does not even sum to its own stated total.
  Trajectory prose only — no verdict element depends on it. Recommendation
  for the planner: a dated CORRECTION section appended to the lane's
  append-only gates.log (the lane's own §6 wording fix; no history rewrite).
- **OBS-2** the live ledger (task-state CLOSED note, echoed into the review
  card body) says "settings-wiring.tsx 239->**200**"; measured **199** — the
  lane's own gates.log §6 and its notes both say 199, so the ledger contradicts
  the lane's own evidence. One-line live-ledger wording fix recommended for
  the planner; per this card's own acceptance ("zero reviewed-lane ledger
  lines") the reviewer did not apply it.
- **OBS-3** the journey's exact invoke-args assertions cover
  `profile_export` and `profile_import`; `profile_import_preview` (the other
  moved runner) is driven live and asserted by its rendered effect (preview
  counts) rather than a direct args capture. Coverage meets the lane bar;
  seat recorded for a future pin if the preview contract ever gains options.
- **OBS-4** the lane card has no `tasks/KANBAN.md` row — consistent with its
  window (`SPLIT-REACT-SURFACES-001-C` likewise; the row convention starts
  with the 2026-12-22 planner pass), recorded so the diff review never trips
  on it again.

## Reviewer self-reported run errors (integrity ledger)

- My first re-run of the lane runner (battery G5–G8) exited 2: the runner
  script itself was only committed at `fcd670a7`, so it does not exist in a
  `c22487a2` worktree. Fixed by re-running in the close-commit worktree after
  proving its apps tree byte-identical to `c22487a2`. The stale G5–G8 outputs
  remain visible in `verify.log` — never rewritten.
- Two early probe runs false-failed on the lane (bundle "37" — my scan
  counted the literal's closing `};` line; read-sets "2" — my destructure-only
  parse missed the mixed `deps.X` style; ownership misses — I upper-cased the
  stripped `set` prefix and missed the elided-read tuple). All were reviewer
  probe bugs; the corrected probes are the banked ones. Banked honestly per
  the verification contract: suspect your probe first.

Reviewer fixed nothing. Evidence `state/evidence/REVIEW-SPLIT-REACT-SURFACES-001-D/`.
