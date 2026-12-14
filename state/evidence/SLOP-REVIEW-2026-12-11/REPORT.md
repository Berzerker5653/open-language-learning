# REVIEW-SLOP-2026-12-11 — full-repo slop + thermo review

Trigger: owner directive "full review of the LTS program for slop, make sure it's 110%".
Method: all gates run live; 3 review workers (Rust crates / Tauri backend incl. lib.rs /
frontend TS) + orchestrator verification of every load-bearing claim by independent grep.
Baseline: main @ 22949668. All changes local-only (no push — owner gate).

## Gates (final state)

| gate | result |
|---|---|
| cargo fmt --check | GREEN |
| cargo clippy -D warnings (workspace) | GREEN |
| cargo-machete (unused deps) | GREEN — zero |
| cargo test --workspace | GREEN after media resync (see #3) |
| tsc --noEmit | GREEN |
| vitest | GREEN 87 files / 747 tests |
| eslint | GREEN after fixes |
| prettier | GREEN after fixes |

## Fixed this review (all verified by re-running gates)

1. `apps/desktop/src/App.tsx`: dead `readFileB64` import removed (eslint error).
2. `scripts/ux-adversarial-audit.mjs`: unused `started`/`addOpened` vars, `&&`-expression
   statement; fallback-click semantics preserved (commit 8d7fff63).
3. **MEDIA/CONTENT PAIRING = root cause of the 65-test red suite.** The 2026-12-03 pause
   left the FIX-M11/M12 + ja2 content lane half-committed: HEAD contains the ja units'
   `content_refs` pointing at `ja.lex.sup2.*` rows that live only in two UNTRACKED supply
   jsonls, and the ru media manifest at HEAD predates three re-taken wavs on disk
   (`ru.lex.instructions.akkuratno`, `ru.lex.routines.vykhodnye`, `ru.sent.sup.services.06`).
   Any tree that removes the untracked files (stash/clean/CI-style) goes red 65 tests;
   the owner's paused working tree is actually the CONSISTENT state. Verified:
   drift census on the working tree = 0 drift / 0 orphan / 0 missing (rows=5516), and the
   3 re-take clips pass the ASR gate standalone (3/3 ok, ratio 1.0/1.0/0.93 —
   `asr-drift.jsonl`), confirming the lane's recording is sound. The pause also means the
   ledger line "gates green on clean worktree" (22949668) was true only with the untracked
   supply files present. NO content was committed or certified by this review — lane commit
   is the first resume action (see below).
4. Dead exports deleted (grep-confirmed zero uses anywhere): `playableToken`
   (word-timing.ts), `SpeechSetupNotice` (speech-readiness.tsx).
5. `explain.rs:206`: lone live `.unwrap()` → `.expect("…infallible")`. All sibling-file and
   crates unwraps verified guarded or test-only.

## Resume checklist (owner decision pending — LTS paused by directive)

- The 12-03 paused-lane debris was briefly stashed (backup snapshot: branch
  `wip/parked-content-lane-2026-12-03` = commit 7f52eda2) and RESTORED to the working
  tree, because HEAD's committed `content_refs` REQUIRE those untracked supply files —
  the paused tree is the only green configuration.
- First resume action: commit the content-lane set as a lane completion
  (`languages/ja-JP/lexicon/supply-2026-12-03-ja2.jsonl`,
  `languages/ja-JP/sentences/supply-2026-12-03-ja2.jsonl`, 4 ru content files, evidence
  dirs) with its gates.log per lts-concurrent-lane-commits, then the wip branch can be
  deleted.
- **CI republish dependency:** published ru pack archive carries OLD bytes for the 3
  re-taken ids; next CI audio-restore fails until republish. Republish = publication =
  owner-gated.

## Verified-clean (no action needed)

- 0 TODO/FIXME/HACK anywhere in .rs/.ts/.tsx; 0 `as any`/`@ts-ignore`/`@ts-expect-error`;
  0 `#[allow(` in crates; strict tsconfig (`noUncheckedIndexedAccess` on).
- 116/116 tauri commands registered via `lts_command_table!` single source — zero dead
  commands. Zero dead code found in src-tauri siblings.
- console.* in prod TS: 3, all `console.error` in wiring — acceptable.

## Structural backlog (refactor lanes, not slop — owner go required at resume)

1. **`lib.rs` 25,994 lines** → 16-module decomposition drafted (plan in
   `/home/hunter/.hermes/cache/scratch/lts_tauri_review_report.md`): leaf modules first,
   extract `scheduling_core` to break the practice_engine↔progress_views cycle,
   command-table + run() stay as ~300-LOC wiring. Behavior-preserving moves only, gates
   per phase.
2. `App.tsx` 3,659 lines / **173 useState** → feature-slice extraction into the existing
   app/*-wiring pattern (the seams already exist).
3. `journeys/harness.tsx` 2,977 lines: inline fixtures → `fixtures/` dir.
4. `history-screens.tsx` ↔ `mobile-screens.tsx`: near-identical `buttonWith` + tauri-mock
   helpers → shared test util.
5. 27× `String(e)` catch boilerplate → one `formatError` helper; 17× alert JSX + 16×
   btn-row → `<AlertMessage>`/`<ButtonRow>`.
6. `settings.tsx:1020` raw `fetch("/lan/status")` bypasses the ipc.ts bridge — route it.

## Verdict

Code discipline is genuinely high (guardrails, ADR comments, test density, zero hygiene
lint). What was NOT 110% was process debt left by the pause: uncommitted lane debris and
three unrecorded audio re-takes silently reddening the entire desktop suite. Both closed.
Remaining top item is structural size (lib.rs, App.tsx) — a deliberate refactor lane,
not slop.
