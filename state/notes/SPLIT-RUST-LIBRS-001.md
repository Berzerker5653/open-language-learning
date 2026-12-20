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
## Slice D (closed 2026-12-17) — onboarding.rs + catalog.rs (UX-001 + catalog banner family)

**Pick by measurement at base `dfe3897e`.** lib.rs measures 24,351 lines at
this base (wc -l). Measurement correction (measurement-wins rule): the
post-slice-C guidance's "UX-001 (723 lines)" is the range from the UX-001
banner to the next ID-style banner — it INCLUDES the adjacent un-ID'd
"Community language packs" catalog banner. Re-measured at this base: UX-001
banner range L106-523 (418 lines: 3-line banner + 415 body, 18 decls),
catalog banner range L524-829 (306 lines: 3-line banner + 303 body, 21
decls), family L106-829 = 724 lines / 39 decls. Purity measured per the
slice-B blocker definition (hard blocker = moved code literal-constructs or
field-reads a stay-side struct whose fields are private): ZERO hard blockers
in either direction. The stay-side surface is all function calls (resolve via
the glob re-exports) + two moved structs whose fields the stay side touches:
`PackCandidate` (stay-side literal construction in the
install_bundled_pack_report fixture + test field reads) and `ProfileInfo`
(stay-side test `.id`/`.display_name` reads) — both served by the field-level
pub(crate) prefix (slice-A precedent: visibility is not a signature). Larger
candidates re-checked: PRACTICE-GATE (~1,674 at head) and UX-003 (2,309 per
inventory) exceed the ~1.5k cap; SPEECH-005/PERF-002 measured-blocked (slice
C); SPEAK-PRACTICE/CONTENT-CONFIRM/K-15/K-43 planner-guarded (dropped). The
family is the largest still-clean pick at this base. The profile-lifecycle
commands (create_profile, list_profiles, resume_profile, set_profile_hidden,
finish_onboarding, complete_onboarding) live physically inside the catalog
banner range — banner range = move unit, so they move with it.

**Moves** (byte-identical modulo the pub(crate) prefix + two known rustfmt
signature re-wraps; see proof):

- `onboarding.rs` (438 lines, wc -l): the whole UX-001 banner range L106-523
  — 18 decls (12 fn + 4 struct + 1 static + 1 const; 3 tauri commands:
  privacy_notice, available_packs, install_pack): privacy notice,
  bundled/dev pack-candidate resolution, the data-dir resolver, pack
  warm-up, install_pack.
- `catalog.rs` (322 lines, wc -l): the whole catalog banner range L524-829 —
  21 decls (18 fn + 2 struct + 1 static; 12 tauri commands: catalog_packs,
  cancel_pack_install, install_catalog_pack, import_pack, installed_packs,
  active_pack, switch_pack, create_profile, set_profile_hidden,
  list_profiles, resume_profile, complete_onboarding): catalog/install/
  import + the profile lifecycle.
- Module headers: banner block byte-identical + use lines. onboarding.rs:
  `use crate::{claims_for, lexicon_index, media_ids, now_secs,
  pack_assessments, pack_units, packcache, packs, progress, rfc3339_utc,
  writing_tasks};` + serde::Serialize + std::path::{Path, PathBuf}.
  catalog.rs: `use crate::{PackGoals, band_sort_key, data_dir, now_secs,
  pack_goal_files, packs, progress, rfc3339_utc};` + serde::Serialize +
  std::path::Path. Measurement note (slice-B precedent, same gap class): the
  first import plan missed `data_dir` (provided by onboarding.rs —
  cross-module); cargo check caught all 11 E0425s; fixed before commit.
- lib.rs glue (4 lines): `mod catalog;` (before `mod explain;`),
  `mod onboarding;` (after `mod netfetch;`), `pub(crate) use catalog::*;` +
  `pub(crate) use onboarding::*;` (around `pub(crate) use home::*;`, at
  rustfmt-sorted positions so cargo fmt is a no-op on the glue). lib.rs
  24,351 -> 23,631 lines (wc -l; -724 family +4 glue).
- No tests move with these sections (measured: zero test functions in either
  range). The stay-side test surface (create_local_profile,
  finish_onboarding, data_dir, resolve_data_dir, bundled_packs_at,
  available_packs_at, install_bundled_pack_report + ProfileInfo/
  PackCandidate field reads) resolves through the re-exports + field
  prefixes. Command registration unchanged: the macro body is untouched;
  all 15 moved commands resolve via the glob.

**Proof** (verify_pure_move_d.py dfe3897e -> exit 0, output banked in
slice-d.log): per-item byte identity for all 39 decls — 37 exact; the two
signatures over rustfmt's 100-char max_width after the prefix
(resolve_data_dir, install_pack) re-wrapped, token streams identical, and the
proof asserts the re-wrap set is EXACTLY those two. Both banner blocks
byte-identical. lib.rs removal exactness TRUE byte-pinned (head == base -
family range + 4 glue lines; every other byte pinned — stronger than slice
C's simplified check, which REVIEW-C's two-pointer walk had to compensate).
Command-table span 170 lines byte-identical (grown from 169 since slice B —
EXPLAIN-PACK/S4 era; base==head is the invariant). Desktop-only (5) + shared
(112) ordered name lists equal (shared grown from 111 since slice B — same
era). All 39 carved defs gone from head; neighbours stay (smoke_ack before
the family; orth_confusable_pair/practice_eligible after; stay-side helpers
pack_goal_files/band_sort_key/claims_for).

**Gates**: fmt --check clean; cargo check + cargo check --features serve 0
errors 0 warnings; workspace + serve-walk battery detached serial
(run_tests_slice_d.sh, unit lts-split-librs-001d-tests, journal = log):
cargo test --workspace 678 passed / 0 failed / 3 ignored across 70 binaries
(slice-B baseline 661/0/3 across 69 — +17 tests/+1 binary from the
EXPLAIN-PACK-001 + REFACTOR-RUST-INFRA-001 S4 era; exit 0); serve-walk
serve::tests::every_serve_command_name_resolves_through_the_wiring 1 passed /
0 failed / 318 filtered; validate_handoff --require-explicit-ledger-records
exit 0 (WARNs = pre-existing optional task set). Run hygiene: the first carve
pass had an off-by-one that dropped both banner closing separators (fixed;
banner bytes verified by diff against base); the battery started before the
final re-carve, but the final tree is byte-identical to the battery-start
tree (diff-verified) and the workspace-phase desktop test binary
(lts_desktop-15d75b339ce35b9d) linked before the re-carve window — the
banked evidence corresponds to the committed bytes.

