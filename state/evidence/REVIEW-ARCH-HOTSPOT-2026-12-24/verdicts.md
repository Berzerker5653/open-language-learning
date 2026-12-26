# REVIEW-ARCH-HOTSPOT-2026-12-24 — two-axis Pocock verdicts

Reviewer lane: board `t_e6d44f51`, profile default, 2026-12-26.
Reviewed lane: board `t_0c2ff9e5` (ARCH-HOTSPOT-2026-12-24, CLOSED
2026-12-24): base `93a4abb6`, card-first ceremony `1127332f`, code
`faa2950e` (goal-map.tsx + home.tsx + modality-labels.ts ONLY, +60/-45),
ledger close `f4b4e848`. Everything below derived from the commits and
the repo tree, never from prose. Reviewer fixed nothing.

## VERDICT

**AXIS A SPEC PASS + AXIS B STANDARDS PASS — APPROVED.
0 blocking defects, 0 FIX cards, 3 OBS.** Standing review-debt item
(head of the queue) DISCHARGED.

Reviewer environment: detached worktrees under
`~/.hermes/cache/scratch/rev-arch24/` (`wt-tip` @ `faa2950e`, `wt-base` @
`93a4abb6`, `wt-close` @ `f4b4e848`); `node_modules` symlinked from the
main tree (never pnpm-installed in a worktree — FIX-PNPM-BIN-SHIM-
POISON-GUARD-001 precedent); symlink fidelity precondition PROVEN:
`packages/` + `pnpm-lock.yaml` + `apps/desktop/package.json` drift over
`93a4abb6..faa2950e` = **0 lines** (`battery-drift-check.txt`). The live
tree was never built in.

## AXIS A (SPEC) — every promised check re-derived

### A1. Import-graph claim, independent re-derivation — PASS

`reviewer_import_graph.py` (committed here) reads tracked `.ts`/`.tsx`
from **git objects** at each commit (`git ls-tree` + `git cat-file`),
parses import/export-from/bare/dynamic/require clauses by whole-content
quote-prefix scan with a module-clause-terminator rule (prose `from "x"`
occurrences in JSX text fail the terminator test), resolves `?query`
stripping + `.js`→`ts(x)` mapping, and computes SCCs with **Kosaraju**
(two-pass DFS over graph + reverse). Different family from the lane's
working-tree `os.walk` + first-`from`-match line parser + iterative
Tarjan, and from dup_probe.py. Banked run: `a1-import-graph.log`.

- base `93a4abb6`: repo-wide 180 modules / subset 165 — **exactly 1
  mutual pair** (`goal-map.tsx <-> home.tsx`) and **exactly 1 SCC of
  size >= 2** `{goal-map, home, path-view}`. The known base cycle is the
  scanner's built-in positive non-vacuity control: it FINDS what it must
  find.
