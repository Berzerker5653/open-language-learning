# REVIEW-UX-WIREID-SPEECH-MODEL-PROSE-001 — two-axis review pairing contract

Pocock two-axis review of UX-WIREID-SPEECH-MODEL-PROSE-001 — the oldest unreviewed
code-changing lane in the planner 4b debt queue (2026-12-24 pass). Reviewer board
`t_69b17934`; reviewed lane board `t_0760cf89` (lane ceremony `70c60f41`, code
`b66ccac6`, ledger close `7308af65`, lane working base `a88233cb` per its notes).
Origin: OBS-2 of the APPROVED review REVIEW-UX-WIREID-PACK-BANNERS-001 (board
`t_707173ed`). Lane contract: `state/notes/UX-WIREID-SPEECH-MODEL-PROSE-001.md`;
lane evidence: `state/evidence/UX-WIREID-SPEECH-MODEL-PROSE-001/`.

## Facts measured BEFORE this ceremony (reviewer, live)

- Tree clean at review start except foreign untracked (`.codegraph/`,
  CONTENT-SUPPLY-RU-005 ear-lomota files) — untouched per protocol.
- Epochs (MST): board created 07:44:08 · lane ceremony 08:29:57 · code 08:32:09 ·
  ledger close 08:36:26 · board complete 08:36:43 — monotonic, ceremony ancestor
  of code verified via `git merge-base --is-ancestor`.
- Code commit numstat: `settings.tsx` 3+/2-, `settings.test.tsx` 17+/1- — exactly
  the two lane-owned files.
- Reviewed files byte-identical `b66ccac6` -> review tip (`git log b66ccac6..HEAD`
  over both files is empty).
- `pnpm-lock.yaml` drifts `b66ccac6`..HEAD ONLY in `@pnpm/exe.*` platform binaries
  and root `package.json` ONLY in the `packageManager: pnpm@12.8.1 -> 12.30.1`
  pin (measured) — tooling-only, no apps/desktop test-runtime resolution change, so
  a main-tree symlinked `node_modules` is a valid harness at the detached code tree
  (lane's vitest was v5.0.3 both trees).
- `validate_handoff.py --require-explicit-ledger-records` at review HEAD `31c46ecf`:
  exit 0, 14762 data files, WARN set pre-existing (6 optional-task ledger WARNs +
  fixture + scope), zero FAIL — baseline before ceremony.
- Lane task-state entry: status done, attempts 1, 9 evidence paths — all 9 exist on
  disk (notes + 8 logs); evidence dir additionally carries `validate-close.log`
  (created by the close commit, unreferenced — legal).
- Lane gate claims (to be independently re-measured): tsc 0; vitest full 88 files
  / 785 tests exit 0; eslint --max-warnings 0; prettier --check 0;
  audit_learner_copy 0 findings; red proof = filtered run of `settings.test.tsx`
  against pre-fix `settings.tsx` — exactly 2 I03 pins FAIL carrying raw-id
  sentences, green at code tree.

## AXIS A (SPEC) battery

1. Contract conformance: `git diff b66ccac6^ b66ccac6` line-by-line against the
   banked decision — both `speechReadiness()` status branches render
   `SPEECH_MODEL_LABELS[chosen.id] ?? chosen.id`; map gains exactly the
   sherpa-whisper-tiny entry; no other production hunk.
2. Census re-derivation with a REVIEWER scanner of a DIFFERENT method than the
   lane's (lane = prose-tail string grep over the test tree + direct read;
   reviewer = static interpolation classifier over the settings surface: extract
   every `${...}` template expression and JSX `{...}` render expression, resolve
   each against the id-carrying symbols (`speechModel`, `chosen(.id)`, `m.id`,
   `installingModelId`, `recommended_model`) and classify MAPPED / RAW-ID-RENDER /
   plumbing-or-comparison) + catalog coverage cross-check (every speech id in
   `src-tauri/models/catalog.json` must appear as a `SPEECH_MODEL_LABELS` key) +
   cross-surface symbol scan (no file under `apps/`/`packages/` src outside
   settings.tsx interpolates the speech-model id or `speechModels` entries into
   learner text). Zero unmapped-id render sites must remain.