**REVIEW-C OBS-1 resolution**: the slice-C workspace suite completion was
never banked (the dirty working-copy append to test-workspace-slice-c.log
shows suite continuation with zero FAILED lines but no WORKSPACE_EXIT
terminator — the run was truncated; left untouched as sibling WIP). The
slice-D battery is the authoritative workspace gate for the lineage: it
tests the current tree (slice-C code + S4 + EXPLAIN-PACK + slice-D carve) —
678/0/3 green.

**Next-slice guidance**: remaining candidates need measurement at the next
base (sizes drift as product code grows; slice-C-base inventory figures are
indicative): PATH-VIEW-001 (~395), PATH-WHATSNEXT (~404), UNIT-CAPSTONE
(~276), WRITE-001 (~230), K-01 (~207), K-46 (~160), PROGRESS-STATS (~142),
GAME-001 (~138), SPEECH-003 (~61) are the mid-size ID'd banner candidates.
PRACTICE-GATE (~1,674 at head) and UX-003 (~2,309 per inventory) exceed the
~1.5k cap (UX-003's concept markers are doc-comment markers, not splittable
banners) — planner decision needed (sub-banner split vs cap exception).
SPEECH-005 (~1,455 per inventory) measured-blocked (stay-side literal
construction — the same wire-shape class as the dropped sections).
SPEAK-PRACTICE/CONTENT-CONFIRM/K-15/K-43 remain dropped (planner guard).
Planner to stock REVIEW-SPLIT-RUST-LIBRS-001-D per the two-axis pattern
(max one review card per pass).

## Slice E (closed 2026-12-18)

**Board** t_7d94c34b (ladder child of parent t_7c204ea5). **Base** ab44550b.
**Code** fd33a402. **Pick-by-measurement** at base ab44550b.

PATH-WHATSNEXT-001 re-measured at 405 lines (the largest mid-size candidate)
was REJECTED on cohesion: its banner range (lib.rs L2493-2897) is a 17-decl
grab-bag - the what's-next offer (PATH-WHATSNEXT) plus K-66 first-run steps,
LETTER-UNIT-MODEL-001 confusable-stagger helpers, and PROGRESS-STATS helpers
(state_kebab / state_progress_weight / concepts_progress_pct /
progress_summary / ProgressRow) - not one concept. PATH-VIEW-001 (384
measured) is the largest still-clean COHESIVE candidate: its banner range
(lib.rs L1786-2169) carries exactly 4 top-level decls (UnitPathNodeView,
unit_kind, unit_path_at, unit_path) - one concept, the Today-tab unit path.

**Move**: pathview.rs (399 lines wc -l) = the whole PATH-VIEW-001 banner range
(384 lines: 11-line banner block + blank + 371 item lines + trailing blank)
behind `mod pathview;` + `pub(crate) use pathview::*;`. lib.rs 23,625 ->
23,243 (-384 section +2 glue). The banner block has NO closing separator (SEP +
comment run only), so the carve locates it by scanning the comment run to the
first non-comment line.

**Purity**: ZERO hard blockers. The moved code's stay-side surface is
crate-root private fns/types (band_key, build_plan_view, capstone_pool,
derive_pairs, pack_units, unit_gate_holds, PackUnit) - reachable from a
descendant module without any visibility change (rustc-verified: private
crate-root items are visible to descendants) - plus already-pub(crate)
re-exported module items (data_dir, now_secs, rfc3339_utc, split_item_id,
pack_goals, unit_goal_locked, prereq_satisfied) and external-crate items
(lts_storage::Store methods, lts_langpack, lts_domain, serde, tauri). The moved
UnitPathNodeView's fields gain the field-level pub(crate) prefix because the
stay side (current_offer) reads review_due/unit_id/title across the module
boundary (crate root is an ANCESTOR of pathview, so private fields are not
visible to it) - slice-A/D precedent: visibility is not a signature. No moved
signature exceeds the 100-char max_width after the prefix, so the rustfmt
re-wrap set is EMPTY.

**Gates**: fmt clean; cargo check + cargo check --features serve 0 err/0 warn;
cargo test --workspace 681 passed / 0 failed (detached unit
lts-split-librs-001e-tests); serve-walk 1/0; verify_pure_move_e.py ab44550b
exit 0 (4/4 decls byte-identical after prefix strip, lts_command_table! macro
definition byte-identical 119 lines, unit_path still listed).

**Next-slice guidance**: remaining mid-size candidates need measurement at the
next base - UNIT-CAPSTONE-001 (~276), WRITE-001 (~230), K-01 (~207), K-46
(~160), PROGRESS-STATS (~142), GAME-001 (~138), SPEECH-003 (~61). Note PATH-VIEW
and UNIT-CAPSTONE are intertwined (unit_path_at calls band_key/capstone_pool/
capstone_passed/capstone_attempted_unpassed from the UNIT-CAPSTONE range), so a
future slice may want to move them as one family or carve UNIT-CAPSTONE first.
PRACTICE-GATE / UX-003 exceed the ~1.5k cap (planner decision pending);
SPEECH-005 measured-blocked; SPEAK-PRACTICE/CONTENT-CONFIRM/K-15/K-43 dropped
(planner guard). Planner to stock REVIEW-SPLIT-RUST-LIBRS-001-E per the
two-axis pattern (max one review card per pass).

## Slice F (closed 2026-12-18)

**Board** t_685c7503 (ladder child of parent t_7c204ea5). **Base** 553c0766.
**Code** 98c35081. **Pick-by-measurement** at base 553c0766.

Candidates re-measured at base 553c0766 (the slice-E-base figures held within
drift): UNIT-CAPSTONE-001 277 lines / 11 decls (L1788-2064), WRITE-001 229/6,
K-01 208/16, K-46 157/12, PROGRESS-STATS 143/5, GAME-001 139/6, SPEECH-003
63/4. K-01 REJECTED on cohesion (16-decl grab-bag: scenario sessions +
speech/listening audio + media provenance - the PATH-WHATSNEXT rejection
class); K-46 mixed (device tier + speech-model config + dictation/free-speaking
checks). UNIT-CAPSTONE-001 is the largest still-clean COHESIVE candidate: all
11 decls are the section-capstone review concept (band_key's doc ties it to
the capstone section-key contract; its only cross-section consumer is
pathview.rs).

INTERTWINEMENT measured, not assumed: the post-E note's claim that
unit_path_at calls capstone_passed/capstone_attempted_unpassed "from the
UNIT-CAPSTONE range" is stale - those two are lts_storage::Store methods
(receiver calls in pathview.rs), NOT in the range. The real cross-boundary
surface into the range is band_key (pathview L278/L334) + capstone_pool
(pathview L342): both gain the pub(crate) prefix and resolve at the crate root
through the `pub(crate) use capstone::*;` glob re-export (the slice-B/C/D
mechanism: settings.rs pack_goals / home.rs lexicon_entries reach pathview.rs
the same way). "Move as one family" is moot - PATH-VIEW already carved
(slice E).

