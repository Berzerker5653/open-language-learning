# REVIEW-SPLIT-REACT-SURFACES-001-C — two-axis review verdicts

Reviewer: hermes-default (ai-assisted). Date: 2026-12-21. Board card `t_e1ed5434` (lane card `t_c32d4ce1`).
Method: Pocock two-axis (SPEC + STANDARDS). The reviewer re-ran every lane gate at the
reviewed tip in a detached scratch worktree, and built an independent proof in a DIFFERENT
ALGORITHM FAMILY than the lane's (TypeScript compiler-API AST traversals + fold/plumbing
canonicalization + SequenceMatcher, vs the lane's mechanical line-range carvers + boundary
asserts). No probe mutated the live tree.

## Verdict

**SPEC: PASS. STANDARDS: PASS. 0 defects, 0 FIX cards, 3 non-blocking observations.**
Reviewed tip `d00f3967` (lane: open `76ac175d`; code `e30882ef` + `61398a2d` + `663105db` +
`d00f3967`; ledger close `5c3d28ef`; measured base `b7b177a4`). The four slice hooks own
their state exactly as the contract's end-state demands, every claimed count reproduces,
the two deleted modules are really gone with zero importers, and the moved handler bodies
are behavior-identical modulo exactly the four plumbing transforms the contract declares.

## 1. Gate re-run (reviewer's own battery at d00f3967, detached worktree)

| gate | result |
| --- | --- |
| `npx tsc --noEmit` | exit 0 |
| `npx vitest run` (full) | exit 0 — **88 files / 756 tests** (exact base totals; zero regressions) |
| `npx eslint --max-warnings 0` (touched files) | exit 0 |
| `npx prettier --check` (touched files) | exit 0 |
| `python3 tools/validate_handoff.py --require-explicit-ledger-records` | exit 0 (the 3 WARNs — ADV-001, WEB-001, STORY-LISTEN-001 — are pre-existing optional-task records, none from this lane) |

node_modules was symlinked from the live tree after measuring ZERO dependency drift over
`d00f3967..HEAD` (the repo tracks no lockfile; both package.json manifests are byte-identical
across the range), so the battery ran against the reviewed source with known-identical deps.
Full output: `verify.log` §1.

## 2. Axis A — SPEC

**Ownership (measured by AST, per named state).** All 25 named `useState` declarations are
OUT of `App.tsx` and IN the claimed owner at `d00f3967`: the 10 `fw*` states in
`useFreeWritingSlice` (free-writing-slice.ts), `recording`/`attemptUrl`/`clipPlaying` in
capture-wiring, the 10 speech/mic/profileName states in `useOnboardingSlice`
(onboarding-slice.ts), and the 12 settings/audio states in `useSettingsSlice`
(settings-slice.ts) — verified set-equality, not name presence. `verify.log` §2.

**Deps shrink (AST interface member counts at d00f3967).** `CaptureWiringDeps` = 29,
`OnboardingSliceDeps` = 26, `SettingsSliceDeps` = 10, `FreeWritingSliceDeps` = 3 — the claimed
47→29 / 38→26 / 24→10 all reproduce. `OnboardingWiringDeps` and `SettingsAudioWiringDeps`
are ABSENT from the tree (the modules are gone). The base-side counts (47/38/24) are the
lane's measurements at `b7b177a4`; the reviewer confirmed the trajectory indirectly via the
`d00f3967` counts plus the per-commit `useState` census below.

**Trajectory (measured at every commit).** App.tsx lines 3,296 → 3,280 → 3,269 → 3,177 →
3,065. `useState` declarations 172 → 162 → 159 → 149 → 137 — each per-slice delta (10/3/10/12)
is exactly the claimed moved set. The record's base figure "173 useState" counts the react
IMPORT token (172 declarations + import); the "137" at the tip is the declaration count —
both reproduce. `verify.log` §5.

**Deletions are real and clean.** `git log --diff-filter=D` since the lane opened:
`app/onboarding-wiring.ts` deleted at `663105db`, `app/settings-audio-wiring.ts` deleted at
`d00f3967`. AST import-graph scan at `d00f3967`: zero importers of either module anywhere
under `src`; the only remaining textual mentions are honest "(... deleted)" provenance
comments in App.tsx, the slice doc headers, and loading-feel.test.tsx. Old hook names
(`useOnboardingWiring`/`runOnboardingWiring`/`useSettingsAudioWiring`/`runSettingsAudioWiring`)
return ZERO hits across the whole tree including `journeys/`. `verify.log` §7.

**Nothing out of scope.** The four code commits touch exactly `App.tsx`, the two deleted
wiring modules, the three new slice modules, `capture-wiring.ts`, and `loading-feel.test.tsx`
— zero pack/engine/data-server touches, zero new components, zero test deletions. The App-side
public surface kept by call sites (`FreeWritingPanel` props, panel wiring) is unchanged.

