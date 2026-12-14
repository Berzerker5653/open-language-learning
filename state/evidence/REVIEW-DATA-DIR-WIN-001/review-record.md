# REVIEW-DATA-DIR-WIN-001 — two-axis review record (Pocock pattern)

Reviewed card: DATA-DIR-WIN-001 (board t_4fc53fdb, task-state done, attempts 1).
Diff under review: code `7a182754`, ledger `cd2860e4`, evidence addendum `cd7be69e`.
Frozen contract: `state/notes/DATA-DIR-WIN-001.md` + ROADMAP acceptance (tasks/ROADMAP.yaml:5215-5230).
Reviewer: default (board t_031113da), 2026-12-13, HEAD at review start `82e45356` (code lane fully landed/pushed; review used committed diffs + independent re-verification).
Line numbers below are the shipped tree at review time (`git grep`/`read_file` verified, not prose).

## Axis A — SPEC: **PASS**

Every contract bullet verified against the shipped tree; nothing missing, nothing beyond scope.

| Contract bullet | Where shipped | Verification |
| --- | --- | --- |
| Pure resolver taking (os, env-fn) with unit tests | `apps/desktop/src-tauri/src/lib.rs:367` `fn resolve_data_dir(os: &str, env: impl Fn(&str) -> Option<std::ffi::OsString>) -> PathBuf` | Reads no globals; os and env fully injected. 6 new `#[test]`s, lib.rs:13298-13380. |
| windows = `%APPDATA%\org.openlanguage.app` → `%LOCALAPPDATA%` → `%USERPROFILE%\AppData\Roaming` | lib.rs:373-385 (APPDATA 374, LOCALAPPDATA 377, USERPROFILE joins 380-384) | Exact order as contracted. All-missing terminal `PathBuf::from(".").join(APP_ID)` at lib.rs:386 — cwd-relative like pre-card, documented at lib.rs:361-362 and notes:33-34 ("unreachable in a real session"). |
| darwin = `~/Library/Application Support/org.openlanguage.app` | lib.rs:388-393 | `"macos"` arm (matches `std::env::consts::OS`), pinned by `data_dir_macos_uses_application_support` (lib.rs:13359). |
| linux = `$HOME/.local/share/openlang` pinned EXACTLY unchanged, no migration | lib.rs:394-399; `.local/share/openlang` join at lib.rs:398 | Diff-deleted lines were exactly the old body, which joined the same string literal — byte-identical. Exact-string pin `assert_eq!(dir.to_str().unwrap(), "/home/tester/.local/share/openlang")` (lib.rs:13306). Unknown-os falls to this arm (was the same behavior pre-card). |
| `LTS_DATA_DIR` wins on every platform | lib.rs:369-371 — checked **before** the `match os` | Test loops linux/macos/windows with all other vars also set (lib.rs:13368-13380). |
| windows-no-HOME case (today returns cwd) covered by a test | `data_dir_windows_uses_appdata_never_cwd` lib.rs:13310 | Env has APPDATA only (no HOME); asserts the APPDATA path **and** `assert_ne!` against the cwd-relative join. Fallback-chain test (lib.rs:13321) also runs HOME-less. |
| Resolver wired into `data_dir()`, NO other behavior change, `create_dir_all` kept | lib.rs:403-412 | `resolve_data_dir(std::env::consts::OS, \|key\| std::env::var_os(key))` at 407; `create_dir_all` unchanged at 410; return identical at 411. The disclosed `var`→`var_os` ride-along (commit msg, notes:36-38) is *required* by the OsString-typed resolver and changes bytes only for non-UTF-8 env values (removes a needless cwd fallback) — in scope and disclosed. |
| grep proof: no other `data_dir` definition in `crates/` | reviewer re-ran independently | `grep -rn "fn data_dir\|fn resolve_data_dir" crates/ --include='*.rs'` → exit 1 (no match). Whole-tree: sole definitions lib.rs:367 + lib.rs:403. Serve mode reuses this one (`cargo check --features serve` green per gates.log:59-63; reviewer accepted as committed work). |

Out-of-scope additions: **none.** Code commit `7a182754` touches exactly one file, `apps/desktop/src-tauri/src/lib.rs` (165 insertions / 7 deletions; the 7 deletions are precisely the old `data_dir` body — mechanical check of diff `-` lines).

Non-blocking observations (for the planner, no FIX needed):
- **O-1**: No test pins "windows with HOME *set* still ignores HOME" — correctness is direct by code reading (the windows arm 373-386 contains no `HOME` lookup) but a windows+HOME-only case would exercise the 386 terminal branch untested. The contract only required the windows-*no*-HOME coverage, which shipped. A real-device platform-bundles follow-up (notes:51-55) is the right home if the planner wants this closed by execution.
- **O-2**: `data_dir_windows_resolves_mixed_case_env_spelling` (lib.rs:13339) exercises a fake env that *mirrors* Windows' documented OS-level case-insensitive `var_os` lookup; it documents the premise rather than exercising resolver spelling logic. Honest (gates.log:18-30 records the wrong-premise test being retargeted, no product defect); std case-insensitivity is documented OS behavior. Low value, harmless.

