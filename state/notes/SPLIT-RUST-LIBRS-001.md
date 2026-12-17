# SPLIT-RUST-LIBRS-001 — lib.rs concept-module decomposition (slice ladder)

Board: lts / `t_7c204ea5` (recreated 2026-12-16 from archived `t_02610c8f` — the
original carried `workspace_kind=scratch`, which would have handed the worker a
temp dir instead of the repo). Parent contract:
`state/notes/PROGRAM-REVIEW-2026-12-15.md` §1 + §4 + the sequencing note (Wave B).
Precedent discipline: APP-SPLIT-003A..K, Rust flavor — pure moves, byte-identity
proof per slice, gates green per slice.

## Goal

`apps/desktop/src-tauri/src/lib.rs` measures 26,152 lines (13,271 prod /
12,881 tests; 112 of the 116 app-wide `#[tauri::command]`s; 359 top-level fns;
105 structs; ~199 test fns) and already contains 21 banner-comment feature
sections that were never cut into modules. Decompose it into per-concept
modules — ONE slice per run, each a pure move — so `cargo check` stays the
complete gate and `lts_command_table!` resolves unchanged.

## Hard rules (every slice)

- Pure moves + re-exports only; NO behavior change, NO signature changes.
- `lts_command_table!` macro contents untouched; command registration order
  preserved (registration stays in lib.rs).
- Tests move WITH their section (a test whose SUBJECT is a moved item moves;
  incidental uses in other tests stay and resolve via the re-export).
- Never push a module past ~1.5k prod lines; if a section wants that, split it
  again at its own sub-banners.
- Per slice: `cargo fmt --all --check`; `cargo check`; `cargo test --workspace`
  green; byte-identity proof committed (runner takes the base sha, exit 0 =
  proven; an independent cross-check is good practice, not required).
- Evidence: `state/evidence/SPLIT-RUST-LIBRS-001/slice-<letter>.log` (line
  counts before/after, cargo test summary, command-table byte-identity proof
  via the macro's expanded name list) + `gates.log`.
- Shared tree: stage explicit paths only; NEVER `git add -A`; first action of
  every run `git log --oneline -5 && git status --short`.

## Slice A (this run) — util.rs + packdata.rs

Measured coupling (measured at base; where the card premise and measurement
disagree, the measurement wins and the correction is recorded here):

| sibling | reaches via `crate::` | disposition |
| --- | --- | --- |
| packs.rs:866 | `rfc3339_utc`, `now_secs` | both move to util.rs; re-export keeps the call |
| scenarios.rs:12 | `PackGoals`, `parse_dimension`, `parse_state`, `now_secs`, `rfc3339_utc` (+ `derive_pairs`, `band_sort_key`, `PackGoal`/`PackPrereq` field reads + test literals constructing ALL fields) | structs/parsers + time fns move; `derive_pairs`/`band_sort_key` STAY (derivation/ordering, not pack data — later progression/goalmap slices) |
| packcache.rs | NOTHING (zero `crate::` references — card premise partially stale; recorded) | n/a |
| serve.rs | command/install wiring (`data_dir`, `install_*`, `SERVE_COMMAND_NAMES`, `wire_serve_commands`) — NOT packdata | stays for later banner slices |
| lib.rs-only | `fnv1a`, `dimension_kebab` | card-named pure utilities → util.rs |
| lib.rs-only | `reason_kebab`, `kind_kebab`, `state_kebab`, `band_kebab`, `parse_goal_modality`, `split_item_id` | section-local helpers — STAY for their banner slices |

Moves (byte-identical modulo the `pub(crate)` visibility prefix the module
boundary needs — visibility is not a signature):

- `util.rs`: `fnv1a`, `dimension_kebab`, `now_secs`, `rfc3339_utc` (+ their doc
  comments, byte-identical).
- `packdata.rs`: `PackGoals`, `PackGoal`, `PackPrereq` (structs; ALL fields
  `pub(crate)` — scenarios.rs tests construct cross-module struct literals) +
  `parse_dimension`, `parse_state`.
- Test `rfc3339_conversion_is_correct` (lib.rs `mod tests`) moves to a
  `#[cfg(test)] mod tests` in util.rs — its subject is a moved item.
- lib.rs keeps `mod packdata;` / `mod util;` + `pub(crate) use` re-exports so
  every bare reference, `crate::` path, and the tests mod's `use super::*`
  resolve exactly as before.

Proof (`state/evidence/SPLIT-RUST-LIBRS-001/verify_pure_move.py <base-sha>`):

1. per-item byte-identity base lib.rs vs new module (allowed deviation: the
   `pub(crate) ` prefix on the moved item / field lines, nothing else);
2. lib.rs removal exactness — every deleted byte range is one of the carved
   items, nothing else deleted;
3. command-table region byte-identity: `macro_rules! lts_command_table`
   definition + `wire_commands` + `wire_serve_commands` + `SERVE_COMMAND_NAMES`
   const, base vs head;
4. expanded-name-list equality: the ordered desktop-only list (wire_commands
   call site) + the ordered shared list (macro body), base vs head;
5. runtime leg: `serve::tests::every_serve_command_name_resolves_through_the_wiring`
   (serve feature) walks every generated name through the wiring.

## Subsequent slices

Stock as `SPLIT-RUST-LIBRS-001-<letter>` after each close, pick-by-measurement
(largest still-pure-move banner section; re-measure at the worker's own base —
stated LOC goes stale). Review §1 suggested targets: onboarding,
catalog_install, settings, progression, pathview, goalmap, stats_world,
speech, practice, lesson_plan, scenario_cmd, model_cmd, freewrite, platform.
Each slice gets a `REVIEW-<slice>` child row (two-axis pattern).

## Gates (slice A)

1. `cargo fmt --all --check`
2. `cargo check` (default features) + `cargo check --features serve`
3. `cargo test --workspace` (detached systemd-run unit; journal is the log)
4. `cargo test -p lts-desktop --features serve serve::tests::every_serve_command_name_resolves_through_the_wiring`
5. `python3 state/evidence/SPLIT-RUST-LIBRS-001/verify_pure_move.py <base-sha>` → exit 0
6. `python3 tools/validate_handoff.py --require-explicit-ledger-records` → exit 0

## Resume recipe (if a run dies mid-carve)

1. `git status --short` — lib.rs/util.rs/packdata.rs WIP is THIS card's carve:
   finish → gate → commit it; never revert it blind.
2. The carve + proof scripts live in `state/evidence/SPLIT-RUST-LIBRS-001/`.
3. Base sha for the proof = the commit before the code commit
   (`git log --oneline -5`).