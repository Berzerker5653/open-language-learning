# REVIEW-ARCH-HOTSPOT-2026-12-25 — two-axis Pocock verdicts

Reviewer lane: board `t_a004d5ed`, profile default, 2026-12-26.
Reviewed lane: board `t_b738b9a5` (ARCH-HOTSPOT-2026-12-25, CLOSED
2026-12-25): base `cc9ae40a`, card-first ceremony `6b4d8d6d`, code
`f0b4ecfe` (journeys/harness.tsx + free-speaking.journey.tsx +
free-writing.journey.tsx ONLY, +29/-40), ledger close `ecd228f0`.
Everything below derived from the commits and the repo tree, never from
prose. Reviewer fixed nothing.

## VERDICT

**AXIS A SPEC PASS + AXIS B STANDARDS PASS — APPROVED.
0 blocking defects, 0 FIX cards, 3 OBS.** Standing review-debt item
(head of the queue) DISCHARGED.

Reviewer environment: detached worktrees under
`~/.hermes/cache/scratch/rev-arch25/` (`wt-tip` @ `f0b4ecfe`, `wt-base` @
`cc9ae40a`, `wt-close` @ `ecd228f0`); root + `apps/desktop/node_modules`
symlinked from the main tree (never pnpm-installed in a worktree —
FIX-PNPM-BIN-SHIM-POISON-GUARD-001 precedent). Symlink fidelity precondition
PROVEN: `packages/` + `pnpm-lock.yaml` + `apps/desktop/package.json` drift
over `cc9ae40a..f0b4ecfe` = 0 lines, AND over `cc9ae40a..HEAD` = 0 lines
(`battery-drift-check.txt`) — so the farm is byte-equivalent for BOTH
worktree runs. The live tree was never built in.

## AXIS A (SPEC) — every promised check re-derived

### A1. Duplication premise re-measured at base — PASS

`a2-independent-move-proof.py` (committed here) extracts the
`WRITE_COMMANDS` array literal from the `git show cc9ae40a` blobs of BOTH
journeys under the lane's declared block normalization (decl line through
`];` inclusive, newline-joined + trailing newline):

- free-speaking 16 lines / 321 chars, sha256
  `a7b05b1a5e65163e82ffedbb14a69bb64bfdeb6386be5c78b8d005f5f8b79cc4`
- free-writing identical bytes, identical full sha (not just the banked
  prefix — the full 64-hex value in `write_commands_sites.txt` reproduces).
- Tree-wide declaration census at base: exactly **2 declaring source files**
  (the two journeys), counted as declaration-shaped lines (`const
  WRITE_COMMANDS = [` at column 0); 3 additional string-level hits are
  evidence-bank/probe QUOTATIONS (see OBS-1).

### A2. Verbatim move proven — independent algorithm — PASS