- tip `faa2950e`: repo-wide 181 modules (+1 = the new leaf) / subset 166
  (matches the lane's stated 166) — **0 mutual pairs, 0 SCCs**.
- 9 unresolved relative specs are all `?raw` vite query imports or
  `./X.js`-form specifiers; after hardening the resolver for BOTH forms
  (run v2, banked) only the 1 genuine non-TS import (`styles.css?raw`)
  remains unresolved, and the SCC verdicts are UNCHANGED — a hidden cycle
  through a `.js`-form edge is measured impossible.

### A2. Pure-move proof — PASS

`reviewer_pure_move.py 93a4abb6 faa2950e` (committed; output
`a2-pure-move.log`), extraction by independent rules (docblock-up scan +
BRACE-BALANCE walk down from the modalityLabel signature; NOT the lane's
"first standalone `}` line" rule):

- base closure = home.tsx **lines 164-204, 41 lines, 1711 chars**,
  sha256 `c9ee8faec502f42d…` == the leaf block (modality-labels.ts lines
  14-54) sha256 — **byte-identical, no dedent even sanctioned**;
  independently reproduces the lane's 41-line/1711-char figures.
- `modality-labels.ts` carries **zero own imports** (zero-import leaf).
- tip home.tsx: compat re-export `export { RUNNABLE_MODALITIES } from
  "./modality-labels";` exactly **1**, total `./modality-labels`
  references exactly **2** (one internal import + the one re-export),
  residual closure definitions **0** — zero other residuals.
- goal-map imports the leaf, zero `from "./home"`.
- per-path git blob equality base..tip: `App.tsx` blob `df4c8eac` and
  `app/home-wiring.ts` blob `e38da78d` **byte-unchanged**, empty per-path
  diffs.
- file census `93a4abb6..faa2950e -- apps/desktop/src` = exactly the
  three named files.

### A3. Deviation premise re-count at base — PASS (premise CONFIRMED)

`git grep` census at `93a4abb6` (`a3-consumers-at-base.txt`):

- `RUNNABLE_MODALITIES`: defined home.tsx:171, SPREAD by MODALITY_LABELS
  at home.tsx:192; external consumers **App.tsx:31/:455** and
  **app/home-wiring.ts:16/:64** (2 external modules, 4 sites; the two
  journey hits are comment prose only) — site list identical to the
  lane's banked census.
- `modalityLabel`: goal-map imports it at :10 (the sole reverse edge) and
  uses it at :232/:241/:277; **home.tsx itself uses it at :778 and :851**
  — exactly the lane's correction of the 12-23 census (which counted
  only importers).
- Adjudication: hosting the closure in goal-map.tsx would require
  goal-map→home for `RUNNABLE_MODALITIES` (home already imports
  bandHeader/STATE_LABELS/GoalCard from goal-map at base, so the mutual
  pair survives — cycle UNBROKEN) or relocating an App-level exported
  verb contract into a view module. The measured deviation from the
  banked move-into-goal-map recipe HOLDS; the leaf-module fold is the
  smaller semantic decision. ("3 external consumers" in the ledger prose
  = the three external closure-consuming modules goal-map/App.tsx/
  home-wiring.ts; measured that way it is exactly 3.)

### A4. Guard re-measure — PASS (zero drift)

The committed `classify_guard_shapes.py` re-run in the `wt-tip` tree at
`faa2950e` (script taken from the main tree — the classifier itself is
committed in the evidence commit `f4b4e848`, which postdates the code
commit; see OBS-2): **TOTAL 29, 24 bare return / 3 set-state-then-return
/ 1 return null / 1 throw**. The full site list is byte-identical to the
lane's `guard-shapes-before.txt` INCLUDING line numbers (the three touched
files carry no guard sites), and the multiset of (file, shape) sites
equals the 12-21 bank's. Shape census matches the lane's stated
24-3-1-1 and the 12-21 bank exactly → the **LEAVE-IT adjudication stands
reaffirmed**; no shape drift → no defect.

### A5. One-fold ceiling / zero out-of-scope — PASS

`faa2950e` diff = exactly the three named files (A2 census; +60/−45 as
stated). Both other banked pairs still PRESENT UNFIXED at tip:
`WRITE_COMMANDS` at free-speaking.journey.tsx (3 sites) +
free-writing.journey.tsx (3 sites), and the `childNodes`/`collectButtons`
helper pair at onboarding.test.tsx:62/:71 + home.test.tsx:353/:362.

## AXIS B (STANDARDS)

- **Commit separation epochs** (git %ct): board card `t_0c2ff9e5` created
  1798105182 = 2026-12-24 02:39:42 < ceremony `1127332f` 02:45:53 < code
  `faa2950e` 02:48:07 < ledger close `f4b4e848` 02:51:31 — monotonic,
  card-first, code and ledger in separate commits.
- **Evidence paths**: the lane task-state record's `evidence` list = 11
  paths, all 11 EXIST on disk by exact name (missing: []).
