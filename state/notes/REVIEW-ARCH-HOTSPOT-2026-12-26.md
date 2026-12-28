# REVIEW-ARCH-HOTSPOT-2026-12-26 — review contract (planner step 4b, two-axis Pocock)

Board `t_d00ce7e5`, priority 8. Reviewer lane: fixes nothing in the reviewed lane;
defects spawn FIX cards. Ledger/evidence-only card → no SIM entry.

Reviewed lane `t_ad764afe` = ARCH-HOTSPOT-2026-12-26 (CLOSED 2026-12-26 05:40 MST):
base `075c7388`, ceremony `1e3bce32`, code `cadcc1f5` (5 files, +41/-66 product
lines), ledger close `69dbe409`, post-close replay addendum `20949910`.
Lane evidence `state/evidence/ARCH-HOTSPOT-2026-12-26/` (12 files), lane contract
`state/notes/ARCH-HOTSPOT-2026-12-26.md`.

Lane claim under review: option (a) measured fold of the MyWordsPanel base-props
stub (3 nulls + draft + 8 no-op handlers) declared in exactly four mywords test
files into `mine-fixture.ts` as `minePanelStubProps`; guard census re-measure
sha-identical to the 12-25 bank (TOTAL 29, 24/3/1/1) so the 12-21 LEAVE-IT stands;
byte-exact replay from base (5 shipped files sha256-identical); negative control
reddens (exit 1, 5 FAILs); FE battery base 91 files / 799 tests, tip identical;
eslint 0, prettier 0, validate_handoff exit 0; four further duplication families
banked dated in gates.log S3 and left UN-folded (fold ceiling one).

## Ceremony deviation disclosure

The planner template's `NO ROADMAP entry` clause stays retired (unsatisfiable with
`validate_handoff.py`, which demands an `execution_scope.optional_tasks` pairing for
any `required_for_desktop_1_0: false` card). This card therefore ships the full
card-first ceremony: ROADMAP entry + optional_tasks pairing + task-state record +
notes contract + the planner-stocked KANBAN row, per precedent `a4da8ba7` and the
three predecessor review lanes (`REVIEW-ARCH-HOTSPOT-2026-12-23/24/25`).

## AXIS A — SPEC (re-derived from git blobs, never from lane prose)

- A1 premise: at `075c7388`, extract each file's props object literal by
  bracket-depth span parse over `git show` bytes (the lane used declared line
  spans), and measure per-file the stub-core key/value text, the indent-normalized
  identity across files, the 12-line/char counts, and the tree-wide declaring-file
  census (`git grep -l 'onStartNewReview: () => undefined'` over
  apps/ packages/ data-server/).
- A2 confinement: `git diff --name-status 075c7388..cadcc1f5` exactly 5 files; per
  path, classify EVERY changed line against the declared transform set T1–T5; zero
  assertion-token churn (per-file `expect(` counts base vs tip; assertion-token
  census over the whole deleted-line set); the four S3-banked families still
  present and unfixed at tip; the closed ladders (App.tsx, src-tauri/src/lib.rs,
  the split slice/wiring modules) untouched in the whole lane range.
- A3 semantic equivalence — reviewer algorithm DIFFERENT from the lane's
  line-survival verifier: build the EFFECTIVE props object per call site at base
  and at tip (fixture defaults ∪ call-site literal, later key wins, exactly the
  JS spread order) from parsed key→value-text maps, and prove per-key value-text
  equality after whitespace normalization for all four files. Non-vacuity: mutate
  one fixture default in a dedicated scratch worktree and prove BOTH the reviewer
  proof and the lane verifier redden; restore and prove green.
- A4 replay: run the committed driver `apply_fold.py` in a fresh detached worktree
  at `075c7388` plus the declared prettier step, and compare all 5 files' sha256
  with the `cadcc1f5` tree.

## AXIS B — STANDARDS

- B1 epochs ceremony < code < close < addendum, strict ancestry of every cited sha
  in HEAD, 12/12 lane evidence paths by exact name in the close tree and at HEAD.
- B2 zero foreign ledger lines in the ceremony/close/addendum diffs over
  tasks/ROADMAP.yaml, tasks/KANBAN.md, state/task-state.json; optional_tasks
  pairing present in the close tree;
  `validate_handoff.py --require-explicit-ledger-records` at `69dbe409` with the
  repo venv (pre-existing WARNs named, not counted as clean).
- B3 FE battery claim-for-claim at `cadcc1f5` in a scratch worktree with BOTH
  node_modules symlink farms, after proving packages/, pnpm-lock.yaml,
  apps/desktop/package.json and package.json drift empty over base..tip and
  base..HEAD: tsc --noEmit, full desktop vitest at tip AND an independent base
  re-measure at `075c7388` (lane claims identical 91 files / 799 tests), eslint
  --max-warnings 0 and prettier --check on the 5 touched files,
  tools/audit_learner_copy.py. Full un-piped logs banked.
- B4 verdict APPROVED / changes-requested per axis, blocking-defect count, FIX ids,
  OBS list, shipped shas, evidence paths.

## Gate tier

FE lane-tier only (tsc, vitest, eslint, prettier, audit_learner_copy). No cargo, no
release-tier sweep. `validate_handoff.py` runs with the repo venv.
