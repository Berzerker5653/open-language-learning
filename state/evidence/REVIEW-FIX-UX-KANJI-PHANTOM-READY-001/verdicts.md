# REVIEW-FIX-UX-KANJI-PHANTOM-READY-001 — two-axis verdicts

**VERDICT: AXIS A SPEC PASS + AXIS B STANDARDS PASS — APPROVED. 0 blocking defects,
0 FIX cards, 5 OBS.** First standing review-debt item DISCHARGED.
Reviewer fixed nothing; the lane was never edited; the live tree was never built in.

Reviewed lane: FIX-UX-KANJI-PHANTOM-READY-001 — board `t_47f12dd5`, base `d95c618f`,
ceremony `b2a580cc`, code `6d952535`, evidence `98dad5a3`, ledger close `a35a50a1`.
Reviewer card: board `t_f2ff83da`, ledger-open `3da6ebd1`.

All conclusions below are derived from the commits and from measurements taken in the
reviewer's own detached worktrees (`wt-base` @ `d95c618f`, `wt-lane` @ `a35a50a1`,
`~/.hermes/cache/scratch/rev-kanji-phantom/`), never from lane prose.

---

## AXIS A — SPEC: the diff at `6d952535` is exactly the contract

### A1. File set = the contract, nothing more

`git diff --name-status d95c618f 6d952535` for product code is exactly two files:
`apps/desktop/src/App.tsx`, `apps/desktop/src/hub.tsx`. The rest of the commit is
proof-bearing test code: `hub.test.tsx` (new unknown-render pin),
`session-chrome.test.tsx` (the one re-pinned render), `journeys/harness.tsx` (the
`holdUntil`/`releaseHeld` fake-engine lever), `journeys/kanji-availability.journey.tsx`
(new, 5 arms). Zero Rust, zero pack/data, zero copy files.

Hunks are the four contract sites and nothing else:

| site | base bytes | shipped bytes |
| --- | --- | --- |
| App state | `useState(true)` (`:573`) | `useState<boolean \| null>(null)` (`:577`) |
| probe effect | `setKanjiAvailable(true)` + `.catch(() => …setKanjiAvailable(true))` | `setKanjiAvailable(null)` + `.catch(() => …setKanjiAvailable(false))` |
| hub prop default | `kanjiAvailable = true` | `kanjiAvailable = null` |
| hub filter | `m.id !== "kanji" \|\| kanjiAvailable` | `… \|\| kanjiAvailable === true` |
| contrast read | effect deps `[selectedPack]`, no gate | `selectedPackInstalled` gate + deps `[selectedPack, selectedPackInstalled]` |

Out-of-scope additions: **none.** Byte-identity proven for the surfaces the lane
declared untouched — `apps/desktop/src/app/primitives.ts` (blob `becfb741`),
`journeys/idle-stability.journey.tsx` (`c4de39ca`), `journeys/language-switch.journey.tsx`
(`cce4cb92`) are IDENTICAL `d95c618f → 6d952535`, and the Pronunciation empty-state
region is byte-identical between the two trees (the copy block containing
"The selected pack declares no pronunciation contrasts yet" — the recorded
out-of-scope item — was NOT touched).

### A2. The phantom premise, re-derived at base with DIFFERENT methods

The lane measured a full-App happy-dom journey probe over the repo's own
`LearnerEngine` fake, plus its own journey file. The reviewer's arms
(`reviewer-kanji-probe.test.tsx`, run by `vitest` in the reviewer's worktrees;
`PROBE_EXPECT` hard-asserts the direction):

- **P1 SYMBOLIC (no rendering)** — the hub prop-default token and the filter
  predicate were extracted from the `.tsx` bytes and evaluated over the whole flag
  domain, modelling the real component contract (an `undefined` prop is replaced by
  the destructuring default, so that is what the filter actually sees):
  - base: default `true`, body `m.id !== "kanji" || kanjiAvailable` →
    `prop=undefined → effective=true → OFFERED=true` (the phantom, before any answer).
  - shipped: default `null`, body `… || kanjiAvailable === true` →
    `undefined/null/false → OFFERED=false`, only `true → OFFERED=true`.
- **P2 EXECUTED SOURCE** — the shipped probe-effect BODY text was extracted from
  `App.tsx` and EXECUTED against stubbed `invoke` answers (never-answers / yes / no /
  reject), measuring the flag trajectory pre-effect → in-flight → settled, and feeding
  each value through the shipped predicate:
  - base: `initial=true`, in-flight `true` for every arm, and the **reject arm settles
    `true`** — a refused read advertised the drill for the whole session, measured.
  - shipped: `initial=null`, in-flight `null` for every arm (never offered), reject
    settles `false`, `never` settles `null`, only the yes arm settles `true`.