## Axis B — STANDARDS: **PASS** (two non-blocking record-precision findings)

- **Tests pin behavior, not implementation trivia.** Exact-string path equality pins (linux byte-pin lib.rs:13299-13307; macos join lib.rs:13359-13366; override-wins with `{os}` failure message lib.rs:13368-13380). Windows tests pin structure via the same joins the resolver performs — deliberate and stated in the block comment (lib.rs:13281-13286: "pinning structure not separators", so a Linux host can run them). No private-API/impl-shape assertions. PASS.
- **Red-first supported by diff shape, not just prose.** `git show 7a182754^:apps/desktop/src-tauri/src/lib.rs | grep -c resolve_data_dir` → **0**: the new tests could not have compiled pre-resolver, so the compile-red is shape-proven; `state/evidence/DATA-DIR-WIN-001/gates.log:5-16` logs the exact error codes and exit 101. PASS (see F-1/F-2 for count wording).
- **Code / ledger / evidence land as separate commits; repo convention held.** Code `7a182754` = product only; ledger `cd2860e4` = ROADMAP card + `optional_tasks` pairing + task-state + KANBAN row + notes + gates.log — byte-for-byte the same shape as the sibling `MACOS-MIC-PLIST-001` ledger `93d2bdd2`; follow-up isolation evidence separate at `cd7be69e`. PASS.
- **task-state `evidence` entries are EXISTING file paths.** `state/notes/DATA-DIR-WIN-001.md` and `state/evidence/DATA-DIR-WIN-001/gates.log` — both on disk. Reviewer re-ran `python3 tools/validate_handoff.py --require-explicit-ledger-records` at HEAD: **PASSED** (14413 data files, only pre-existing unrelated optional-task WARNs). PASS.
- **No weakened or deleted pre-existing test.** Mechanical check: every diff `-` line outside the old `data_dir` body: none (`grep '^-\s*(#[test]|fn |assert)'` → only `-fn data_dir() -> PathBuf {`). Reviewer independently re-ran the targeted suite at HEAD: `cargo test -p lts-desktop --lib data_dir` → **7 passed / 0 failed** in 38s (shared target dir), matching the lane's gates.log:33-41 exactly. The 7th passing test `profile_import_path_must_live_inside_the_data_dir` (now lib.rs:20041) pre-exists the card (present at `7a182754^` lib.rs:19883) and matches only the filter substring — see F-1. PASS.
- **No unrelated churn swept into lane commits.** Code commit: single file. Ledger commit task-state diff: only the `DATA-DIR-WIN-001` block added. Sibling-lane WIP exclusion claimed in gates.log:2-3 and the post-commit worktree isolation check (gates.log:82-87, `cd7be69e`) is the sanctioned shape for it. PASS.

### Findings (record precision only — non-blocking, no product impact)

- **F-1 — shipped test count overstated as 7.** Commit message ("the 7 platform tests were run against the tree WITHOUT the resolver"), notes:42 ("the 7 unit tests"), and the task-state narrative all say 7 tests; the shipped diff adds **6** new tests (mechanical count of added `fn data_dir_*`). The internally-consistent reading of the evidence: 6 tests with **7 red-era direct call sites** (the fallback-chain test made two direct `resolve_data_dir` calls before the harness refactor to `resolve_with`, gates.log:19-21) — hence "7x E0425". The GREEN "7 passed" (gates.log:41) is correct but is the *filter* count including the pre-existing unrelated test (see Axis B above).
- **F-2 — commit message misquotes its own evidence.** `7a182754` message says "**8x E0425**"; gates.log:6-15 records **7x E0425 + 1x E0621** (8 total compile errors, one of them the harness-lifetime error, not a resolver-missing error). notes:42-43 and the task-state notes state it correctly ("7x E0425 + 1x E0621") — only the commit message is wrong, and a pushed commit on shared main is never amended here.

**Reviewer's disposition:** both axes PASS; F-1/F-2 are prose-precision defects. Recommended planner action (optional, cheap): one FIX card to correct `state/notes/DATA-DIR-WIN-001.md` (line 42: "7 unit tests" → "6 platform tests / 7 direct call sites") and the task-state notes field to match gates.log. No product-code change is warranted by anything found.

## Reviewer verification log (commands actually run this review)

```
git log --oneline -5 && git status --short        # sibling untracked dirs noted, not touched
git show 7a182754 | <full diff read>              # 165+/7-, single file
grep -rn "fn data_dir\|fn resolve_data_dir" crates/ --include='*.rs'   # exit 1, no match
grep -rn "fn data_dir" . --include='*.rs' --exclude-dir=...           # sole def lib.rs:403
git show 7a182754^:.../lib.rs | grep -c resolve_data_dir              # 0 (shape-proves red)
git show 7a182754^:.../lib.rs | grep -n profile_import_path_must...   # 19883 (pre-existing)
git diff-shape check: no deleted #[test]/assert lines in code commit
python3 tools/validate_handoff.py --require-explicit-ledger-records   # PASSED, pre-existing WARNs only
cargo test -p lts-desktop --lib data_dir          # 7 passed / 0 failed, 38s, exit 0 (HEAD, shared target)
```
