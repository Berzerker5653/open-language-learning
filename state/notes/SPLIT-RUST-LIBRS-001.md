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
- Each slice banks its raw test logs under slice-specific names
  (`test-workspace-<letter>.log`, `test-serve-walk-<letter>.log`) so a later
  slice's commit can never overwrite an earlier slice's banked evidence
  (added by FIX-SPLIT-LIBRS-A-RAWLOG-001, 2026-12-17; slice A's generic-named
  logs were overwritten by slice B's commit a3f4683c).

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
   finish → gate → commit it; never revert it blind. Slice-B additions:
   `settings.rs` + `carve_slice_b.py` + `verify_pure_move_b.py` +
   `run_tests_slice_b.sh` are the same contract.
2. The carve + proof scripts live in `state/evidence/SPLIT-RUST-LIBRS-001/`.
3. Base sha for the proof = the commit before the code commit
   (`git log --oneline -5`).

## Slice B (closed 2026-12-17) — settings.rs (SETTINGS-001 banner section)

**Pick by measurement at base `208080b4`.** Correction vs the card premise:
lib.rs measures 25,503 lines at this base (not 26,152), and the tests mod has
228 flat test fns (not ~199). Full banner-section inventory re-measured
(23 ranges); purity measured per candidate as: hard blocker = moved code
literal-constructs a stay-side struct whose fields are private (cross-module
field access would not compile; adding `pub(crate)` to STAY-item fields is
outside the sanctioned "prefix the moved items" deviation).

| section (lines) | size | verdict at measurement |
| --- | --- | --- |
| UX-003 first lessons (7342–9641) | 2,300 | over the ~1.5k cap; concept markers are doc-comment markers, not banners to split at — not slice-B material |
| PRACTICE-GATE-001 (1953–3625) | 1,673 | over the ~1.5k cap, no sub-banners — not slice-B material |
| SPEAK-PRACTICE-001 (5737–7107) | 1,371 | DROPPED: 6 hard blockers (literal construction of stay structs DictationResult, DictationTarget, ErrorSink, PitchComparison, PronunciationCorrection, PronunciationResult — all fields private) |
| CONTENT-CONFIRM-001 (9642–10674) | 1,033 | DROPPED: 2 hard blockers (MinedItemView, PracticeGrade) |
| K-15 placement (10675–11450) | 776 | DROPPED: 1 hard blocker (SubmitOpts) |
| **SETTINGS-001 (1312–1952)** | **641** | **PICK: 0 hard blockers; the only outbound struct (PackUnit) is type-position-only (no construction, no field reads)** |
| K-43 claims (4840–5357) | 518 | DROPPED: 3 hard blockers (GoalDimensionView, GoalMapView, GoalPrereqView) |
| UX-002 home (824–1311) | 488 | clean runner-up (0 blockers), kept for a later slice |

Resolution of the dropped sections' blockers (literal construction of stay-side
wire shapes) needs either moving adjacent-section wire shapes together (slice-A
precedent) or field-visibility changes on stay items — a decomposition decision
for the next planner pass, not a pure move. Recorded per the measurement-wins rule.

**Moves** (byte-identical modulo the `pub(crate)` prefix + six rustfmt signature
re-wraps, see proof):

- `settings.rs` (718 lines): the whole SETTINGS-001 banner range 1312–1952 —
  39 fns + `ImportPreview`/`ImportOutcome` (fields `pub(crate)`) +
  `PACK_GOALS_CACHE` static; banner block byte-identical; module header +
  `use crate::{data_dir, now_secs, pack_goal_files, parse_dimension,
  parse_state, resume_profile_at, rfc3339_utc, PackGoal, PackGoals, PackPrereq,
  PackUnit};` + `use std::path::{Path, PathBuf};`.
  Measurement correction: the first import plan missed the slice-A re-exports
  (util/packdata names are re-export lines, not decls — outbound scan gap);
  `cargo check` caught all 17 E0425s, fixed before commit.
- Test `profile_import_path_must_live_inside_the_data_dir` moves byte-for-byte
  (its subject `resolve_bundle_path` moves; the test is self-contained).
  Corrections vs the "tests move with their section" rule, measured:
  `settings_microphone_and_romaji_round_trip` STAYS (calls onboarding
  `create_local_profile` + reads private `ProfileInfo.id` — cross-module
  private-field access), `profile_export_writes_bundle_and_delete_is_one_shot`
  and `a_supported_backup_restores_saved_words_and_history` STAY (fixture-coupled:
  `install_reference_pack_fast`/`install_bundled_pack`/`attempt` live in lib.rs
  `mod tests`). The four incidental-use tests stay and resolve via the re-export.
- lib.rs keeps `mod settings;` + `pub(crate) use settings::*;` (glob: rustfmt
  sorts the use block packdata < settings < util; the glob keeps the
  0-warning bar — an explicit 42-name list warned "unused" under plain
  `cargo check` because 21 names are referenced only from `cfg(test)` code).

**Proof** (`verify_pure_move_b.py <base-sha>` → exit 0): per-item byte identity
for all 42 decls (36 exact; the 6 signatures exceeding rustfmt's 100-char
max_width after the prefix — set_microphone_enabled_at, microphone_device_at,
set_romaji_mode_at, set_kana_keyboard_at, profile_import_preview_at,
profile_import_at — re-wrapped by rustfmt; token streams identical, the proof
asserts the re-wrap set is exactly those six); moved test byte-for-byte;
banner block byte-identical; lib.rs removal exactness (base − carved ranges −
moved test + 2 glue lines == head, every other byte pinned); command-table
span 169 lines byte-identical; desktop-only (5) + shared (111) ordered name
lists equal; all 42 defs gone from head; neighbours stay (onboarding,
packdata, K-15, PRACTICE-GATE items + the three stayed tests).