- **P3 DIRECT RENDER** — `renderToStaticMarkup(<PracticeHub/>)` of the real shipped
  component at both trees (component default, and each explicit value):
  base default → Kanji card present, 10 cards, 10 badges; shipped default → Kanji
  card ABSENT, 9 cards, 9 badges; `kanjiAvailable` explicit yes → 10/10 at both trees.

**Non-vacuity:** the same probe file is byte-identical in both worktrees; running
BASE-mode expectations against the shipped tree reddens (`2 failed | 1 passed (3)` —
the P4 arm is tree-invariant, correctly the survivor). Banked:
`reviewer-probe-base.log` / `reviewer-probe-tip.log` (valid, 3/3 each) and
`reviewer-probe-control-base-at-tip.log` (control, red).

### A3. "Nothing less" is measured, not asserted

`unknown` renders not-offered in the hub (P1 + P3 + the shipped `hub.test.tsx` pin),
and the probe effect no longer maps a failure to `true` (P2 executed bytes: the catch
arm settles `false`). Every reader of `kanjiAvailable` at the shipped tree was
enumerated with `git grep` — App (state + the single prop pass at `App.tsx:2219`) and
hub (default, type, filter) — **zero missed site**. Independent census cross-check of
the same class at the shipped tree: every remaining `useState(true|false)`
availability-ish flag in `App.tsx` is fail-closed (`useState(false)`); the only
optimistic `true` in the file was the one this lane fixed, so the lane's
"2 fixed / 7 excluded" census holds with no same-kind straggler.

### A4. The falsification is honest

`state/evidence/FIX-UX-KANJI-PHANTOM-READY-001/before-census.log` exists at the
shipped tree and carries the cited shape verbatim:
`M7 boot call counts: kanji_available=1 pronunciation_demo=0`, `M5 notices: []`,
`M5 raw token in rendered text: pack-not-installed=false no-active-language-pack=false`.

Independently re-derived by a method the lane did not use (`P4` in the reviewer
probe — direct calls of the SHIPPED `packRequest` with an invoke spy, no rendering):

- `packRequest(inv, null, "pronunciation_demo", {})` → `{ok:false, error:"No pack is
  active for this profile. Choose one under Settings → Language packs."}` with
  **0 invoke calls** — the guard refuses before any request, which is exactly why the
  boot census counts `pronunciation_demo=0`.
- `packRequest(inv, <selected pack>, …)` → **1 invoke call**, and the engine's
  `pack not installed` token comes back as a **rejection**, never as
  `PackRequest.error`. So the caller's `ok:false` branch can only ever carry the
  guard's own learner-facing sentence, and the raw 422 token could only reach a
  `.catch` — which at base was `.catch(() => live && setPronDemo(null))`, swallowing
  it. The raw-422-into-the-notice half of the sweep premise was therefore genuinely
  unfalsifiable at the rendered level, and recording it as FALSIFIED with a
  measurement — instead of implementing a fix for it — was the correct call.

### A5. The doomed read is actually gated (independent derivation)