**Nothing missing / no weakened pins.** The only test touched (loading-feel.test.tsx, slices
3+4) re-pinned every superseded App-wrapper pin IN THE SAME COMMIT onto the slice hook, with
the supersession documented in the test comment and the strength pair verified line-by-line
(BASE pair: App wrapper delegates to `runX` + `runX` body routes through `saveSetting`;
HEAD pair: App constructs `useSettingsSlice`/`useOnboardingSlice` + helper exists + confirms
the save + each setter routes through `saveSetting`). No test block deleted; the shared
`readFileSync` consts moved with their pins. `verify.log` §7.

**Behavior preservation (independent proof, different family).** Every top-level function in
the four modules was AST-matched to its base counterpart (with the documented `run<Name>` →
`<Name>` de-preferring) and compared after declaring the four sanctioned transforms
up front (T1 drop `export`+`deps` param; T2 drop the `= deps;` prologue; T3 `inv` via local
`detectInvoke()`; T4 intra-module call de-`run`). Result: **54/56 handler bodies token-identical
under exactly those transforms**; the 2 flagged residuals were inspected line-by-line — one is
the matcher pairing the slice body against App's old 3-line wrapper (the real pair
`runInstallOnboardingPack` vs `install` is verbatim modulo T1-T4, printed side-by-side in
`verify.log` §4a), the other is a wrapped destructure line the reviewer's collapser failed to
pair (probe cosmetic, zero content delta). The negative control (probe re-pointed at the base
tree) fails exactly as required, so the probe is not vacuous. `verify.log` §3/§4.

## 3. Axis B — STANDARDS

- **Commit separation:** code commits touch only `apps/desktop/src/**`; ledger commits
  (`76ac175d`, `f9dc0a68`, `5c3d28ef`) touch only `state/**` + `tasks/KANBAN.md`. Verified
  by full per-commit file lists.
- **No foreign ledger line swallowed:** every `-` line in the lane's KANBAN.md diffs belongs
  to the lane's own `react-surfaces` now-row; the task-state diff at `5c3d28ef` removes only
  the lane's own notes/summary/evidence lines. No other card's lines touched in any lane commit.
- **Ledger entries reference EXISTING paths:** all 7 task-state evidence paths exist; all 4
  ROADMAP `read_first` files exist (`ROADMAP.yaml:6354`). The ROADMAP entry
  (`required_for_desktop_1_0: false`) is paired exactly once into
  `execution_scope.optional_tasks`; the required∩optional intersection is empty and the dup
  scan is clean.
- **`validate_handoff --require-explicit-ledger-records` re-run by the reviewer at the
  reviewed tip: PASSED** (7,726 data files; pre-existing WARNs only).
- **Gate integrity:** no test edited to make a gate pass (the re-pins preserve invariant
  strength), no assertion loosened, no pin deleted without a documented supersession, no
  gate script touched (`git diff` shows the lane never touched `scripts/` or `tools/`).
- **Shared-tree hygiene:** every lane commit stages explicit paths; the lane's own logs
  record sibling WIP untouched.

## 4. Non-blocking observations

- **OBS-1** The contract's base "173 useState" and tip "137" use two different count
  conventions (token-with-import vs declaration). Both reproduce exactly; the convention
  drift is a note-taking blemish, not a measurement error.
- **OBS-2** Reviewer-tooling note: a naive AST census that indexes `useState` results by the
  destructured name silently skips elided-first-element declarations (`const [, setX] = ...`)
  — 2 such declarations exist in App.tsx at the tip. Future reviewer probes should count
  call nodes, not names.
- **OBS-3** The `settings-wiring.tsx` residual (SettingsPrimeDeps 14 + SettingsWiringDeps,
  boot-prime/export/restore/delete/switch family) measured independently and is consistent
  with the lane's honest close record — it is real un-cut work for the 001-D candidate, not
  hidden scope: the frozen run-2 recipe did list it under slice 4 ("24+14") and run 663
  recorded the carve decision in the close. Planner triage owns it.

## 5. Disposition

Lane APPROVED on both axes. No FIX cards. The debt queue the card lists (REVIEW-FIX-JOURNEYS-
CONTINUESESSION-DEDUPE-001, REVIEW-APP-SPLIT-003P exemption check, and the four 2026-12-21 UX
lanes) is left untouched for future planner passes, as instructed. This review changed no
product code; per the REVIEW-ARCH-HOTSPOT / REVIEW-APP-SPLIT-003O precedent, review cards are
non-product and the evidence commit is the record (no task-state/ROADMAP entry for this card).
