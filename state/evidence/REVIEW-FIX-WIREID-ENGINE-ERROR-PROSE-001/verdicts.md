# REVIEW-FIX-WIREID-ENGINE-ERROR-PROSE-001 — two-axis verdicts

Reviewed lane: FIX-WIREID-ENGINE-ERROR-PROSE-001 (board `t_ed201403`; base
`b4eda18d`, ceremony `713b1c28`, code `6f546de6`, ledger close `a88233cb`).
Reviewer board `t_ed381702`; reviewer ceremony `0b3452ed`. All reviewer probes
in this directory; raw command output in `verify.log`; per-probe records in
`review-record.jsonl`.

## VERDICT — AXIS A (SPEC): **PASS**

The diff does exactly what the card asked, and the card's core claim — zero raw
pack ids reach learner failure copy on the not-installed class — is independently
true at the code tree and at tip.

1. **Site census re-derived with a reviewer-authored scanner of a different
   algorithm family.** The lane's family is runtime (three cargo pins); mine is
   a static lexical scan of every Rust source in the repo plus a TS/TSX sweep:
   every string literal containing `not installed`, classified by whether it
   interpolates a value (can carry a runtime id). Results (all four trees in
   `scanner-*.log`): base and ceremony `rust_interpolated=7`, code and tip
   `rust_interpolated=1` (the 2 TS hits at the code tree are the reviewer
   probe file's own literals — self-counted, see verify.log R-notes). The six
   disappeared sites are EXACTLY the banked census with ZERO line drift:
   lib.rs 486/908/1681, explain_pack.rs 81, scenarios.rs 224/774. Zero id-
   bearing literals in TS at every tree; zero id-bearing literals in any TEST
   at any tree (independently confirming the lane's "zero superseded pins"
   sweep from my own scanner).
2. **Red proof re-run in independent family.** At the ceremony tree my static
   scanner detects all six id-bearing sites in source (the defect the runtime
   pins would catch, proven from bytes alone); at the code tree it detects
   zero. The runtime red-proof the lane banked (revert-only worktree, 3 FAILED
   with the raw wire id on the left) is quoted in their `red-proof.log` and is
   non-vacuous; my static A/B (7→1, exactly the six named) corroborates it
   without touching their harness.
3. **Engine leg re-verified at a detached scratch worktree at `6f546de6`**
   (shared CARGO_TARGET_DIR): scoped `cargo test -p lts-desktop
   not_installed_without_the_pack_id` → exit 0, `3 passed; 0 failed; 304
   filtered out; finished in 0.27s` with all three new pin names in the run
   list (claim-for-claim identical to the banked `test-scoped.log`); full
   `cargo test -p lts-desktop --lib` → exit 0,
   `305 passed; 0 failed; 2 ignored` (455s). Raw logs
   `engine-scoped-reviewer-rerun.log`, `engine-lib-reviewer-rerun.log`.
4. **Frontend leg verified separately.** `primitives.ts` byte-identical
   `b4eda18d → 6f546de6 → tip` (0-line diffs). Targeted vitest at the code
   tree (`error-message.test.ts` + `path-view.test.tsx` +
   `speech-readiness.test.tsx` + the reviewer probe) → 4 files / 66 tests
   passed, exit 0 (`fe-leg-vitest-reviewer.log`). Reviewer direct-call probe
   (`reviewer-mapper-probe.test.ts`): P1 an id-bearing message KEEPS the raw
   id after `errorMessage` (non-vacuity of the strategy choice — the frontend
   mapper physically cannot rescue strategy (b); engine-side convergence was
   the only fix that works); P2 the canonical message passes through id-free
   in the pinned `<context>: pack not installed` shape; P3 the exact-token
   mapping for `no active language pack` and the F-1 strip-before-translate
   order are intact; P4 the hyphen guard (single-word prose roots) intact.
5. **Classification adjudicated at the base tree, independently:**
   - sites 1/2 (lib.rs 486/908): `?`-propagate via `build_plan` (base 1368
     `progression_items(…)?` and 1369-1376 `add_new_item_candidates(…)?`),
     which `build_plan_view` propagates (base 1671) to the four plan commands
     at 1783/1898/2079/2132 — learner-facing, fixed.
   - site 3 (lib.rs 1681): the `ok_or_else` Result is consumed by
     `let Ok(version) = … else { continue; }` INSIDE the `build_plan_view`
     selected-packs loop — the message never surfaces (the four `?` sites
     propagate OTHER `build_plan_view` errors). Dead copy confirmed; converted
     anyway per the class doctrine — correct call.
   - site 4 (explain_pack.rs 81): sole frontend caller `runPackExplain`
     (`explain-wiring.ts`) has an unconditional `catch { return null; }` —
     never rendered. Developer-only confirmed; conversion correct.
   - sites 5/6 (scenarios.rs 224/774): `scenario_list` command (lib.rs 8402)
     → `list_at`; `runtime_for` `?`-propagates at list_at (771), start_at
     (960), attempt_at (988). Learner-facing, fixed. (In `list_at`
     `runtime_for` fires first — lane's belt-and-braces note accurate.)
6. **No out-of-scope additions**: code commit = exactly the 3 named Rust
   files; zero frontend, zero schema, zero lockfile changes. **No omissions**
   inside the class the card contracted.

## VERDICT — AXIS B (STANDARDS): **PASS**

- Card-first ordering, all four epochs monotonic: board created 2026-12-23
  07:44:11 MST < ceremony `713b1c28` 07:55:02 < code `6f546de6` 08:15:26 <
  ledger `a88233cb` 08:16:53 < board complete 08:18:26. Parents linear
  `b4eda18d → 713b1c28 → 6f546de6 → a88233cb`.
- Commit separation: ceremony 1A+3M (ledger artifacts only); code 3M (product
  Rust only); close 12A+2M (evidence + task-state/KANBAN). No `git add -A`
  footprint: every file in every commit matches the lane contract; shared
  ledger diffs contain only the lane's own hunks (ceremony ROADMAP +19 add
  only incl. the optional_tasks pairing; close task-state deletions are its
  own entry's fields only; KANBAN delta is its own row).
- Evidence: task-state lists 5 paths, 5/5 exist as written; gates.log
  additionally cites 8 raw logs, all present. Battery harness bug (step
  helper recorded `echo`'s exit) was SELF-DISCLOSED in gates.log; my per-log
  re-verification independently confirms every banked conclusion.
- No pin loosened: zero test deletions (the only '-' lines in the code diff
  are the 6 site replacements); no lockfile/manifest/mapper file touched
  anywhere in the lane; FE pins re-green at the tree (66/66).
- Push claim verified: `a88233cb` is an ancestor of `origin/main` — the
  "pushed b4eda18d..a88233cb" claim is TRUE.
- `validate_handoff.py --require-explicit-ledger-records` exit 0 pre-ceremony
  (at `f4b4e848` tip) and at the review tree (14761 files, same pre-existing
  WARN set, 0 FAIL).

## OBSERVATIONS (0 defects, 0 FIX cards — 6 OBS)

- **OBS-1 (biggest):** the lane's claim "a repo-wide grep of not-installed
  error strings found no 7th site" is FALSE as stated. A 7th interpolated site
  exists at `crates/langpack/src/archive.rs:491` (`rollback()` formats
  `"version {to:?} is not installed for {pack_id:?}"` — embeds the raw id,
  even in `{:?}` quoting). ZERO spec impact: in-engine the call site is
  `apps/desktop/src-tauri/src/packs.rs:708` `let _ =
  lts_langpack::archive::rollback(...)` (the Result — and the message — is
  discarded after an upgrade failure), and the only other caller is
  `langpack-cli` (developer surface). It can never reach learner failure copy,
  so the learner-facing class IS complete — but the lane's own "one grep keeps
  the class scannable" doctrine is one string short of true. Banked future
  card candidate (convert the string, or document an explicit exemption list
  with its reachability proof). Deferred to the planner per the COMPLETENESS
  review OBS-A precedent (bank, don't auto-spawn, when learner impact is nil).
- **OBS-2:** contract/task-state prose says the plan commands are
  "current_plan 2132" — there is no `fn current_plan` in lib.rs at base or
  tip; 2132 is `practice_plan`. The propagation itself is verified
  (home_state 1783 / 1898 / 2079 / practice_plan 2132). Prose-only.
- **OBS-3:** battery step helper recorded `echo`'s exit, not the command's
  (lane-disclosed); compensated in-lane by per-log verification — which I
  independently repeated; a battery exit table is now known-untrustworthy and
  should be fixed in any future harness.
- **OBS-4:** the first red test/clippy execution was overwritten by the re-run
  before banking (lane-disclosed) — the green re-run + red-proof make it
  harmless, but "fix in tree, then overwrite the only red log" is an evidence
  hygiene anti-pattern to avoid.
- **OBS-5:** `PACK_ABSENCE_TOKENS` maps only `no active language pack`; the
  canonical `pack not installed` token passes through verbatim (shape pinned
  at `path-view.test.tsx:703`). Deliberately out of card scope (frontend
  untouched by contract); a friendlier sentence would need its own small
  frontend card — banked for the planner/owner, not recommended.
- **OBS-6:** board metadata: the lane worker hit the 80/80 iteration cap AFTER
  `kanban_complete` succeeded (the lane was fully committed and closed; the
  cap event is bookkeeping noise, no work lost). Recorded for planner
  records only.

## REMAINING REVIEW DEBT (for planner step 4b slots)

UX-WIREID-SPEECH-MODEL-PROSE-001 (code `b66ccac6`),
FIX-UX-INSTALL-SELECT-DEADEND-001 (code `c7387f18`),
FIX-UX-KANJI-PHANTOM-READY-001 (code `6d952535`),
FIX-CI-LEG-RED-A35A50A1-001 (tooling+FE),
DIAG-UX-MIC-SKIP-STALL-001 (test-only, low value).

Reviewer fixed nothing; zero worker compute; zero live-box touches.