`reviewer-contrast-gate-census.py` extracts the shipped `selectedPackInstalled`
expression from the bytes and evaluates the full 8-row truth table
(`selectedPack × installedUnknown × record-present`): the read opens in **exactly one
row** — pack selected AND installed read known AND the record present. Every other
row abstains. The base effect (same script, byte slice) has no gate and deps
`[selectedPack]`. The positive-control half is pinned in the lane's suite and green
in the reviewer's re-run (`… still reads the contrast for a pack the device does
report` passing at base and at the shipped tree, with the call count pinned to 1).

### A6. The re-pin is a re-pin, not a weakening

The code commit's complete deleted-line set is 12 lines, **zero of them assertion
tokens** (no `expect(`, no `it(`, no `test(`) — 11 are replaced product/comment lines,
the 12th is the single render line of the superseded badge test.

- Assertion census: `hub.test.tsx` `expect|it|test` tokens 17 → 26, `it(` blocks
  4 → 5 (coverage grows); `session-chrome.test.tsx` 78 → 78 tokens, `it(` 21 → 21.
- Brace-scanned body diff of the re-pinned test with comment lines stripped: the ONLY
  differing line is the render call gaining the explicit `kanjiAvailable` prop;
  `expect(badges).toHaveLength(HUB_MODES.length)` and the two `toContain` assertions
  are byte-identical. **The invariant is unchanged** and it is still satisfied: the
  reviewer's P3 measured `badges = 10 = HUB_MODES.length` for the explicit-yes render
  at BOTH trees, and `9 = HUB_MODES.length − 1` for the shipped unknown render — i.e.
  withholding one card never loosens the per-card badge contract, which the new
  `hub.test.tsx` pin asserts directly.

### A7. The lane's red proof reproduces claim-for-claim

Re-ran the lane's proof with a different harness shape: the code commit's test files
overlaid on the reviewer's base product tree (`d95c618f`), targeted vitest run.
Result `Test Files 2 failed | 1 passed (3)`, `Tests 5 failed | 26 passed (31)` —
identical totals to the lane's banked `red-proof.log` (same 2 files / same totals),
and the failing set matches **name-for-name**: the `hub.test.tsx` unknown-render pin
plus the four red journey arms (in-flight, no-kanji, failed-probe, doomed-read), with
the positive-control arm green and `session-chrome.test.tsx` 21/21 green on the base
side too. Banked: `reviewer-redproof-base.log`.

---

## AXIS B — STANDARDS: clean

1. **Card-first epochs** (commit metadata, author dates): ceremony `b2a580cc`
   15:57:28 < code `6d952535` 16:30:20 < evidence `98dad5a3` 16:31:25 < close
   `a35a50a1` 16:32:59 (2026-12-23). The ceremony's own message discloses that the
   before-census probe ran against a transient probe file that was never committed —
   honest and consistent with the repo convention (harness is scratch, the log is the
   record).
2. **Commit separation**: ceremony = 5 files (`tasks/ROADMAP.yaml`, `tasks/KANBAN.md`,
   `state/task-state.json`, `state/notes/…`, `state/evidence/…/before-census.log`);
   code = 6 files, all under `apps/desktop/src`; evidence = 3 files, all logs; close =
   2 files, both ledger. No file appears in two epochs.
3. **Evidence paths**: 6/6 task-state `evidence` entries exist by exact name
   (`gates.log`, `red-proof.log`, `vitest-base.log`, `before-census.log`, the notes
   contract, the sweep `FINDINGS.md`).
4. **Zero foreign ledger lines**: the ceremony's `ROADMAP.yaml` diff is pure additions
   (this card + its `optional_tasks` line); its `task-state.json` diff is
   `active_task` + this card's new entry + `updated_at`; `KANBAN.md` is one added row.
   The close commit's diff is `active_task → null`, this card's three own fields, its
   evidence list, and its own KANBAN row — no other card's line touched.
5. **`optional_tasks` pairing**: present (checked via `yaml.safe_load`, not grep) for
   the card's `required_for_desktop_1_0: false`.
6. **`validate_handoff --require-explicit-ledger-records` at the close tree**:
   `HANDOFF VALIDATION PASSED (7822 data files checked)`, EXIT=0, three pre-existing
   WARNs (`WEB-001`, `STORY-LISTEN-001`, the scope WARN) — none naming this card.
   Banked: `reviewer-lane-validate-close.log`. (The validator needs the repo venv;
   see OBS-5.)
7. **Battery re-run claim-for-claim** at the shipped tree `a35a50a1` in a detached
   worktree (both `node_modules` symlinked; `packages/` + `pnpm-lock.yaml` drift
   `d95c618f..a35a50a1` proven EMPTY before trusting the symlinked resolutions), full
   un-piped logs banked here:

| gate | lane claim | reviewer re-run |
| --- | --- | --- |
| `npx tsc --noEmit` (apps/desktop) | 0 | **0** (`reviewer-lane-tsc.log`) |
| `npx vitest run` (full suite) | 90 files / 793 tests, 0 failed | **90 files / 793 tests, 0 failed, EXIT=0** (exact match) |
| `npx eslint . --max-warnings 0` (root) | 0 | **0** |
| `npx prettier --check <the 6 touched files>` | 0 | **0** ("All matched files use Prettier code style!") |
| `python3 tools/audit_learner_copy.py` | 0 findings | **0 findings** (76 source + 1872 pack files scanned) |
| `validate_handoff --require-explicit-ledger-records` | PASS at ceremony & close | **PASS EXIT=0** at `a35a50a1` |

The base totals the lane quoted are both reproduced from its own logs and are
internally consistent: `vitest-base.log` is run 1's pre-fix FULL suite (90 files /
792 tests, 3 failed — all three in the new journey file) with the test files as they
stood before the harness lever, and `red-proof.log` is the pre-fix capture with the
FINAL test files (5 red arms, 31 tests targeted, 793 after the unknown-render pin was
added). The reviewer's overlay run used the FINAL test files and therefore matches
`red-proof.log` claim-for-claim; the 3-vs-5 difference is the lane's own disclosed
hardening of the in-flight arms (off `delayOnce`'s outrunnable 40 ms timer onto
`holdUntil`), which is also OBS-1's subject.

---

## OBS (no FIX card; nothing blocking)

- **OBS-1 — stale sentence in the lane's notes contract.**
  `state/notes/FIX-UX-KANJI-PHANTOM-READY-001.md:96` says "No harness change was
  needed", but the shipped code commit adds `holdUntil`/`releaseHeld` to
  `apps/desktop/src/journeys/harness.tsx`. The code commit and the KANBAN row disclose
  the reason honestly (the full suite outran `delayOnce`'s 40 ms timer on an otherwise
  green tree); only the ceremony-banked notes were never amended. One dated addendum
  line fixes it. Documentation drift only — the harness change itself is in-scope
  proof infrastructure, additive, and green in the reviewer's full-suite re-run.
- **OBS-2 — measurement colour on the premise.** At base an EXPLICIT
  `kanjiAvailable={null}` already withheld the card (null is falsy in the shipped
  truthiness filter, measured in P3). The phantom came specifically from the
  destructuring default and the optimistic state — both fixed. The premise prose is
  accurate; this is precision for the archive, nothing to change.
- **OBS-3 — a now-unreachable defensive arm.** With the gate, the phonology effect's
  `ok:false` branch cannot fire (the gate guarantees a non-null `selectedPack` before
  the call). The shipped comment says so and keeps the branch deliberately. No action.
- **OBS-4 — the recorded out-of-scope inaccuracy is live and reproducible, and no
  ROADMAP card names it.** With the gate, a selected pack the installed records do not
  report now shows "The selected pack declares no pronunciation contrasts yet, so
  there is nothing to practice here." — attributing the absence to the pack's declared
  contrasts rather than to the pack not being on the device (grep of
  `tasks/ROADMAP.yaml` at this review tree finds no card for it; the board itself is
  not readable from a worker context, so the planner's "a separate FIX card was
  stocked" claim could not be confirmed from the repo). Recommend the planner verify
  that card exists — it needs new learner copy, so it is an owner-touch item, not a
  code defect in this lane.
- **OBS-5 — reviewer's own run errors, self-reported.** (a) The first probe run had
  two reviewer bugs: the settled flag was read synchronously at return time (so every
  arm reported the in-flight value) and one base-mode expectation wrongly assumed the
  base offered on an explicit `null` — 2 false reds at base mode, fixed, valid runs
  banked. (b) A truthiness column in the P1 log line was built with `String()` first
  (`String(null)` is a truthy string) — fixed and re-banked before the valid runs.
  (c) The first `validate_handoff` invocation used system python and died with
  `No module named 'referencing'` (EXIT=2) — a reviewer harness error, not a lane
  finding; the repo venv run at the close tree PASSED.

## Reproduce

```
git -C /home/hunter/game-dev/LTS worktree add <scratch>/wt-base --detach d95c618f
git -C /home/hunter/game-dev/LTS worktree add <scratch>/wt-lane --detach a35a50a1
# symlink <scratch>/wt-*/node_modules and <scratch>/wt-*/apps/desktop/node_modules
cp state/evidence/REVIEW-FIX-UX-KANJI-PHANTOM-READY-001/reviewer-kanji-probe.test.tsx \
   <scratch>/wt-base/apps/desktop/src/__review_kanji_probe.test.tsx
cd <scratch>/wt-base/apps/desktop && PROBE_EXPECT=base \
  PROBE_OUT=<scratch>/probe-base.log npx vitest run src/__review_kanji_probe.test.tsx
# tip direction: same file in the wt-lane tree with PROBE_EXPECT=tip
# red proof: overlay the code commit's 4 test files onto wt-base, then
# npx vitest run src/hub.test.tsx src/session-chrome.test.tsx src/journeys/kanji-availability.journey.tsx
/home/hunter/game-dev/LTS/.venv/bin/python state/evidence/REVIEW-FIX-UX-KANJI-PHANTOM-READY-001/reviewer-contrast-gate-census.py
```
