# FIX-CI-RUST-STATIC-SPEECH-MODELS-001 — re-wrap the speech_models.rs module-header doc comment

Board card `t_7367df53` (board `lts`), row `tasks/KANBAN.md`. Worker run 1, 2026-12-21,
base `5ca2b511` (local main, one commit ahead of `origin/main` `5cad7c0c`).

## Problem (measured at base, not recalled)

- **rust-static job:** `cargo clippy --workspace --all-targets --no-default-features --
  -D warnings` fails with exactly 3 `clippy::doc_lazy_continuation` errors
  ("doc list item without indentation") at `apps/desktop/src-tauri/src/speech_models.rs`
  8:5, 9:5, 10:5, then `could not compile lts-desktop (lib) due to 3 previous errors`
  and the same for `(lib test)`. CI run 50855243030 @ `5cad7c0c` is red on that one job
  only (planner attribution: green through run `50580448925` @ `7e422449`, red from
  `50612517887` @ `82753609` onward — 7 consecutive red runs).
- **Base repro verified before any edit (this run):** scoped
  `cargo clippy -p lts-desktop --all-targets -- -D warnings` exits **101** with the same
  3 errors at the same 3 line:col locations (full unfiltered block banked in
  `state/evidence/FIX-CI-RUST-STATIC-SPEECH-MODELS-001/gates.log`), and the **exact CI
  command run workspace-wide at base** reproduces the same 3 errors — i.e. the sweep of
  every other carved module header found no second instance of the class.
- **Mechanism:** the module header is 10 lines of prose. Line 7 is
  `//! - the slice E/H predicted-empty pattern). lib.rs keeps` — rustfmt's wrap of the
  inline prose dash in "Pure move - only the 'pub(crate)' ..." (line 4) and
  "…100-char max_width / - the slice E/H…" (lines 6-7) happened to land the dash at the
  start of a doc line, which rustdoc parses as a Markdown unordered-list item. Lines 8-10
  then continue that list item without indentation, which is exactly what
  `doc_lazy_continuation` fires on. The dash was never a bullet.
- **Attribution:** `git log --oneline -- apps/desktop/src-tauri/src/speech_models.rs` has
  exactly one entry, `f22796ba` (SPLIT-RUST-LIBRS-001 slice J carve); the file is
  byte-identical at this base, so the red has ridden main ever since the slice merged.

## Fix

- Move the line break: line 6 now ends `… the 100-char max_width -` and line 7 starts
  `the slice E/H predicted-empty pattern). lib.rs keeps`. No doc-comment line starts
  with `- ` anymore, the whole header is one prose paragraph, and the lint has nothing
  to fire on. Byte-for-byte the shape `FIX-CI-RUST-STATIC-DOCWRAP-001` used for
  `writing.rs` (closed 2026-12-19, code `95c18446`): dash ends the previous line.
- Two-line diff, zero content change (word sequence and punctuation identical, only a
  line break moved), nothing outside `speech_models.rs`, no
  `#[allow(clippy::doc_lazy_continuation)]`, no gate change.

## Hard constraints honored (card-named)

- No `#[allow]` / no gate weakening — prose re-wrap only.
- Nothing outside `apps/desktop/src-tauri/src/speech_models.rs` changed.
- Sweep of the other carved module headers (acceptance 3): the same clippy leg run
  **workspace-wide** at base reports only these 3 errors, and a `grep -rn "^//! -"`
  over `apps/ packages/ data-server/` shows the other 9 dash-led doc lines
  (`models.rs` 3, `packs.rs` 5, `packrows.rs` 3) are genuine bullet lists whose
  continuation lines ARE indented (`//!   `) — the lint-correct shape, so they are not
  instances of this class and were left untouched.

## Verification (real numbers in `state/evidence/FIX-CI-RUST-STATIC-SPEECH-MODELS-001/gates.log`)

- Base (GATE 1/2): scoped `cargo clippy -p lts-desktop --all-targets -- -D warnings`
  exit **101** (3 errors) and the exact CI command workspace-wide exit **101** (same 3).
- Base sweep (GATE 3, `sweep-base.log`): clippy run per-package over the other 12
  workspace members — **12/12 exit 0** (needed because the exact leg fail-fasts on
  lts-desktop and cannot otherwise prove the absence of a second instance).
- Static sweep (GATE 7, `sweep-doc-bullets.py` + `sweep-doc-bullets.txt`): all 147 tracked
  `.rs` files scanned — **1 instance at the pre-fix tree** (negative control: exactly
  `speech_models.rs:7 -> line 8`) and **0 after the fix**. The first scanner draft was
  vacuous (prefix-strip bug, reported 0 on both trees), was corrected in-session, and the
  correction is recorded in the evidence file.
- Post-fix (GATE 4-6): `cargo fmt --all --check` exit **0**; scoped clippy exit **0**;
  the exact CI step workspace-wide exit **0** with **0** error/warning lines.
- Zero-content-change proof (python over `git show HEAD:…` vs the fixed file): doc
  **token sequence identical (85 tokens)**, whitespace-normalised prose identical, exactly
  **2** lines differ, dash-led doc lines **1 -> 0**, longest doc line **75** chars.
- `cargo test -p lts-desktop --lib` (GATE 8): **302 passed; 0 failed; 2 ignored** in
  **426.93s**, exit **0**.
- `python3 tools/validate_handoff.py --require-explicit-ledger-records` exit **0**.
- CI proof: the close commit's own run's `rust-static` conclusion banked at the end of
  `gates.log` after the watch (superseded runs are cancelled by CI, so the run id is
  re-resolved at close).

## Close

Ledger ceremony: ROADMAP entry (`required_for_desktop_1_0: false` paired into
`execution_scope.optional_tasks`), task-state entry (ready → in_progress → done with the
evidence paths), KANBAN row closed, this notes contract. Code and ledger are separate
commits.