- **Zero foreign ledger lines** in the three lane commits: `1127332f`
  deletes only `active_task: null` + `updated_at` (its own slot
  transition); `faa2950e` touches zero ledger files; `f4b4e848` deletes
  only its own record's status/notes/evidence lines, its own
  `active_task`/`updated_at` lines, and its own KANBAN row.
- **optional_tasks pairing**: `ARCH-HOTSPOT-2026-12-24` present in both
  ROADMAP tasks and `execution_scope.optional_tasks` **in the `f4b4e848`
  tree** (yaml.safe_load of `git show f4b4e848:tasks/ROADMAP.yaml`).
- **Validator at close**: `validate_handoff --require-explicit-ledger-records`
  in a detached worktree at `f4b4e848` → **exit 0**, exactly the same
  seven pre-existing WARNs (fixture + five optional-task-no-record +
  scope banner), none naming this card (`b-validate-at-f4b4e848.log`).
  Also exit 0 / 7 WARNs on the reviewer's post-ceremony tree
  (`b-validate-at-review-tree.log`).
- **Battery re-run claim-for-claim** (detached worktrees, symlinked
  node_modules, drift 0, full un-piped logs banked here):
  - `npx tsc --noEmit` at tip: **exit 0** (`verify-tsc-tip.log`)
  - `npx vitest run` (apps/desktop) at tip `faa2950e`: **Test Files 91
    passed (91) / Tests 795 passed (795), exit 0**
    (`verify-vitest-tip-faa2950e.log`)
  - reviewer's independent base re-measurement at `93a4abb6`: **91 files
    / 795 tests, exit 0** (`verify-vitest-base-93a4abb6.log`) — the
    lane's base→tip IDENTICAL 91/795 claim is REPRODUCED, base vs tip
    measured by this reviewer.
  - `npx eslint --max-warnings 0` on the three touched files: **exit 0**
    (`verify-eslint-tip.log`)
  - `npx prettier --check` on the three touched files: **exit 0**, "All
    matched files use Prettier code style!" (`verify-prettier-tip.log`)

## OBS (no FIX cards)

- **OBS-1** The lane's `verify_disentangle.py` check (c) is a DISJUNCTION:
  it passes if EITHER external consumer file imports `./home`, rather than
  requiring each known import site individually. Non-issue in practice
  (this review proved per-path blob equality for BOTH files), and their
  negative control proves the (b)/(d1)/(d2) checks load-bearing; recorded
  as proof-design polish.
- **OBS-2** The guard classifier is committed inside the lane's EVIDENCE
  commit `f4b4e848`, which postdates the code commit `faa2950e` — a
  future auditor re-running the committed classifier at the code commit
  must supply the script from a later tree (this reviewer ran
  main-tree-committed script @ `faa2950e` worktree cwd; result unaffected
  since the classifier scans cwd). Cosmetic ordering note; the
  evidence-commit shape is the repo norm.
- **OBS-3** The lane's S2 drift disclosure (line numbers moved for
  App.tsx + onboarding-slice sites between the 12-21 and 12-24 banks)
  was NOT independently re-derived line-by-line by this review; what this
  review proved is stronger where it matters: this re-run's (file, shape)
  site multiset equals BOTH banks' exactly, so shape drift — the only
  kind that could flip LEAVE-IT — is excluded.

## Ledger disposition

task-state `REVIEW-ARCH-HOTSPOT-2026-12-24` → done, `active_task` null;
KANBAN row closed with the remaining review-debt queue
(`ARCH-HOTSPOT-2026-12-25` `f0b4ecfe`, `FIX-TEST-TREEWALK-DEDUPE-001`
`9510b950`, `FIX-UX-PRON-EMPTY-STATE-ACCURACY-001` `2f0aeb9e`,
`FIX-PNPM-BIN-SHIM-POISON-GUARD-001` `975e2ff4`,
`ARCH-HOTSPOT-2026-12-26` `cadcc1f5`). Reviewer fixes nothing; no
defects, so no FIX cards. Reviewer card is ledger/evidence-only (no
harness/tooling changes) → no sim entry.
