# REVIEW-ARCH-HOTSPOT-2026-12-26 — verdicts (two-axis Pocock review)

Card `REVIEW-ARCH-HOTSPOT-2026-12-26`, board `t_d00ce7e5` (planner step 4b,
priority 8). Reviewer run 2026-12-27 MST, repo `/home/hunter/game-dev/LTS`.

**VERDICT: AXIS A SPEC PASS + AXIS B STANDARDS PASS — APPROVED on both axes.
0 blocking defects, 0 FIX cards spawned, 5 OBS (all reviewer/posture notes; none
changes the reviewed lane's code).** The reviewer fixed nothing in the lane.

Reviewed lane `t_ad764afe` = ARCH-HOTSPOT-2026-12-26, CLOSED 2026-12-26 05:40 MST:
base `075c7388`, ceremony `1e3bce32`, code `cadcc1f5` (5 files, +41/-66 product
lines), ledger close `69dbe409`, post-close replay addendum `20949910`, lane
evidence dir `state/evidence/ARCH-HOTSPOT-2026-12-26/` (11 files at the close
commit, 12 at HEAD including `replay-check.txt`), 12 task-state evidence paths.

Reviewer shas: ceremony/ledger-open `79cd27f1`, then this card's evidence commit
and the ledger-close commit that follows it (both named in the KANBAN row,
tasks/KANBAN.md, and the board result).

Everything below is a live measurement from this run; no lane number was
recalled. Each claim names the banked artifact that carries it.

## AXIS A — SPEC

**A1 duplication premise re-derived from git blobs** (`a-proof-normal.log`, probe
`a-props-equivalence-proof.py` — bracket-depth props-object parse over
`git show` bytes; the lane sliced declared line spans):

- Base props literals found by parsing, not by span arithmetic: undo/feel/add-compact
  each exactly 13 props keys (items + the 12-key core); add-hint 14 keys
  (adds `kanaInput`, its `onDraftChange`/`onAdd` stateful).
- 12-line core (the 12 keys minus `items`) reproduces the lane's sites.txt shas
  exactly: `109566163feda41c` raw for BOTH undo and add-compact (raw-identical pair),
  `0672cf308dcbd78c` raw for feel, and `d0c4a6ac6220bbbd` indent-stripped for all
  three — the lane's sha convention (join with EOL + trailing EOL) reproduces,
  and so do its char counts 353 / 353 / 329.
- Indent-normalized value-text identity holds undo == feel == add-compact over the
  whole 12-key core. add-hint differs on exactly the two keys the lane declared as
  overrides (`onDraftChange`, `onAdd`); see OBS-4 for the 9-vs-10 count convention.
- Declaring-file census `git grep -l 'onStartNewReview: () => undefined'` over
  apps/ packages/ data-server/: **base exactly 4** (the mywords quartet),
  **tip exactly 1** (`mine-fixture.ts`).

**A2 the shipped diff is confined to one fold** (`a2-confinement.txt`):

- `git diff --name-status 075c7388..cadcc1f5` product side = exactly the 5 shipped
  files (`mine-fixture.ts` + the four mywords tests); the code commit's own stat is
  +41/-66 product lines. The whole lane range base..addendum adds nothing outside
  this card's evidence dir and its three ledger files.
- Per-file `expect(` counts identical base vs tip: undo 13, feel 40, add-compact 15,
  add-hint 21 (measured on both trees).
- Assertion-token census over the code commit's ENTIRE deleted-line set = **0**.
- Closed decisions not re-litigated: `git log 075c7388..20949910` over `App.tsx`,
  `src-tauri/src/lib.rs` and `apps/desktop/src/app/` is EMPTY (the APP-SPLIT-003
  residuals and SPLIT-RUST-LIBRS-001 stay closed).
- One-fold ceiling: the four gates.log S3-banked families live in
  `scenario.test.tsx`, `a11y.test.tsx`, `settings.test.tsx`,
  `settings-test-fixture.ts`, `history-screens.tsx`, `mobile-screens.tsx`,
  `empty-state.tsx`, `onboarding.tsx` — `touched_by_lane_diff=0` for all eight, and
  live witnesses still show the duplicates at `cadcc1f5`
  (`ScenarioPanelProps` in both scenario.test.tsx and a11y.test.tsx,
  `strokeDasharray="3 4"` in both empty-state.tsx:28 and onboarding.tsx:408,
  `speechModels` in both settings.test.tsx and settings-test-fixture.ts).

**A3 behavior equivalence — reviewer algorithm DIFFERENT from the lane's**
(`a-props-equivalence-proof.py` → `a-proof-normal.log`, RESULT: PROVEN exit 0):
the EFFECTIVE props object was rebuilt per call site — base = the parsed base
literal; tip = fixture defaults overlaid by the call-site literal (later key wins,
matching the JS spread order exactly; shorthand `draft` normalized to `draft: draft`
then resolved through the file's local alias) — and compared key-by-key on
whitespace-normalized value text:
undo 13/13 keys IDENTICAL, feel 13/13, add-compact 13/13, add-hint 14/14
(call-site overrides enumerated: `draft, items, kanaInput, onAdd, onDraftChange`).
The fixture's `items: []` anchor is shadowed at 4/4 call sites (every call site
passes `items` in its own literal), so the disclosed tsc `items`-anchor correction
is unobservable, as the lane claimed. The single `...over` spread count matches the
base literal per file (1/1/1/0), so no call site lost or gained a dynamic-prop path.

Non-vacuity, two ways:
- Reviewer proof: `PROBE_TAMPER=1` mutating one fixture default
  (`onReveal: () => undefined` → `() => null`) reddens it naming EXACTLY `onReveal`
  (`a-proof-tamper.log`, exit 1 by design).
- Lane verifier reproduced by the reviewer: green at the untouched tip worktree
  (`a-lane-verifier-green-at-tip.log`, RESULT: PROVEN exit 0) and red with
  **exactly 5 FAILs** under the same one-default tamper in a dedicated scratch
  worktree (`a-lane-verifier-tamper.log`, exit 1) — the lane's negative-control
  claim (exit 1 / 5 FAILs) reproduces. The live tree was never mutated:
  `apps/desktop/src/mine-fixture.ts` sha256 `0610bf748f67228d…` equals the
  `cadcc1f5` blob before and after.

**A4 byte-exact replay reproduced** (`a-replay-apply.log`, `a-replay-prettier.log`,
`a-replay-sha-compare.txt`): the committed driver `apply_fold.py` run from a fresh
detached worktree at `075c7388` (pre-assertions all exact) plus the declared
prettier step yields all **5/5** shipped files sha256-IDENTICAL to the `cadcc1f5`
tree (`mine-fixture.ts 0610bf748f67228d…`, undo `c572bfe8fd6126bb…`, feel
`850097a965a0a6ad…`, add-compact `47fc663804042f2b…`, add-hint `8536e2977efa7b0d…`).

**A5 guard census (LEAVE-IT stands)** — the committed 2026-12-21
`classify_guard_shapes.py` re-run verbatim by the reviewer at `cadcc1f5`
(`a4-guard-shapes-tip-cadcc1f5.txt`) is byte-IDENTICAL to the lane bank
(`diff` empty; sha256 `8c68990a8de38a36f2bca730a23730a09632b4394d53b743d6eee71d570df5d1`
for reviewer output, the 12-26 bank AND the 12-25 bank), TOTAL 29 with
24 bare return / 3 set-state-then-return / 1 return null / 1 throw, line numbers
included. The 12-21 LEAVE-IT adjudication stands; nothing was re-opened.

## AXIS B — STANDARDS

**B1 epochs / ancestry / evidence paths** (`b-epochs-evidence-paths.txt`):
ceremony 05:34:31 < code 05:36:51 < close 05:39:23 < addendum 05:40:04, strictly
monotonic and each commit parented on the previous (`20949910←69dbe409←cadcc1f5←1e3bce32←075c7388`);
all five cited shas ANCESTOR-OK in HEAD; **12/12 task-state evidence paths exist by
exact name in the close tree AND at HEAD**.

**B2 ledger hygiene** (`b-foreign-ledger-census.txt`): the code commit and the
replay addendum touch ZERO ledger lines. The ceremony commit's single deleted ledger
line is its own `active_task: null` → own card flip; the close commit's five deleted
lines are all its own card (`active_task` back to `null`, own `in_progress` → `done`,
own notes line, own evidence list, own KANBAN row). Zero foreign lines.
`execution_scope.optional_tasks` pairing for `ARCH-HOTSPOT-2026-12-26` verified by
`yaml.safe_load` IN the close tree, and at the close tree zero
`required_for_desktop_1_0: false` tasks are missing from the pairing.

**B2 validator**: `validate_handoff.py --require-explicit-ledger-records` with the
repo venv at the close commit `69dbe409` — **exit 0, HANDOFF VALIDATION PASSED**, 7
WARNs, all pre-existing (manifest fixture, five optional-task no-ledger WARNs
AI-001/PLAT-002/ADV-001/WEB-001/STORY-LISTEN-001, scope note); NONE names
ARCH-HOTSPOT-2026-12-26 (`b-validate-at-69dbe409.log`). Green again on the reviewer
tree with the same 7 WARNs after this card's ceremony (`b-validate-at-review-tree.log`).

**B3 FE battery re-run claim-for-claim by the reviewer** in scratch worktrees with
BOTH node_modules symlink farms, after proving the drift precondition empty over
base..tip and base..HEAD (`battery-drift-check.txt`, `battery-summary.txt`):

| gate | at tip `cadcc1f5` | at independent base `075c7388` |
| --- | --- | --- |
| `npx tsc --noEmit` | exit 0 (`verify-tsc-tip-cadcc1f5.log`) | exit 0 (`verify-tsc-base-075c7388.log`) |
| full desktop `vitest run` | **91 files / 799 tests** passed (`verify-vitest-tip-cadcc1f5.log`) | **91 files / 799 tests** passed (`verify-vitest-base-075c7388.log`) |
| `eslint --max-warnings 0` (5 touched files) | exit 0 (`verify-eslint-tip.log`) | not claimed by the lane |
| `prettier --check` (5 touched files) | exit 0, "All matched files use Prettier code style!" (`verify-prettier-tip.log`) | not claimed by the lane |
| `tools/audit_learner_copy.py` | exit 0, 0 findings, 78 source + 1872 pack files (`b-audit-learner-copy-tip.log`) | — |

Counts, failure sets and durations are in the un-piped logs. The reviewer's base and
tip vitest totals are IDENTICAL at 91 files / 799 tests, exactly as the lane claimed
(no drift, no test gained or lost by the fold).

## OBS list (non-blocking)

- **OBS-1 reviewer harness note, not a lane finding**: the reviewer's first battery
  pass launched `prettier --check` from the worktree root with `src/...` paths and
  exited 2 ("No files matching the pattern") — a cwd error in the reviewer harness.
  The banked `verify-prettier-tip.log` is the corrected run from `apps/desktop`
  (exit 0); `battery-summary.txt` keeps the `prettier-tip exit=2` line visible
  because evidence logs are append-only records.
- **OBS-2 validator file-count is environment-sensitive**: the close-commit detached
  worktree reported "7839 data files checked" while the full working tree reported
  "14770 data files checked" for the same tree semantics. Exit code and WARN set are
  identical and are what the verdict rests on, per the standing measurement rule.
- **OBS-3 the lane's two vitest logs share `Start at 05:37:22`**, i.e. the base
  worktree run and the post-fold run were concurrent. Isolation still holds (the
  base run measured a detached worktree at `075c7388`, the post run the committed
  tree), and the reviewer's independent sequential re-runs give the same 91/799 on
  both trees — so the claim survives, but a reader should know the lane's pair was
  not sequential.
- **OBS-4 count-convention note on sites.txt**: for add-hint the lane banked a
  "shared subset 9 lines (3 nulls + 6 noop handlers)". Pure value-text comparison
  against undo gives 10 shared core keys (`draft` is a local alias in add-hint, so
  the lane excluded it too). Both figures are correct under their own convention;
  recorded so a later pass does not read them as a discrepancy.
- **OBS-5 positive note**: the lane self-disclosed its two probe-side first-run
  FAILs and the mechanically-forced `items: []` cast anchor in gates.log S4 instead
  of silently widening the declared transform set. Verified independently — the
  committed driver carries the final shape and replays the shipped tree byte-exact,
  and the anchor is shadowed at all four call sites.

## Disposition

No defect requires code change, so no FIX card is spawned. Review-debt item
`ARCH-HOTSPOT-2026-12-26` is **DISCHARGED**. Next recorded review-debt item for a
future planner slot: `ARCH-HOTSPOT-2026-12-27` (code `52009046`, closed
2026-12-27 14:12). Reviewer changed zero product code; ledger/evidence-only card, so
no SIM entry per the sim-changelog rule.