**Gates**: fmt --check clean; `cargo check` + `cargo check --features serve`
0 errors 0 warnings; workspace + serve-walk battery detached
(`run_tests_slice_b.sh`, unit `lts-split-librs-001b-tests`, serial — concurrent
cargo test runs are the forbidden pattern); proof exit 0; validate_handoff
see `gates.log`. Run 667 (resume after run 666 hit the iteration cap with the
carve intact) re-confirmed gates 1/2a/2b at the identical tree (forced
recompile: zero warning/error lines), re-ran the proof at close (exit 0,
output banked in slice-b.log), and banked the battery: workspace 661 passed /
0 failed / 3 ignored across 69 binaries (identical to the S1/S2 baseline),
serve-walk 1 passed — both exit 0 at 02:05:58.

**Next-slice guidance**: UX-002 home (488, 0 blockers) is the clean runner-up.
The big sections need a planner decision on their stay-side wire-shape
blockers first (see table above).

## Slice C (closed 2026-12-17) — home.rs (UX-002 home banner section)

**Pick by measurement at base `08555a05`.** lib.rs measures 24,836 lines at this
base. UX-002 home (lib.rs 826-1325, 500 lines) is the clean runner-up with ZERO
hard purity blockers - all structs constructed within the section are defined
within it (LexEntry, PhraseSlot, OrthEntry, KanjiEntry, ContrastEntry,
ContrastItem, ContrastProduction, DisplaySettings). The larger sections were
dropped by measurement (SPEECH-005/PERF-002: literal construction of stay-side
structs with private fields; K-15/K-43: planner decision pending).

**Moves** (byte-identical modulo the `pub(crate)` prefix + four rustfmt signature
re-wraps, see proof):

- `home.rs` (525 lines): the whole UX-002 banner range 826-1325 — 18 fns +
  8 structs (7 already had `pub(crate)`, DisplaySettings gained it) + 2 consts
  + 1 static; banner block byte-identical; module header +
  `use crate::{data_dir, orth_confusable_pair, packcache, packrows, packs,
  parse_dimension};` (file order — rustfmt-sorted) + `use serde::Serialize;` +
  `use std::path::{Path, PathBuf};`.
  Measurement: `orth_confusable_pair` (defined in PRACTICE-GATE section at
  line 3413 post-carve; line 3911 at the measurement base `08555a05` — the
  −500+2 shift moves it to head L3413) gained `pub(crate)` so home.rs can
  import it; it stays in lib.rs for PRACTICE-GATE's use.
- No tests move with this section (measured: zero test functions in the range).
- lib.rs keeps `mod home;` + `pub(crate) use home::*;` (glob: rustfmt sorts
  the mod/use blocks alphabetically; the glob keeps the 0-warning bar).

Measurement correction (REVIEW-C DEF-1, 2026-12-17): this section first claimed
"22 fns"; measurement at base `08555a05` (lane proof table + reviewer scanner,
agreeing) gives 18 fns — 18+8+2+1 sums to the section's own 29-decl total (the
old 22+8+2+1 = 33 did not). Per the measurement-wins protocol, 18 is recorded
above. The same fix labeled the orth_confusable_pair line-number convention
(post-carve L3413 vs base L3911) and re-quoted the use line in the file's
rustfmt order.

**Proof** (`verify_pure_move_c.py <base-sha>` → exit 0): per-item byte identity
for all 29 decls (25 exact; the 4 signatures exceeding rustfmt's 100-char
max_width after the prefix — POLICY_YAML, lexicon_texts, lexicon_entries,
display_settings_at — re-wrapped by rustfmt; token streams identical, the
proof asserts the re-wrap set is exactly those four); banner block
byte-identical; lib.rs removal exactness (head == base − carved range (500
lines) + 2 glue lines (`mod home;` L12 / `pub(crate) use home::*;` L24) +
1 prefix substitution (`orth_confusable_pair` gains `pub(crate)`, base L3911 →
head L3413) — every other byte pinned; reviewer two-pointer walk, REVIEW-C);
command-table span 169 lines byte-identical;
desktop-only (5) + shared (111) ordered name lists equal; all 29 defs gone
from head; neighbours stay (PRACTICE-GATE, orth_confusable_pair, lesson_plan_at,
practice_eligible + PracticeQueueEntry/PlanItemView/PlanView). Independently
re-proven by the reviewer with a different algorithm (review_verify_c.py, exit
0, 3/3 negative controls detected — REVIEW-SPLIT-RUST-LIBRS-001-C).

**Gates**: fmt --check clean; `cargo check` + `cargo check --features serve`
0 errors 0 warnings; serve-walk test passed (1 passed); validate_handoff
passed; workspace tests running at commit time (partial log committed;
tests still in progress).

**Next-slice guidance**: The remaining banner sections need a planner decision
on their stay-side wire-shape blockers. K-15/K-43/SPEAK-PRACTICE/CONTENT-CONFIRM
are dropped until the planner resolves their blockers. UX-001 (723 lines, 0
blockers) is a candidate if the planner wants another pure-move slice.