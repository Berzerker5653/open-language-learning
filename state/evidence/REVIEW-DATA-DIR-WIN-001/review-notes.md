# REVIEW-DATA-DIR-WIN-001 — short notes (planner scan)

Parent: DATA-DIR-WIN-001 (code 7a182754, ledger cd2860e4, evidence cd7be69e). Board t_4fc53fdb.
Full evidence-backed record: `review-record.md` in this dir.

- **Axis A — SPEC: PASS.** Every contract bullet present, nothing extra. Resolver + 3 platform chains + override-first at lib.rs:367-401; wiring keeps create_dir_all unchanged lib.rs:403-412; Linux pin exact-string at lib.rs:13306; windows-no-HOME test lib.rs:13310; crates/ grep re-run clean (sole def lib.rs:403); code commit is 1 file, 7 deletions = old body only.
- **Axis B — STANDARDS: PASS.** Behavior pins not impl trivia; red-first shape-proven (0 `resolve_data_dir` refs at parent 7a182754^); separate code/ledger/evidence commits (gates.log rode the ledger commit, repo convention); task-state evidence = existing paths; validate_handoff re-run PASSED at HEAD; no pre-existing test weakened/deleted (mechanical diff check + reviewer rerun 7/7 green at HEAD); no unrelated churn.

## Findings (non-blocking, prose-precision only — no product change)

- **F-1** Shipped diff adds **6** new tests, but commit message, notes:42 and task-state notes all say 7 (the GREEN "7 passed" is the filter count incl. pre-existing `profile_import_path_must_live_inside_the_data_dir`, lib.rs:20041).
- **F-2** Commit 7a182754 message says "8x E0425"; its own gates.log:6-15 says 7x E0425 + 1x E0621. Pushed commit, never amended — fix the prose in notes/task-state instead.
- **O-1** No test for windows-with-HOME-set-still-ignores-HOME (windows arm provably never reads HOME by code reading, lib.rs:373-386; only HOME-absence was contract-required).
- **O-2** `data_dir_windows_resolves_mixed_case_env_spelling` (lib.rs:13339) mirrors OS case-insensitivity in the fake rather than exercising resolver logic; honest per gates.log:24-30, low value.

**Suggested planner move:** optional cheap FIX card for F-1/F-2 prose corrections in `state/notes/DATA-DIR-WIN-001.md` + task-state notes field. Nothing else. Parent card: PASS on both axes, no flip performed by reviewer per protocol.