3. Red proof RE-RUN in a `git worktree add --detach` scratch tree at `b66ccac6`
   with a DIFFERENT assertion family than the lane's substring pins: reviewer
   direct-call probe over the exported pure `speechReadiness(microphoneEnabled,
   speechModel, speechModels, aligner)` — EXACT whole-string equality (`===`) for
   both branches over all four catalog ids, exact raw-id ABSENCE inside the model
   clause for mapped ids, and the unknown-id fallback proven live (unknown id
   renders exactly the raw id, and only in that branch). Probe must be GREEN at
   the code tree and RED at the tree with pre-fix `settings.tsx` swapped in
   (A/B non-vacuity; the lane pins re-run in the same worktrees as corroboration).
4. Fallback pin audit: the repo test suite must pin the mapped path as the
   primary expectation and must NOT pin raw-id rendering as the primary surface;
   whether any repo test exercises the unknown-id fallback branch is measured and
   reported as-is.
5. Sibling byte-untouched proof: the four sibling `SPEECH_MODEL_LABELS[m.id] ??
   m.id` render sites (picker option, download row, both aria-labels) and
   `alignerLine()` identical between `b66ccac6^` and tip (line-exact extraction).

## AXIS B (STANDARDS) battery

- Card-first ordering from git/board epochs (board < ceremony < code < ledger).
- Code/ledger commit separation: ceremony = exactly the 4 ledger files; code =
  exactly the 2 product files; close = ledger + evidence files (file sets from
  `git show --name-status`).
- Every one of the 9 task-state evidence paths exists exactly as referenced.
- No pin loosened: the deleted-assertion set of the code commit over
  `settings.test.tsx` enumerated line-by-line (expected: exactly 1 deletion = the
  superseded raw-id `toContain`), `it()` block sets equal base vs tip, expect()
  count non-decreasing — the re-pin PROVEN from the deleted set, not assumed.
- No `git add -A` sweep: each commit's file set matches the lane's claims.
- No foreign ledger lines swallowed: every shared-ledger diff
  (`ROADMAP.yaml`, `KANBAN.md`, `task-state.json`) in the lane's two ledger
  commits adjudicated line-by-line — deletions must be owned by this card.
- optional_tasks pairing verified via `yaml.safe_load`; validator re-run at the
  review tree.

## Verdict policy

Reviewer FIXES NOTHING. Defects spawn FIX follow-up cards (A2-lane pattern) with
measured repro. Verdicts + raw logs land in
`state/evidence/REVIEW-UX-WIREID-SPEECH-MODEL-PROSE-001/` (verdicts.md +
verify.log + review-record.jsonl + raw probe/battery logs + the reviewer scanner
script). Ledger close: task-state done, active_task null, KANBAN row CLOSED with
the remaining review-debt list: FIX-UX-INSTALL-SELECT-DEADEND-001 (`c7387f18`),
FIX-UX-KANJI-PHANTOM-READY-001 (`6d952535`), FIX-CI-LEG-RED-A35A50A1-001
(tooling+FE), DIAG-UX-MIC-SKIP-STALL-001 (test-only, low value).

SIM: this card changes no harness/config/skills/tooling — it only reads the repo
and writes its own evidence/ledger. Pure review lane; per the hook's wording
(threads that change harness/config/skills/tooling) a pure review-card lane with
zero tooling edits takes no sim entry — same adjudication as the immediately
preceding review cards (REVIEW-FIX-WIREID-ENGINE-ERROR-PROSE-001,
REVIEW-FIX-ASR-LANE-RUNBOOK-MCGATE-001: no entries).