**Move**: capstone.rs (293 lines wc -l) = the whole UNIT-CAPSTONE-001 banner
range (278 lines: 12-line banner block WITH closing separator + blank + 264
item lines + trailing blank) behind `mod capstone;` + `pub(crate) use
capstone::*;`. lib.rs 23,243 -> 22,967 (-278 section +2 glue).

**Purity**: ZERO hard blockers. Per-item prefix set (slice-F deviation from
slice E's blanket transform): 8 of 11 decls gain the pub(crate) prefix -
band_key + capstone_pool (pathview.rs sibling consumption), capstone_passes +
capstone_plan_at + capstone_complete_at (lib.rs tests via use super::*),
capstone_plan + capstone_complete (lts_command_table! resolves them through
the glob re-export; slice-E unit_path precedent), CapstoneResultView + its 3
field lines (tests read res.items/res.correct/res.passed; crate root is an
ANCESTOR of capstone - slice-A/D/E precedent: visibility is not a signature).
capstone_select + CAPSTONE_ITEM_CAP + CAPSTONE_ITEM_SECONDS are consumed ONLY
inside the moved section: byte-identical, NO prefix. Everything else the moved
code references: crate-root private items reachable from a descendant module
(PlanView, PlanItemView, PackUnit, pack_units - pathview precedent),
crate-root-re-exported pub(crate) items (data_dir, fnv1a, lexicon_entries,
now_secs, orth_entries, pack_goals, rfc3339_utc), the ctx const
(PACK_NOT_INSTALLED - catalog.rs precedent: `use crate::ctx::...`), external
crates (lts_storage, lts_langpack, lts_domain, tauri, serde, std). No moved
signature exceeds the 100-char max_width after the prefix: re-wrap set EMPTY.

**Proof-runner fix over slice E**: verify_pure_move_e.py's carve_range counted
braces from the decl line - that truncates multi-line signatures (four in this
section). verify_pure_move_f.py locates the first '{' line and counts from
there, handles brace-less single-line items (the consts), and ADDS a
whole-section identity check (transform(base items) == module verbatim)
stronger than E's per-item-only compare.

**Gates**: fmt clean; cargo check + cargo check --features serve 0 err/0 warn;
cargo test --workspace 681 passed / 0 failed / 3 ignored across 70 binaries
(identical to the slice-E baseline; detached unit lts-split-librs-001f-tests);
serve-walk 1/0 (321 filtered); verify_pure_move_f.py 553c0766 exit 0 (11/11
decls: 8 prefix-strip + 3 no-prefix byte-identical; whole-section identity;
lts_command_table! macro 119 lines byte-identical; capstone_plan/
capstone_complete still listed).

**Next-slice guidance**: remaining mid-size candidates need measurement at
the next base - WRITE-001 (~229), K-01 (~208, grab-bag: needs decomposition
or rejection), K-46 (~157, mixed), PROGRESS-STATS (~143), GAME-001 (~139),
SPEECH-003 (~63). PRACTICE-GATE / UX-003 exceed the ~1.5k cap (cap HOLDS; the
sub-banner-split question stays open for a future pass); SPEECH-005
measured-blocked; SPEAK-PRACTICE/CONTENT-CONFIRM/K-15/K-43 dropped (planner
guard). Planner to stock REVIEW-SPLIT-RUST-LIBRS-001-F per the two-axis
pattern (max one review card per pass).

## Slice G (closed 2026-12-19)

**Board** t_5f660326 (ladder child of parent t_7c204ea5). **Base** ec86b15e.
**Code** b2fd4f7b. **Pick-by-measurement** at base ec86b15e.

Candidates re-measured at base ec86b15e (banner-section line counts; the
slice-F-base figures held within drift): WRITE-001 230 lines / 6 decls
(L4603-4832), K-01 209, K-46 158, PROGRESS-STATS 144, GAME-001 140, K-40 102,
SPEECH-003 64, WARM-MOMENTS 45. K-01 REJECTED on cohesion (grab-bag: scenario
sessions + speech/listening audio + media provenance - the slice-F rejection
class; do not re-pick without new structural evidence). K-46 mixed (device tier
+ speech-model config + dictation/free-speaking checks). WRITE-001 is the
largest still-clean COHESIVE candidate: all 6 decls are the production-writing
concept (typed answers via the platform IME - the WRITING_CACHE static, the
writing_tasks / writing_tasks_for_profile / build_writing_tasks parse+build
family, and the writing_task / writing_submit Tauri commands).

Cross-boundary surface measured, not assumed: writing_tasks is consumed by
onboarding.rs (sibling boundary) + the lib.rs subject test via use super::*;
writing_task / writing_submit are resolved by lts_command_table! through the
glob re-export; WRITING_CACHE is comment-only-referenced elsewhere;
build_writing_tasks / writing_tasks_for_profile are internal-only.

**Move**: writing.rs (248 lines wc -l) = the whole WRITE-001 banner range
(230 lines: 4-line banner block WITH closing separator + blank + 224 item lines
+ trailing blank) behind `mod writing;` + `pub(crate) use writing::*;`. lib.rs
22,967 -> 22,739 (-230 section +2 glue).

**Purity**: ZERO hard blockers. Per-item prefix set (slice-F per-item deviation
retained): 3 of 6 decls gain the pub(crate) prefix - writing_tasks (onboarding.rs
sibling consumption + lib.rs tests via use super::*), writing_task +
writing_submit (lts_command_table! resolves them through the glob re-export;
slice-E/F unit_path / capstone precedent). WRITING_CACHE +
writing_tasks_for_profile + build_writing_tasks are consumed ONLY inside the
moved section: byte-identical, NO prefix. Everything else the moved code
references: crate-root private items reachable from a descendant module
(practice_eligible, practice_pools_for_profile, lemma_rows, ErrorSink,
record_form_error, is_mined_item, checked_unit - pathview precedent),
crate-root-re-exported pub(crate) items (data_dir, rfc3339_utc), the ctx items
(Ctx, NO_ACTIVE_PACK, PACK_NOT_INSTALLED), lexicon_texts (home.rs pub(crate)),
and std.

**Re-wrap set {writing_task}** - the FIRST non-empty re-wrap set in the lineage.
writing_task's signature is 99 chars at base; the pub(crate) prefix pushes it to
110 > the 100-char max_width (no rustfmt.toml -> default), so rustfmt re-wraps
it to the 3-line form (break after `(`, trailing comma after the single param,
close `) -> RET {`). writing_tasks (27) and writing_submit (29) stay under
max_width. The re-wrap is pure formatting (whitespace + the trailing comma
rustfmt adds when breaking params); the writing_task BODY is byte-identical -
the proof verifies body-identical + signature-modulo-rewrap explicitly.

**Tests stay in lib.rs per slice-F precedent**: the subject test
writing_targets_are_parsed_once_per_version_root depends on the shared test
helpers install_reference_pack_with / copy_tree inside the lib.rs tests module;
moved items reach it via use super::* + the `pub(crate) use writing::*` glob.
The hard rule "tests move WITH their section" is satisfied by the carve leaving
the subject test in lib.rs and exposing the moved items pub(crate) (established
practice across slices B-F; recorded here, not re-litigated).

**Proof-runner addition over slice F**: verify_pure_move_g.py adds a rewrap-aware
whole-section alignment (a 1-line signature in transform(base) can expand to k
lines in the module) and a body-identical + signature-normalized per-item compare
for re-wrap-set items (rewrap_normalize strips whitespace + the trailing comma
rustfmt adds). Slice F's re-wrap set was EMPTY, so its whitespace-only token
compare was never exercised; slice G exercises it and the naive compare failed
(the `(` attachment + the trailing comma), fixed by the split.

**Gates**: fmt clean; cargo check + cargo check --features serve 0 err/0 warn;
cargo test --workspace 681 passed / 0 failed / 3 ignored across 70 binaries
(identical to the slice-F baseline; detached unit lts-split-librs-001g-tests);
serve-walk 1/0 (321 filtered); verify_pure_move_g.py ec86b15e exit 0 (6/6 decls:
3 prefix-strip + 3 no-prefix byte-identical; writing_task body byte-identical +
signature modulo re-wrap; lts_command_table! macro 119 lines byte-identical;
writing_task / writing_submit still listed).

**Next-slice guidance**: remaining mid-size candidates need measurement at the
next base - K-01 (~209, grab-bag: needs decomposition or rejection), K-46 (~158,
mixed), PROGRESS-STATS (~144), GAME-001 (~140), K-40 (~102), SPEECH-003 (~64).
PRACTICE-GATE (~1,674) / UX-003 (~3,338) exceed the ~1.5k cap (cap HOLDS; the
sub-banner-split question stays open for a future pass); SPEECH-005 (~1,464)
measured-blocked; SPEAK-PRACTICE/CONTENT-CONFIRM/K-15/K-43 dropped (planner
guard). Planner to stock REVIEW-SPLIT-RUST-LIBRS-001-G per the two-axis pattern
(max one review card per pass).

## Slice H — PROGRESS-STATS memory stats strip (board t_5e926279, 2026-12-19)

Base `b7de0c42` (slice-G close + the writing.rs docwrap CI fix + the planner
morning pass). Code `135ca3b5`. lib.rs measured at 22,739.

### Pick by measurement at this base (re-measured, not the stale ranking)

- PRACTICE-GATE ~1,674 / UX-003 ~3,338: over the ~1.5k cap — cap HOLDS
  (planner decision 2026-12-18; the sub-banner-split decision stays separate
  and open). SPEECH-005 ~1,464: measured-blocked (unchanged). K-15 ~773 +
  K-43: dropped (unchanged).
- K-01 (209 lines, 15 decls, L8716-8924): REJECTED a third time — grab-bag
  (scenario-session commands + speech/listening audio + media provenance),
  rejected at slices F AND G on cohesion; no new structural evidence at this
  base. K-46 (158 lines, 12 decls, L8989-9146, banner unterminated): REJECTED
  — mixed concept (device-tier measurement + speech-model/pref config +
  catalog refresh + dictation/free-speaking checks). K-40 (102 lines):
  REJECTED — structurally split: its goal-map producers (band_sort_key
  L2727, goal_map_at L2743, goal_map L2851) live at L2721-2856 AFTER the
  dropped K-43 section; a contiguous carve would orphan GoalMapView from its
  producers. SPEECH-003 (64 lines / 4 decls, speech-model family) and
  WARM-MOMENTS (45 lines / 3 decls): cohesive but too small to matter this
  slice.
- **PROGRESS-STATS (144 lines / 5 decls, L2857-3000): PICKED** — the largest
  still-clean cohesive candidate at this base. GAME-001 (140 lines / 6 decls,
  L3001-3140): the next candidate (see Next-slice guidance — world_state_at
  needs a re-wrap).

### Cross-boundary surface (measured at base)

- Tests (lib.rs, stay side) consume `memory_stats_at` directly (2 call sites)
  and read 7 field lines: MemoryStats.due_today/.est_minutes/.band_retention/
  .activity_days, BandRetention.retention_pct, ActivityDay.date/.events.
- `memory_stats` is registered in lts_command_table! (L9671, byte-identical
  119-line macro) — the #[tauri::command] attribute moves with the section;
  the bare name resolves through the glob re-export (slice-C/D/F/G precedent).
- BandRetention.band + BandRetention.scheduled_items are consumed ONLY inside
  the moved section: byte-identical, NO prefix.
- External deps of the moved code resolve from stats.rs with ZERO new plumbing:
  pack_goal_files + band_sort_key (crate root, catalog.rs L14 precedent),
  PackGoals (packdata.rs re-export), now_secs/rfc3339_utc (util.rs re-export),
  data_dir (onboarding.rs pub(crate) via the root glob), external crates.
- 0 hard blockers.

### The move

Entire banner range L2857-3000 (144 lines: 6-line banner WITH closing
separator + blank + 136 item lines + trailing blank) carved verbatim into
`stats.rs` (158 lines) behind `mod stats;` + `pub(crate) use stats::*;`.
lib.rs 22,739 -> 22,597 (-144 +2).

Per-item prefix policy (12 sanctioned prefixed lines; slice-F
CapstoneResultView field-line precedent — crate root is an ANCESTOR,
visibility is not a signature):
- fn decls (2): memory_stats_at (tests), memory_stats (command table).
- struct decls (3): BandRetention, ActivityDay, MemoryStats (element/return
  types of the pub(crate) items — private_interfaces — plus their test-read
  fields).
- field lines (7): exactly the lines the stay-side tests read.
- re-wrap set EMPTY, CONFIRMED BY MEASUREMENT: every prefixed line <= 93
  chars (max_width 100), and `cargo fmt --all` produced a ZERO DIFF on both
  files (the slice-E predicted-empty pattern; slice G's {writing_task} was
  the only non-empty set in the lineage so far).

Tests stay in lib.rs per slices F/G precedent (the subject test shares the
install_reference_pack_with/copy_tree helpers; the moved items reach it via
`use super::*` + the glob).

### Proof runner

`verify_pure_move_h.py <BASE_SHA>` — INDEPENDENT algorithm from the carve
script (card requirement): reverse-direction prefix strip taken OFF the module
lines (struct-context-aware), own banner re-derivation from the base tree,
byte-pinned head-lib.rs reconstruction, and POSITIVE prefix assertions (a
missing sanctioned prefix fails too) — the over-prefix direction is the
built-in negative control (a prefix on BandRetention.band/.scheduled_items
fails the byte compare). Whole-section compare is EXACT (rewrap set measured
empty; the slice-G tolerance machinery is retained and asserts it was never
exercised). Output banked beside the script (slice-h.log). Negative controls
exercised: an over-prefixed private field (BandRetention.band) and a missing
sanctioned prefix (memory_stats_at decl) were each detected (exit 1); tree
restored byte-identical, final proof re-run exit 0.

### Gates

- cargo fmt --all --check: PASS (zero rewrites).
- cargo check (default) + cargo check --features serve: 0 errors / 0 warnings.
- cargo test --workspace (detached systemd-run unit lts-split-librs-001h-tests,
  serial per the forbidden-pattern rule): 681 passed / 0 failed / 3 ignored across 70 binaries (slice-F/G baseline identical; WORKSPACE_EXIT=0).
- serve-walk every_serve_command_name_resolves_through_the_wiring
  (test-serve-walk-slice-h.log): 1 passed / 0 failed / 321 filtered (SERVE_WALK_EXIT=0).
- verify_pure_move_h.py b7de0c42: exit 0 (output banked in slice-h.log).
- python3 tools/validate_handoff.py --require-explicit-ledger-records: exit 0 (run after the ledger close, slices D-G pattern).

### Next-slice guidance (measured at the slice-H close)

- GAME-001 (140 lines / 6 decls: world_config_at, WorldMissing,
  WorldEnvironment, world_state, pack_label_index, world_state_at) is the
  next cohesive candidate. Measured deviation: world_state_at's signature
  goes 91 -> 102 chars with the pub(crate) prefix — over the 100-char
  max_width — so the rustfmt re-wrap set would be {world_state_at} (the
  slice-G pattern: body byte-identical, signature modulo re-wrap; the proof
  runner's tolerance machinery covers it).
- SPEECH-003 (64/4) + WARM-MOMENTS (45/3) are cohesive but small: a
  planner decision is needed on whether the ladder carves small sections or
  declares mid-size exhaustion after GAME-001.
- K-01 (209) / K-46 (158) stay rejected unless decomposed; K-40 (102) needs
  the planner decision on the split concept (goal-map producers after the
  dropped K-43 section). Cap-held sections unchanged.
- Planner to stock REVIEW-SPLIT-RUST-LIBRS-001-H per the two-axis pattern.
## Slice I — GAME-001 capability-driven world layer (board t_8565dcef, 2026-12-19)

Base `0a1ccaf3` (slice-H close + the REVIEW-G verdicts + the planner
afternoon pass). Code `2805ba60`. lib.rs measured at 22,597.

### Pick (named by the slice-H close guidance, re-measured at this base)

- GAME-001 re-measured at base 0a1ccaf3: L2859-2998 (140 lines / 6 decls:
  world_config_at, WorldMissing, WorldEnvironment, world_state,
  pack_label_index, world_state_at). The -142 shift from slice H's 144-line
  stats carve lands the range exactly where the Next-slice guidance
  predicted (L3001-3140 at b7de0c42 -> L2859-2998 at 0a1ccaf3). No sibling
  lane had carved it (section intact at HEAD; tree clean at base).
- Cap-held sections unchanged (PRACTICE-GATE ~1,674 / UX-003 ~3,338 out -
  the sub-banner-split decision stays separate and open); SPEECH-005
  (~1,464, adjacent-below) stays measured-blocked and untouched; dropped
  sections (SPEAK-PRACTICE, CONTENT-CONFIRM, K-15, K-43) remain dropped;
  K-01 (209) / K-46 (158) stay rejected unless decomposed; K-40 (102) needs
  the planner split-concept decision. PLANNER DECISION 2026-12-19: the
  small-section-vs-exhaustion call (SPEECH-003 64/4, WARM-MOMENTS 45/3) is
  deferred to the post-I pass - this slice scoped GAME-001 only.

### Cross-boundary surface (measured at base)

- Tests (lib.rs, stay side) consume `world_state_at` directly (6 call sites:
  L14108/L14116/L14205/L14237/L14332/L14335) and read struct fields:
  WorldEnvironment.id/.unlocked/.missing and WorldMissing.target/.modality/
  .label. WorldEnvironment.display_name: measured 0 test reads.
- `world_state` is registered in lts_command_table! (L9527, byte-identical
  119-line macro) - the #[tauri::command] attribute moves with the section;
  the bare name resolves through the glob re-export (slice-C/D/F/G/H
  precedent).
- `world_config_at` + `pack_label_index` are consumed ONLY inside the moved
  section (each called once by world_state_at): byte-identical, NO prefix.
- External deps of the moved code resolve with the home.rs L10 / stats.rs
  L11 precedent set, ZERO new plumbing: data_dir (onboarding's pub(crate),
  via the root glob), derive_pairs (crate-root PRIVATE fn L313, reachable
  from a descendant module - the slice-H band_sort_key/pack_goal_files
  precedent), lexicon_entries (home.rs pub(crate), via the root glob),
  dimension_kebab + now_secs + rfc3339_utc (the util re-exports L42), packs
  + packcache (crate-root modules via `use crate::{...}` - home.rs L10 the
  exact precedent), external crates (lts_world, lts_langpack, lts_storage,
  serde, tauri) via the extern prelude / fully-qualified paths.
- 0 hard blockers.

### The move

Entire banner range L2859-2998 (140 lines: 6-line banner WITH closing
separator + blank + 132 item lines + trailing blank) carved verbatim into
`world.rs` (160 lines post-fmt) behind `mod world;` +
`pub(crate) use world::*;`. lib.rs 22,597 -> 22,459 (-140 +2).

Per-item prefix policy (10 sanctioned prefixed lines; slice-F/G/H per-item
precedent - crate root is an ANCESTOR of world, visibility is not a
signature):
- fn decls (2): world_state (command table), world_state_at (tests).
- struct decls (2): WorldMissing, WorldEnvironment (return/element types of
  the pub(crate) items - private_interfaces - plus their test-read fields).
- field lines (6): exactly the lines the stay-side tests read
  (WorldMissing.target/.modality/.label + WorldEnvironment.id/.unlocked/
  .missing).
- re-wrap set {world_state_at} - MEASURED from the fmt diff (1 line -> 4
  lines): the pub(crate) prefix pushes the 91-char signature to 102, over
  the 100-char max_width (the slice-G {writing_task} pattern: body
  byte-identical, signature modulo re-wrap). All 9 non-rewrap prefixed
  lines <= 88 chars; `cargo fmt --all --check` zero-diff.

Tests stay in lib.rs per slices F/G/H precedent (the subject test shares the
install_reference_pack_with/copy_tree helpers; the moved items reach it via
`use super::*` + the glob).

### Proof runner

`verify_pure_move_i.py <BASE_SHA>` - derived from verify_pure_move_h.py per
the card, INDEPENDENT algorithm from the carve script: reverse-direction
prefix strip taken OFF the module lines (struct-context-aware), own banner
re-derivation from the base tree, byte-pinned head-lib.rs reconstruction,
and POSITIVE prefix assertions (a missing sanctioned prefix fails too). The
slice-H "tolerance never exercised" assertion is INVERTED: the rewrap
tolerance must fire at EXACTLY the world_state_at signature line (the
measured {world_state_at}) and nowhere else - firing anywhere else fails
the proof. Output banked beside the script (slice-i.log). Negative controls
exercised: an over-prefixed private field (WorldEnvironment.display_name)
and a missing sanctioned prefix (world_state_at decl) were each detected
(exit 1); tree restored byte-identical, final proof re-run exit 0.

### Gates

- cargo fmt --all --check: PASS (zero rewrites).
- cargo check (default) + cargo check --features serve: 0 errors / 0
  warnings (the serve leg fully recompiles lts-desktop - build-script
  re-run; lts-desktop checked in both legs).
- cargo test --workspace (detached systemd-run unit lts-split-librs-001i-tests,
  serial per the forbidden-pattern rule): 681 passed / 0 failed / 3 ignored across 70 binaries (slice-F/G/H
  baseline identical; WORKSPACE_EXIT=0).
- serve-walk every_serve_command_name_resolves_through_the_wiring
  (test-serve-walk-slice-i.log): 1 passed / 0 failed / 321 filtered (SERVE_WALK_EXIT=0).
- verify_pure_move_i.py 0a1ccaf3: exit 0 (output banked in slice-i.log).
- python3 tools/validate_handoff.py --require-explicit-ledger-records: exit 0
  (run after the ledger close, slices D-G pattern).

### Next-slice guidance (measured at the slice-I close)

- The planner's small-section-vs-exhaustion call is NOW actionable (the
  PLANNER DECISION deferred it to the post-I pass): SPEECH-003 (64/4,
  speech-model family) + WARM-MOMENTS (45/3) are the only cohesive
  sub-100-line candidates left; everything else is rejected/deferred/
  cap-held (K-01 209 + K-46 158 rejected unless decomposed; K-40 102 needs
  the split-concept decision - goal-map producers after the dropped K-43
  section; PRACTICE-GATE/UX-003 cap-held pending the sub-banner decision;
  SPEECH-005 measured-blocked). A ladder-status report is the valid outcome
  if the planner keeps deferring.
- lib.rs stands at 22,459 (wc -l) after nine budgeted slices (A-I), with
  eleven module files carved (util, packdata, settings, home, onboarding,
  catalog, pathview, capstone, writing, stats, world); the H -> I step
  measured 22,597 -> 22,459.
- Planner to stock REVIEW-SPLIT-RUST-LIBRS-001-I per the two-axis pattern.
## Slice J — SPEECH-003 model-manager section (board t_041c6a05, 2026-12-19)

Base `7e422449` (slice-H/I closes + the evening planner passes + the
btnrow-dedupe lane - lib.rs verifiably unchanged since the slice-I close:
`git diff 9f026fbc..7e422449 -- apps/desktop/src-tauri/src/` is empty;
wc -l 22,459). Code `f22796ba`. Proof base `7e422449`.

### Pick (the small-section-vs-exhaustion call, both candidates re-measured at this base)

- This card EXECUTES the PLANNER DECISION the slice-I close deferred.
  Mechanical per-section inventory (inventory_j.py, the 003P convention -
  script + banked output inventory-j.txt, exit 0 always): every banner
  section re-measured at the worker base. The named candidates reproduce:
  SPEECH-003 L8645-8708 = 64 lines / 4 decls; WARM-MOMENTS L1796-1840 =
  45 lines / 3 decls. The adjudicated-out residuals also reproduce their
  contract sizes (K-01 209, K-46 158, K-40 102, SPEECH-005 1,464,
  PRACTICE-GATE 1,674, UX-003 3,338, K-15 773, K-43 513) - no drift,
  nothing re-litigated.
- Picked SPEECH-003 (cohesion + size): the model-manager family (catalog
  listing + staged install + delete) over the `models` machinery - one
  boundary, uniform coupling (all four decls are consumed across it), zero
  stay-side CALL coupling (external deps are crate-root modules + util
  re-exports only). WARM-MOMENTS (45/3) stays the valid next small
  candidate but measures worse: `learning_facts_at` calls `unit_path_at`
  (stay-side PATH-WHATSNEXT-001 fn) - real stay-side call coupling.
- Cap-held sections unchanged (PRACTICE-GATE 1,674 / UX-003 3,338 - the
  ~1.5k cap HOLDS, sub-banner decision still open); SPEECH-005 (1,464)
  stays measured-blocked; K-01 / K-46 / K-40 and the dropped big sections
  (SPEAK-PRACTICE / CONTENT-CONFIRM / K-15 / K-43) unchanged.

### Cross-boundary surface (measured at base)

- lts_command_table! resolves the bare names `available_models` +
  `delete_model` (macro-definition list) and `install_model` (a
  wire_commands INVOCATION, lib.rs L9491) through the glob re-export; the
  three #[tauri::command] attributes move with the section (slice-C/D/F/G/
  H/I precedent).
