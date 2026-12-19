# FIX-CI-RUST-STATIC-DOCWRAP-001 — re-wrap the writing.rs module-header doc comment

Board card `t_3f399212` (board `lts`). Worker run 1, 2026-12-19, base `f71b770c`.
Created off-cycle by the FIX-CI-REDS-2026-12-19-001 worker during its CI watch;
this card carries the ledger ceremony that was owed at creation.

## Problem (measured at base, not recalled)

- **rust-static job step 9:** `cargo clippy --workspace --all-targets --no-default-features -- -D warnings` fails with exactly 4 `clippy::doc_lazy_continuation` errors ("doc list item without indentation") at `apps/desktop/src-tauri/src/writing.rs` 6:5, 7:5, 8:5, 9:5, then `could not compile lts-desktop (lib)` / `(lib test)` due to 4 previous errors each. CI run 50474454240 @ `1ba4be63` was the first run carrying slice-G commit `b2fd4f7b`; the prior run 50471009688 @ `ec86b15e` had rust-static green.
- **Card premise verified at base `f71b770c`:** scoped repro `cargo clippy -p lts-desktop --all-targets --no-default-features -- -D warnings` exits 101 with the same 4 errors at the same 4 line:col locations (full excerpt in `state/evidence/FIX-CI-RUST-STATIC-DOCWRAP-001/gates.log`); `cargo fmt --all --check` green at base.
- **Mechanism:** module-header line 6 (`//! - only the 'pub(crate)' visibility ...`) starts with `- `, which rustdoc parses as a Markdown unordered-list item. Lines 6-9 are then lazy continuations of that list item without indentation, which is exactly what `doc_lazy_continuation` fires on. The dash was always inline prose ("Pure move - only ..."), never a bullet; rustfmt's line wrap happened to land it at line start.

## Fix

- Move the line break: line 5 now ends `... Pure move -` and line 6 starts `only the 'pub(crate)' ...`. No doc-comment line starts with `- ` anymore, the whole header is one prose paragraph, and the lint has nothing to fire on.
- Two-line diff (`2 insertions(+), 2 deletions(-)`), zero content change, nothing outside `writing.rs`, no `#[allow(clippy::doc_lazy_continuation)]` added — gate integrity preserved (the fix is the prose re-wrap).

## Hard constraints honored (card-named)

- No `#[allow]` / gate weakening — prose re-wrap only.
- Nothing outside `apps/desktop/src-tauri/src/writing.rs` changed (lib.rs untouched).
- writing.rs board-collision check: board read before editing — slice-G card `t_5f660326` done, no REVIEW-SPLIT-RUST-LIBRS-001-G card exists on the board yet, no running/ready card touches writing.rs. No hotspot collision; no hotspot comment needed.

## Verification (real numbers in `state/evidence/FIX-CI-RUST-STATIC-DOCWRAP-001/gates.log`)

- `cargo fmt --all --check` exit 0 (base and post-fix).
- The exact failing step `cargo clippy --workspace --all-targets --no-default-features -- -D warnings` exit 0 post-fix, 0 error/warning lines, Finished in 6.26s (warm cache).
- LANE-tier scoped runtime: `cargo test -p lts-desktop --lib writing` — 8 passed, 0 failed, 296 filtered out, 183.69s.

## Close

Ledger ceremony: ROADMAP entry (`required_for_desktop_1_0: false` paired into `execution_scope.optional_tasks`), task-state done record, KANBAN row, this notes contract. Commits: code `95c18446`, ledger per git log. Push + CI watch addendum in gates.log after the watch.