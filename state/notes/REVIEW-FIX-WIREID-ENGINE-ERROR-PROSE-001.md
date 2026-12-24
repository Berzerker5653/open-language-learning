# REVIEW-FIX-WIREID-ENGINE-ERROR-PROSE-001 — two-axis Pocock review pairing of the engine pack-id prose lane

Board `t_ed381702`. Reviews lane `t_ed201403` = FIX-WIREID-ENGINE-ERROR-PROSE-001
(ceremony `713b1c28`, code `6f546de6`, ledger close `a88233cb`, base `b4eda18d`;
contract `state/notes/FIX-WIREID-ENGINE-ERROR-PROSE-001.md`; evidence
`state/evidence/FIX-WIREID-ENGINE-ERROR-PROSE-001/`). Oldest unreviewed
code-changing lane in the planner 4b debt queue (2026-12-24 pass).

Reviewer FIXES NOTHING: defects spawn FIX follow-up cards (A2-lane pattern).
Verdicts + raw logs land in `state/evidence/REVIEW-FIX-WIREID-ENGINE-ERROR-PROSE-001/`
(verdicts.md, verify.log, review-record.jsonl, reviewer probe scripts + raw logs).

## Axis A — SPEC (the diff does exactly what the card asked)

1. **Site census re-derived with a reviewer-authored scanner — DIFFERENT algorithm
   family than the lane's runtime pins.** The lane's proof family is runtime
   (three `not_installed_without_the_pack_id` cargo tests, red at the ceremony
   tree via revert, green at code). My family is a static lexical scan of every
   Rust source in the repo (crates + apps + data-server): every string literal
   containing `not installed`, classified by whether it interpolates a value
   (`{…}` in a `format!`) — i.e. embeds a runtime id — versus the bare canonical
   token. Run at base `b4eda18d`, ceremony `713b1c28`, code `6f546de6`, and tip.
   Expect: exactly 6 interpolated sites pre-code, ZERO at/after code, no 7th
   site anywhere; plus a TS/TSX sweep of `not installed` literals for `${…}`
   interpolation on the frontend side. This static scan at the ceremony tree is
   the reviewer's red proof in an independent family (it detects the defect the
   pins would catch, from the source alone).
2. **Engine-side leg:** re-run the three lane pins + the full `-p lts-desktop
   --lib` suite at a `--detach` scratch worktree at `6f546de6` (shared
   `CARGO_TARGET_DIR`).
3. **Frontend-side leg:** `primitives.ts` byte-unchanged `b4eda18d → tip`
   (measured 0-line diff already), the mapper is exact-token-only
   (`PACK_ABSENCE_TOKENS = ["no active language pack"]`, `ENGINE_COMMAND_NOISE`
   strip first — read at tip), and a reviewer-authored vitest probe calling
   `errorMessage`/`explainPackAbsence` DIRECTLY at the code tree: an id-bearing
   message passes through WITH the id (proves the fix had to be engine-side —
   the mapper cannot rescue it, non-vacuity of the strategy choice) and the
   canonical post-fix message passes through id-free. Plus the lane-pinned
   existing suites (`error-message.test.ts`, `path-view.test.tsx`) at the tree.
4. **Classification adjudication (already independently confirmed at base):**
   site 3 (`lib.rs:1681`) is genuinely dead copy — the `ok_or_else` Result is
   consumed by `let Ok(version) = … else { continue }` INSIDE the
   `build_plan_view` pack loop (read at base; the four `?` sites at
   1783/1898/2079/2132 propagate OTHER `build_plan_view` errors, not this
   string); site 4 is swallowed by `runPackExplain`'s unconditional
   `catch { return null }` (`explain-wiring.ts:183`); sites 1/2 `?`-propagate
   via `build_plan` (call at base 1368/1376) into the plan commands; sites 5/6
   via `scenario_list→list_at` (lib.rs 8402) and `runtime_for` `?` at
   start/attempt paths.
5. No out-of-scope additions (code commit = exactly 3 Rust files), no omissions.

## Axis B — STANDARDS

- Card-first ordering: ceremony `713b1c28` 07:55:02 < code `6f546de6` 08:15:26
  < ledger `a88233cb` 08:16:53 (2026-12-23 MST); parents linear
  `b4eda18d → 713b1c28 → 6f546de6 → a88233cb`.
- Code/ledger commit separation (code touches 3 files; evidence+task-state+
  KANBAN ride the ledger commit).
- Every evidence path named in task-state exists as written.
- No pin loosened: no lockfile/manifest in any lane commit; zero test deletions
  in the code diff (6 site replacements + 3 new tests only).
- No `git add -A` sweep (file lists match the lane contract exactly).
- No foreign ledger lines swallowed (ceremony + close diffs on
  ROADMAP/KANBAN/task-state contain only the lane's own hunks).
- `validate_handoff.py --require-explicit-ledger-records` re-run at tip.

## Already-observed observations (OBS candidates, adjudicate in verdicts)

- Contract/gates prose cites "`current_plan` 2132" — no `fn current_plan`
  exists at base or tip; 2132 is `practice_plan`. Propagation itself verified
  (home_state 1783 / practice_plan 2132 / 1898 / 2079 all `?`). Prose-only.
- Lane disclosed its battery harness bug (exits.tsv.step recorded `echo`'s exit,
  not the commands'); compensated by per-log verification + red-proof — verify.
- `PACK_ABSENCE_TOKENS` does NOT map the canonical `pack not installed` token
  to a fix-naming sentence; learners see the bare token (shape pinned at
  `path-view.test.tsx:703`). Out of card scope (frontend deliberately untouched)
  — candidate future copy card, bank only.

## LANE-tier gates for this review card

Reviewer batteries only (no release sweeps): scoped cargo at the pinned tree,
targeted vitest at the pinned tree, the static scanners, validate_handoff at
tip. Never weaken a test/gate. Wall-clock ~45 min; else resume-recipe + block.