Algorithm family different from the lane's `verify_write_commands_fold.py`
(line-prefix slice + raw sha): reviewer reads every version from a GIT BLOB
pinned to a commit, locates the array by a string-aware BRACKET-DEPTH scan
from the binding occurrence (quote/escape aware, no line-prefix assumption),
parses the literal at JSON level (prettier's trailing comma disclosed) and
asserts **element-by-element equality — order AND every string literal — of
the tip `journeys/harness.tsx` block against BOTH base copies: 14/14
elements equal each side.**

Declared transform set EXHAUSTS the whole-file diffs (per-side
region-classified difflib walk, autojunk=False):

- free-speaking changed lines: import re-wrap 10, blank 1, doc-comment 2,
  declaration 16 — zero undeclared;
- free-writing: import 2, blank 1, doc-comment 2, declaration 16 — zero
  undeclared;
- harness.tsx added lines: blank 1, doc-comment 2, declaration 16 — zero
  undeclared.
- The `export ` prefix appears only on the const line (span equality after
  prefix strip); doc comments verified as the declared generalization:
  base pair differs only in the flow name ("The free-speaking flow" / "The
  free-writing flow") and the tip carries the single generalized "Free-
  practice flows may not invoke ANY of them."
- Reviewer-side negative control (single-entry tamper of the element list):
  **REDDENS** the equality check.

### A3. No behavior change — PASS (`a3-no-behavior-change.txt`)

- Per-path `git diff cc9ae40a..f0b4ecfe`: zero +/- lines touching
  `includes(c.cmd)`; blob counts 2+2 usage sites per journey at BOTH base
  and tip.
- Both journeys import `WRITE_COMMANDS` from `./harness` at tip (prettier-
  wrapped multi-line import parsed statement-wise — the exact blind spot
  the lane disclosed fixing in its own probe).
- Exactly 1 declaration tree-wide at tip (same declaration-shaped
  criterion; the one quote hit is the lane's own bank dump in
  `write_commands_sites.txt`).
- Assertion-token census over the code commit's FULL 40-line deleted set
  (expect/assert/toBe/toEqual/toContain/toMatch/toHaveLength/describe(/it(/
  test( + truthiness): **0 hits** — the deleted-line listing in the log is
  imports + doc comments + the two declarations.

### A4. Guard re-measure — PASS (`a4-guard-shapes-tip-f0b4ecfe.txt`, `a4-bank-comparison.txt`)

The committed 2026-12-21 `classify_guard_shapes.py` re-run VERBATIM at
`f0b4ecfe` in the scratch worktree: TOTAL 29, per-site shape census
24 bare-return / 3 set-state-then-return / 1 return-null / 1 throw. The
reviewer run is BYTE-IDENTICAL to the lane bank (body sha16
`8c68990a8de38a36` = `guard-shapes.txt`).

Cross-bank `(file, shape)` multisets are EQUAL against all four banks
(lane 12-25, 12-21, 12-23, and the 12-24 reviewer's `faa2950e` run) —
zero SHAPE drift. Line-only drift re-derived per occurrence: vs 12-21 and
12-23 banks, 10 of 29 lines drifted (App.tsx 835→839, 1242→1246,
1250→1254, 1840→1911; onboarding-slice 283→296, 316→329, 361→374,
399→412, 460→473, 474→487 — exactly the lane's disclosed list); vs the
12-24 reviewer bank only App.tsx 1859→1911. Attribution re-derived: the
four named merged lanes all landed AFTER the 12-23 bank commit (f7006978,
12-23 02:16) and BEFORE base, touching exactly the drifted files —
6d952535 (12-23 16:30, App.tsx), c7387f18 (12-23 15:44,
onboarding-slice.ts), 92c40b47 (12-24 22:26, App.tsx), 18da5f2c (12-24
22:47, App.tsx). LEAVE-IT adjudication stands, not re-opened.

### A5. One-fold ceiling AT THE CODE COMMIT — PASS (a3 log, A5 section)

- `f0b4ecfe` touches exactly the three named files (+29/-40).
- The childNodes/collectButtons tree-walk pair is STILL PRESENT AND
  UNFIXED at `f0b4ecfe` — independently defined in `onboarding.test.tsx:71`
  and `home.test.tsx:362` (4 collectButtons mentions each).
- The later fold `9510b950` (FIX-TEST-TREEWALK-DEDUPE-001, same day
  11:20:58, `test-tree-walk.ts` +42/-42) is a DESCENDANT of `f0b4ecfe` and
  NOT inside the lane range `cc9ae40a..ecd228f0` (which holds exactly
  `6b4d8d6d`, `f0b4ecfe`, `ecd228f0`) — neither charged to nor credited to
  this lane.

## AXIS B (STANDARDS) — PASS (`b-epochs-evidence-paths.txt`, `b-validate-*.log`, battery logs)

- **Epochs:** board card `t_b738b9a5` created 2026-12-25 04:57:13 <
  ceremony `6b4d8d6d` 05:12:08 < code `f0b4ecfe` 05:13:56 < ledger
  `ecd228f0` 05:16:22 — strictly increasing.
- **Evidence paths:** all 9 paths in the lane's task-state record (8
  evidence files + notes contract) EXIST in the `ecd228f0` tree and on
  disk by exact name.
- **Zero foreign ledger lines:** ceremony 31 added / 1 deleted — the single
  deleted line is this card's own `active_task` slot line; close 9 added /
  4 deleted — all four are this card's own lines (active_task flip,
  status flip, its IN-PROGRESS notes, its KANBAN row). No added line
  carries a different task id.
- **Pairing:** `execution_scope.optional_tasks` contains
  `ARCH-HOTSPOT-2026-12-25` IN the `ecd228f0` tree.
- **Validator:** `validate_handoff --require-explicit-ledger-records` at
  the close tree (repo venv): **exit 0**, HANDOFF VALIDATION PASSED, 0
  FAILs, exactly the 7 PRE-EXISTING WARNs (manifest fixture; optional tasks
  AI-001/PLAT-002/ADV-001/WEB-001/STORY-LISTEN-001 no-ledger; scope
  disclaimer) — none naming this card. Green again on the review tree
  (`b-validate-at-review-tree.log`). The `N data files checked` counter is
  environment-sensitive (7835 in the close worktree vs 14766 banked by the
  lane in a fuller tree) — exit code and FAIL set are the gate, per repo
  precedent.
- **Battery claim-for-claim at `f0b4ecfe`** (scratch worktree, both
  symlink farms, full un-piped logs banked): `tsc --noEmit` exit 0;
  full desktop `vitest run` **91 files / 796 tests**; independent base
  re-measurement at `cc9ae40a` **91 / 796 — IDENTICAL**; eslint over the
  three touched files `--max-warnings 0` exit 0; prettier `--check` over
  the three touched files clean. Base-side `tsc` re-run also exit 0.
- **Negative-control evidence adjudication (OBS-2):** the card's premise is
  that the tamper arm is "CLAIMED in gates.log" with no standalone output
  file in the lane dir. Measured nuance: the claim is NOT bare prose — the
  committed `proof-run.txt` carries the script's captured line
  `negcontrol OK: single-entry tamper of the harness copy reddens the byte
  check`, the arm is a deterministic part of the committed script, and the
  reviewer re-ran the same arm independently (reddens). VERDICT: evidence
  SUFFICIENT by this repo's standards (captured output, not prose); recorded
  as OBS, not DEFECT — future lanes should still prefer a named
  negative-control bank so the arm is greppable by filename.

## OBS

- OBS-1 (census criterion): the lane's "2 declaring files tree-wide" holds
  under a declaration-shaped census (column-0 `const WRITE_COMMANDS = [`),
  but a naive string grep at base finds 5 hits — 3 are evidence-bank /
  probe quotations (regex text in `ARCH-HOTSPOT-2026-12-23/deep_measure.py`,
  indented dumps in the 12-24 dup_probe banks), and the lane's own verify
  script scopes its census to `apps/desktop/src`. Claim true under both the
  scoped and the declaration-shaped criterion; stating the criterion in the
  bank file would make future re-measures mechanical.
- OBS-2 (negative-control shape): see AXIS B — sufficient, not a defect;
  preference recorded for a dedicated bank file.
- OBS-3 (disclosure quality, positive): the lane's gates.log S4 disclosed
  two first-run probe FAILs (git-grep character-class bug; single-line
  import regex blind to prettier wrap) and proved them probe-side; the
  committed verify script carries the fixed forms (`-F`, multi-line import
  regex) and the reviewer's independent probe agrees byte-for-byte with the
  corrected conclusions. Exemplary self-disclosure, nothing to fix.

## Ledger disposition

Reviewer lane commits: ceremony `aed02a94` (ROADMAP entry +
`optional_tasks` pairing + task-state + notes + KANBAN row per precedent
`a4da8ba7`, deviation of the retired NO-ROADMAP clause disclosed in the
notes contract), evidence (this dir), ledger close (task-state done +
KANBAN row). Reviewer fixed nothing; no FIX cards needed; no sim entry
(ledger/evidence-only — nothing beyond product-tree state changed).
Remaining review-debt queue for future planner slots:
`FIX-TEST-TREEWALK-DEDUPE-001` (`9510b950`),
`FIX-UX-PRON-EMPTY-STATE-ACCURACY-001` (`2f0aeb9e`),
`FIX-PNPM-BIN-SHIM-POISON-GUARD-001` (`975e2ff4`, closed 2026-12-26),
`ARCH-HOTSPOT-2026-12-26` (`cadcc1f5`, closed 2026-12-26).
