# REVIEW-ARCH-HOTSPOT-2026-12-27 — two-axis verdicts

Reviewer card: board t_cf56a49e (planner stock 2026-12-28 01:15, step 4b, prio 9).
Reviewed lane: ARCH-HOTSPOT-2026-12-27 (board t_e20082ab), ceremony epoch
bda552f3, base 03335654, code 52009046, evidence f56c27be, ledger close
64f6ebf1. Reviewer fixed nothing.

## VERDICT

AXIS A (SPEC): **APPROVED (PASS)** — 0 blocking defects.
AXIS B (STANDARDS): **APPROVED (PASS)** — 0 blocking defects.
FIX cards spawned: **none**. Standing review-debt queue head DISCHARGED
(no further queue items recorded by the REVIEW-ARCH-HOTSPOT-2026-12-26 row).

## AXIS A evidence (independent, git-blob-sourced)

A1 — premise re-derived by the reviewer's own declaration-shaped census
(`a-review-proof.py census`, criterion printed in the log headers): every
module-level `const NAME: TYPE = {` with TYPE containing "Props" in a
git-blob .ts/.tsx under apps/desktop/src, extracted by a string/comment-aware
bracket-depth literal parse; inert subset = keys with `null` or `() =>`-stub
values. At base 03335654: TYPE-CORE type=ScenarioPanelProps decls=2
common_inert_core=11 over exactly
['apps/desktop/src/a11y.test.tsx', 'apps/desktop/src/scenario.test.tsx']
(`a-census-base-03335654.log`). At tip 52009046: zero ScenarioPanelProps
declarations remain anywhere in src (`a-census-tip-52009046.log`). Premise
independently true; no naive tree-wide grep used.

A2 — pure move proven by an algorithm DIFFERENT from the lane's
verify_scenario_fixture_fold.py (lane: working-tree tip reads + 11 declared
line strip-match; reviewer: blob-vs-blob sha-pinned `git show`, bracket-depth
object-literal parse, per-key EFFECTIVE-props merge under the fixture spread
order `{...props, ...defaults}`, EXHAUSTIVE changed-line classification).
`a-proof-normal.log` (exit 0, 19 PASS): fixture absent at base (new file);
exactly 3 files touched +28/-27; fixture signature
`scenarioPanelStubProps(Pick<ScenarioPanelProps, "scenarios" | "active">):
ScenarioPanelProps`, spread-first with the 11 inert defaults in order;
effective key ORDER identical base vs tip (13 keys) at BOTH call sites;
per-key effective value text 13/13 identical at scenario.test.tsx AND
a11y.test.tsx (a11y `active` shorthand survives as shorthand); every changed
line classified into import/decl-head/inert-delete/closer with zero stray
(counts 1/2/11/2 and 3/2/11/2) — so no behaviour or assertion edit anywhere
else; assertion multisets identical (87 lines scenario.test.tsx, 25 lines
a11y.test.tsx); exactly one builder call per test file, no inert residue in
the test files, fixture declares each default exactly once.

A3 — non-vacuity twice. Reviewer tamper flipping the fixture default
`outcome: null` -> `outcome: "tampered"` reddens the reviewer proof naming
`outcome` at both call sites (`a-proof-tamper.log`, rc=1,
`BROKEN KEYS: outcome`). The lane verifier (verbatim copy with only the REPO
constant repointed to the scratch worktree) reproduced GREEN at tip
(rc=0, `a-lane-verifier-green-at-tip.log`) and RED under the same single
tamper (rc=1, AssertionError 'tip fixture core is not a verbatim move',
`a-lane-verifier-tamper.log`). Main-tree blob pins before/after identical:
scenario-test-fixture.ts c4f1f2f0…, scenario.test.tsx 9f47f060…,
a11y.test.tsx ec5a0453… — LIVE TREE UNTOUCHED.

A4 — one-fold ceiling. Exactly one shared-fixture fold in the diff (one new
fixture file, two call sites). Reviewer census at tip still reports the only
remaining declaration duplicate (PracticeRunnerProps, 2 inert common core,
a11y.test.tsx + practice.test.tsx) unchanged between base and tip — nothing
else was silently folded. The three lane-banked families (b/c/d in sites.txt:
settings speechModels 9/9, fake-engine bridge 10/10, dashed-circle SVG 10/10
normalized matches with exact spans) are untouched by the 3-file scope.