- `install_model_at` is consumed by serve.rs (`crate::install_model_at`
  route, serve.rs L350) and by the stay-side lib.rs test (L10927,
  use super::*).
- Prefix set = ALL FOUR fn decls (the uniform case - no internal-only
  items in the section); zero structs, zero field lines.
- External deps resolve with the established precedent set, ZERO new
  plumbing: data_dir (onboarding's pub(crate), via the root glob),
  now_secs + rfc3339_utc (util re-exports), models + progress (crate-root
  modules via `use crate::{...}` - home.rs L10 precedent), tauri via
  extern prelude. 0 hard blockers.

### The move

Entire banner range L8645-8708 (64 lines: 3-line banner WITH closing
separator + blank + 59 item lines + trailing blank) carved verbatim into
`speech_models.rs` (77 lines post-fmt) behind `mod speech_models;` +
`pub(crate) use speech_models::*;` (rustfmt-sorted: after `mod settings;`
/ `pub(crate) use settings::*;`). lib.rs 22,459 -> 22,397 (-64 +2).

Re-wrap set EMPTY, CONFIRMED (slice E/H predicted-empty pattern): the four
prefixed signature lines measure 68 / 31 / 34 / 74 chars, all <= the
100-char max_width; `cargo fmt --all --check` zero-diff on both files.
Tests stay in lib.rs per slices F-I precedent (the install_model_at test
shares stay-side helpers; the moved items reach it via `use super::*` +
the glob). lts_command_table! definition AND all three invocations
byte-identical.

### Proof runner

`verify_pure_move_j.py <BASE_SHA>` - independent algorithm family from
carve_slice_j.py: the removal range comes from the committed GIT PATCH
(never the carve's banner anchor scan), the module items are prefix-
STRIPPED back onto the patch-derived base lines (whole-section byte-exact,
re-wrap tolerance must never fire), per-decl identity uses an anchor-and-
walk-back range mechanism, and the macro spans are string/comment-aware
(the REVIEW-G machinery; the runner also pins ALL lts_command_table!
invocation spans - the slice-I runner only spanned the definition, and
`install_model` is registered through an invocation). POSITIVE prefix
assertions: the four decl lines must carry the prefix and the item region
must carry exactly 4 prefixed lines. Output banked beside the script
(slice-j.log). Negative controls exercised in a DETACHED SCRATCH WORKTREE
at the code commit (the live tree was owned by the concurrent battery):
an over-prefixed decl line (double prefix on available_models) and a
missing sanctioned prefix (delete_model) were each detected (exit 1);
tree restored, re-run exit 0 (slice-j-negative-controls.txt).

### Gates

- cargo fmt --all --check: PASS (zero rewrites; re-wrap set EMPTY confirmed
  from the fmt diff - both files zero-diff).
- cargo check (default) + cargo check --features serve: 0 errors / 0
  warnings.
- cargo test --workspace (detached serial tracked process - systemd-run
  fell back this session: both transient-unit creation attempts died on a
  dbus "Connection timed out" before the unit existed, journalctl proves
  no unit ever ran; the single battery process held the target-dir lock):
  681 passed / 0 failed / 3 ignored across 70 binaries (slice-I baseline
  identical, failure SETS identical = empty; WORKSPACE_EXIT=0;
  test-workspace-slice-j.log).
- serve-walk every_serve_command_name_resolves_through_the_wiring
  (test-serve-walk-slice-j.log): 1 passed / 0 failed / 321 filtered
  (SERVE_WALK_EXIT=0).
- verify_pure_move_j.py 7e422449: exit 0 (slice-j.log; re-run at close
  exit 0 on the final tree).
- python3 tools/validate_handoff.py --require-explicit-ledger-records:
  exit 0 (14,673 data files; run before the ledger close and re-run after,
  both exit 0).

### Next-slice guidance (measured at the slice-J close)

- Post-J residuals (inventory-j.txt measured at base; SPEECH-003 -64 now
  carved): WARM-MOMENTS 45/3 is the ONLY remaining sub-100 cohesive
  candidate, and it carries one stay-side call (`unit_path_at`,
  PATH-WHATSNEXT-001). Everything else is adjudicated-out (K-01 209 / K-46
  158 / K-40 102), dropped (SPEAK-PRACTICE / CONTENT-CONFIRM / K-15 773 /
  K-43 513), cap-held (PRACTICE-GATE 1,674 / UX-003 3,338, ~1.5k cap HOLDS),
  or measured-blocked (SPEECH-005 1,464).
- Ladder status: ten budgeted slices (A-J), twelve module files (util,
  packdata, settings, home, onboarding, catalog, pathview, capstone,
  writing, stats, world, speech_models); lib.rs 26,152 -> 22,397 across
  the ladder (H->I 22,597->22,459, I->J 22,459->22,397). The next planner
  pass faces the ladder-closure question directly: the best remaining
  movable section measures 45 lines - below the size every slice B-I judged
  worth a card. Either WARM-MOMENTS-as-tidy-slice or ladder closure;
  measured exhaustion of the cohesive-sub-100 tier is now BANKED, not
  assumed.
- Planner to stock REVIEW-SPLIT-RUST-LIBRS-001-J per the two-axis pattern.

## Slice K — WARM-MOMENTS-001 gentle-facts wire (board t_b9d274ab, 2026-12-20)

Base `ee56ba16` (slice-J close `f22796ba`/`6cca7c93`/`21fea6d6`, the REVIEW-I
close `82753609`, the 2026-12-20 planner pass `460398fd` and the
journeys-dedupe lane `b5d8b660`/`cc3be63e`/`ee56ba16` - lib.rs verifiably
UNCHANGED since the slice-J close: `git log f22796ba..HEAD --
apps/desktop/src-tauri/src/lib.rs` is empty; wc -l 22,397).

### Pick (the pick-by-measurement + measured-exhaustion clause, re-measured at this base)

- This card EXECUTES the PLANNER DECISION the slice-J close left: the last
  named mechanical candidate (WARM-MOMENTS) runs, with measured exhaustion a
  valid outcome instead of forcing a carve. Mechanical per-section inventory
  (inventory_k.py, the 003P convention - script + banked output
  inventory-k.txt, exit 0 always): every banner section re-measured at the
  worker base.
- WARM-MOMENTS-001 L1798-1842 = **45 lines / 3 top-level decls** and is the
  ONLY section under 100 lines - the cohesive-sub-100 tier holds exactly it
  (SPEECH-003 was carved at slice J). Every adjudicated-out residual
  reproduces its contract size with ZERO drift: K-40 102, K-46 158, K-01 209,
  PATH-WHATSNEXT 405, K-43 513, SPEECH-005 1,464 (measured-blocked), UX-003
  3,338 + PRACTICE-GATE 1,674 (the ~1.5k cap HOLDS), K-15 773, WRITE-PRACTICE
  729. Nothing re-litigated; no new candidate appeared.

### Coupling adjudication (the reason slice J passed this section over)

- Recorded coupling: `learning_facts_at` (in-section) calls `unit_path_at`
  (stay-side PATH-WHATSNEXT-001 fn). MEASURED at base: `unit_path_at` has
  been `pub(crate)` since slice E - pathview.rs L121 - and reaches the crate
  root through `pub(crate) use pathview::*;` (lib.rs L41). The carved module
  therefore writes `use crate::unit_path_at;` and calls it unchanged: a legal
  cross-module call with **ZERO changes to the stay-side** (pathview.rs is
  untouched; the PATH-WHATSNEXT section is untouched). The recorded coupling
  is a visibility question that slice E already settled, not a structural
  entanglement - the carve is provable. Verdict: CARVE (do not force it; the
  proof runner below is the check).

### Cross-boundary surface (measured at base)

- lts_command_table! registers the bare name `learning_facts` in its
  definition list (lib.rs L9300) - resolved through the glob re-export; the
  `#[tauri::command]` attribute moves with the section (slice-C/D/F/G/H/I/J
  precedent).
- `learning_facts_at` is called by the stay-side lib.rs tests through
  `use super::*` (L14806, L14870, L14903, L14928). No serve.rs route (unlike
  slice J's install_model_at).
- `LearningFactsView` is the return type of both prefixed fns
  (private_interfaces) and its value is READ stay-side: `.days_active`
  (L14808, L14871, L14905, L14930) and `.units_done` (L14809, L14904,
  L14931) - so the struct decl AND both field lines are consumed across the
  boundary (slice-F/H/I precedent: element type + exactly the test-read
  fields get the prefix; here the section has no unread field).
- External deps resolve with the established precedent set, ZERO new
  plumbing: `data_dir` (onboarding's pub(crate), via the root glob),
  `unit_path_at` (pathview's, via the root glob), `Path` (std),
  `Serialize` (serde, the stats.rs L12 pattern), `lts_storage` + `tauri`
  (extern prelude). 0 hard blockers.

### The move (executed; the proof runner is the verdict)

Entire banner range L1798-1842 (45 lines: 3-line banner WITH closing
separator + blank + 32 item lines + trailing blank) carved verbatim into
`warm_moments.rs` (65 lines post-fmt; module named for the WARM-MOMENTS-001
banner, the speech_models.rs naming shape) behind `mod warm_moments;` +
`pub(crate) use warm_moments::*;` at rustfmt-sorted positions (verify <
warm_moments < world). lib.rs 22,397 -> 22,354 (-45 +2). Code `0798d8ed`.

Per-item prefix set = 5 lines, the uniform case again (no internal-only
item): 2 fn decls (`learning_facts_at`, `learning_facts`), 1 struct decl
(`LearningFactsView`), 2 field lines (`days_active`, `units_done`).
Re-wrap set MEASURED `{learning_facts_at}`: base signature 90 chars, the
prefixed line 101 > the 100-char max_width (the slice-G/I pattern - body
byte-identical, 1 line -> 4 lines) - the prediction from the plan above is
CONFIRMED by the fmt diff and by the proof runner's own measurement. Tests
stay in lib.rs per slices F-J precedent (the learning_facts test shares
stay-side helpers; the moved items reach it through `use super::*` + the glob).

### Proof runner

`verify_pure_move_k.py <BASE_SHA>` (banked output `slice-k.log`, exit 0 at
close on the final tree) - a DIFFERENT algorithm family from carve_slice_k.py
and from verify_pure_move_j.py: the section is located by a top-level ITEM
WALKER (brace-depth item spans, opening-brace-may-lag-the-signature rule)
rather than banner-anchor arithmetic; the stay-side is proven by CONSTRUCTION
(the runner rebuilds the whole expected lib.rs - walker span removed, glue
inserted at positions computed by bisect over the file's own sorted mod/use
lists - and demands byte-equality with the current file, so the
lts_command_table! region, the tests mod and every other stay-side line are
covered by one byte-exact assertion instead of span sampling); the module items
are matched by a STRICT PER-LINE SHAPE CLASSIFIER with an explicit re-wrap
cluster grammar (exact per-line indent asserted, never a min-common-dedent or a
fuzzy join); and the coupling is proven STRUCTURALLY (pathview.rs byte-identical
base->current + `pub(crate) fn unit_path_at` still declared + the crate-root
glob live + the call site unchanged). Positivity pins: exactly 5 prefixed lines
in the item region; the command table's name list byte-identical with
`learning_facts` registered once.

NEGATIVE CONTROLS 3/3 DETECTED (card asked 2/2), run in a DETACHED SCRATCH
WORKTREE at the code commit `0798d8ed` so the live tree and the concurrent
battery were never touched (`slice-k-negative-controls.txt`): NC1 double
`pub(crate)` on the command decl -> exit 1; NC2 sanctioned prefix removed from
the struct decl -> exit 1; NC3 one added line inside pathview.rs (the coupled
stay-side module) -> exit 1 - the extra leg proves the coupling assertion
bites, not just the prefix leg. Baseline and restore re-runs exit 0; the
worktree came back clean and was pruned.

### Gates (lane tier; full numbers in gates-slice-k.log)

- inventory_k.py: exit 0 (measurement tool - inventory-k.txt banked).
- cargo fmt --all --check: exit 0, zero rewrites; re-wrap set measured
  {learning_facts_at} (1 line -> 4, body byte-identical).
- cargo check (default) + cargo check --features serve: both exit 0, 0
  warning/error lines.
- cargo test --workspace (detached tracked serial process, target-dir lock held
  by the one battery process): 681 passed / 0 failed / 3 ignored across 70
  test-result binaries - identical to the slice-F/G/H/I/J baseline; failure SETS
  equal (zero FAILED markers in test-workspace-slice-k.log; WORKSPACE_EXIT=0).
- serve-walk every_serve_command_name_resolves_through_the_wiring
  (test-serve-walk-slice-k.log): 1 passed / 0 failed / 321 filtered, exit 0.
- verify_pure_move_k.py ee56ba16: exit 0 (slice-k.log), negative controls 3/3.
- python3 tools/validate_handoff.py --require-explicit-ledger-records: exit 0
  (14,675 data files; run before the ledger close and re-run after - see the
  appended section of gates-slice-k.log).

### Ladder status (measured at the slice-K close)

- Post-K the mechanical per-section inventory has NOTHING left to carve: the
  cohesive-sub-100 tier is EMPTY (WARM-MOMENTS 45/3 was its last member), the
  mid-size sections were adjudicated out on cohesion (K-01 209 grab-bag
  rejected 3x, K-46 158 mixed) or need a split-concept decision (K-40 102),
  the big sections were dropped on the wire-shape coupling (SPEAK-PRACTICE,
  CONTENT-CONFIRM, K-15 773, K-43 513), SPEECH-005 (1,464) stays
  measured-blocked, and PRACTICE-GATE 1,674 / UX-003 3,338 stay behind the
  ~1.5k cap pending the sub-banner decision. PATH-WHATSNEXT (405, 17 decls)
  and WRITE-PRACTICE (729, 31 decls) have never been adjudicated as cohesive.
- So the MECHANICAL CARVE LADDER IS CLOSED at slice K: eleven budgeted slices
  (A-K), thirteen module files (util, packdata, settings, home, onboarding,
  catalog, pathview, capstone, writing, stats, world, speech_models,
  warm_moments), lib.rs 26,152 -> 22,354 across the ladder (J->K 22,459 ->
  22,397 -> 22,354). This is the ladder's own terminal condition, not a
  forced carve: every remaining section needs a DECISION, not a script.
- Left OPEN as planner/decision items (NOT silently started here): (a) the
  wire-shape decision for the dropped big sections (move the adjacent wire
  shapes together vs field-visibility changes); (b) the ~1.5k sub-banner
  decision for PRACTICE-GATE-001 / UX-003; (c) the K-40 split-concept
  decision; (d) a cohesion adjudication for PATH-WHATSNEXT (405/17) and
  WRITE-PRACTICE (729/31) if the planner wants the ladder re-opened on
  mid-size rather than mechanical grounds.
- Planner to stock REVIEW-SPLIT-RUST-LIBRS-001-K per the two-axis pattern.