## AXIS B evidence

B1 — epochs monotonic by committer epoch 1798401876 < 1798403887 < 1798405177
< 1798405611 < 1798405808 (bda552f3 < 03335654 < 52009046 < f56c27be <
64f6ebf1); all five are ancestors of HEAD. All 14 lane evidence paths exist
by exact name in the close tree 64f6ebf1 (count 14/14). churn-scan.txt is a
449,383-byte committed blob, byte-size identical at close and HEAD.
(`b1-b2-census.txt`)

B2 — foreign-ledger census: code 52009046 and evidence f56c27be touch NO
ledger file at all (deleted=0); close 64f6ebf1 deletes exactly 8 lines, all
in ARCH-HOTSPOT-2026-12-27's own slots (its task-state title/status/attempts/
notes/evidence block, its KANBAN stocked row, its ROADMAP title line);
planner ceremony bda552f3 deletes 0 lines (pure addition). Zero foreign
ledger lines. optional_tasks pairing for ARCH-HOTSPOT-2026-12-27 verified in
the ROADMAP execution_scope at the close tree. validate_handoff
--require-explicit-ledger-records with the repo venv exits 0 BOTH at 64f6ebf1
(detached worktree) and on the review tree, with the identical 7 pre-existing
WARNs on both (examples/minimal-language-pack fixture; optional-task-no-record
AI-001, PLAT-002, ADV-001, WEB-001, STORY-LISTEN-001; the scope-honesty note)
— none naming the lane card; named, not converted.
(`b-validate-at-64f6ebf1.log`, `b-validate-at-review-tree.log`)

B3 — FE battery re-run claim-for-claim, drift proven empty first:
`git diff --name-only` over packages/, pnpm-lock.yaml, apps/desktop/package.json
is EMPTY for base..tip AND base..HEAD. Scratch worktrees at tip and base with
BOTH node_modules symlink farms (repo root + apps/desktop, incl. hidden .bin,
plus per-package node_modules farms; @openlang/ui repointed to each worktree's
own packages/ui; react resolution smoke-tested; no pnpm install run):
tsc --noEmit exit 0 at tip AND base; FULL desktop vitest 91 files / 799 tests
exit 0 at tip AND at the independent base re-measurement — zero delta,
matching the lane claim exactly; eslint --max-warnings 0 on the 3 touched
files exit 0; prettier --check on the 3 touched files exit 0;
tools/audit_learner_copy.py 0 findings exit 0. Full un-piped logs banked as
battery-*.log.

## OBS list (non-blocking)

- OBS-1: the reviewer's declaration census sees one duplication family NOT in
  the lane's candidate pool: PracticeRunnerProps declarations in
  a11y.test.tsx and practice.test.tsx share a 2-pair inert core (identical at
  base and tip, untouched by the lane). Not a defect (the lane contract is
  one MEASURED selected fold, not an exhaustive sweep); banked here as a
  future ARCH-HOTSPOT candidate.
- OBS-2: reviewer harness self-disclosure — the first proof run died on two
  reviewer-side bugs (a comment-strip/brace-index offset and an asymmetric
  value normalization) and one expected-absence crash (fixture has no base
  blob), all fixed before the verdict; the base-blob crash was converted into
  the PASS assertion 'fixture ABSENT at base'. No lane impact.
- OBS-3: validate_handoff's 'data files checked' counter differs between the
  close worktree (7839) and the full review tree (14770) — known
  environment-sensitive counter (REVIEW-ARCH-HOTSPOT-2026-12-26 OBS-2
  precedent); the verdict rests on exit code + identical WARN set.
- OBS-4: churn-scan.txt size named honestly: 449,383 bytes committed (a raw
  14-day git log, kept as the census record per lane convention).
- OBS-5 (positive): every lane claim verified by this review reproduced under
  independent re-measurement — 91/799 both sides, +28/-27, 3 files, the 11
  physical inert lines, the sites.txt candidate measurements, validator exit 0
  at close and pre-ledger. No claim required correction.

## Reviewer shas

ceremony commit, evidence commit and this ledger-close commit are named in the
task-state record and the KANBAN row. SIM: none (review lane touched only
ledger/evidence artifacts, no harness/config/skills/tooling).
